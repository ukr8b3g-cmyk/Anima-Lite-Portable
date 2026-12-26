"""Anima Lite runtime discovery and resumable first-run setup on Windows."""
import hashlib
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import shutil
import ssl
import subprocess
import tempfile
import threading
import time
import urllib.request
from urllib.parse import urlsplit, unquote
import zipfile

HOME = Path(__file__).resolve().parent.parent
LOCAL = Path(os.environ.get('LOCALAPPDATA', Path.home()/'AppData/Local'))
MARKER = HOME/'portable.json'
# Older USB copies may have an initial prompt. Ignore their device/storage flags.
try:
    PACKAGE = json.loads(MARKER.read_text('utf8')) if MARKER.is_file() else {}
    if not isinstance(PACKAGE,dict) or not isinstance(PACKAGE.get('draft'),dict):
        PACKAGE = {}
except (ValueError,OSError):
    PACKAGE = {}
DATA = HOME/'Data'
try:
    (DATA/'temp').mkdir(parents=True,exist_ok=True)
except OSError as exc:
    raise OSError('Extract to a writable folder. 書き込める場所に展開してください。') from exc
tempfile.tempdir=str(DATA/'temp')
MANIFEST = json.loads(Path(__file__).with_name('components.json').read_text('utf8'))
BLOCK = 1024 * 1024
VERSION = 'f5917dd'
TERMS = {'anima':'CircleStone.md', 'cosmos':'NVIDIA-Open-Model.txt',
         'qwen':'Apache-2.0.txt','decoder':'TAEHV.txt','engine':'stable-diffusion.cpp.txt'}


def terms_version():
    digest=hashlib.sha256(Path(__file__).with_name('components.json').read_bytes())
    for path in [HOME/'NOTICE.txt',*(HOME/'licenses'/name for name in TERMS.values())]:
        digest.update(path.read_bytes())
    return digest.hexdigest()


def child_env(gpu):
    env = os.environ.copy()
    env['PATH'] = str(HOME/'runtime') + os.pathsep + env.get('PATH','')
    if gpu:
        env.update(CUDA_MODULE_LOADING='LAZY', CUDA_CACHE_MAXSIZE='1073741824')
        # Retain compiled kernels across sd-server restarts even when the
        # Windows driver cache is unavailable. Never override a user's path.
        if not env.get('CUDA_CACHE_PATH'):
            cache = DATA/'cuda-cache'
            try:
                cache.mkdir(parents=True, exist_ok=True)
            except OSError:
                pass
            else:
                env['CUDA_CACHE_PATH'] = str(cache)
    return env


def choose_folder(folder, language=None):
    proc = subprocess.run([HOME/'Anima Lite Portable.exe','--folder',str(folder),language if language in ('ja','en') else 'auto'],
                          capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW)
    if proc.returncode == 2:
        raise ValueError('Anima Lite を手前に戻して、もう一度お試しください。')
    if proc.returncode:
        raise ValueError('フォルダーを選択できません。')
    return proc.stdout.decode('utf-8').strip()


def has_cuda():
    try:
        p = subprocess.run(['nvidia-smi.exe','--query-gpu=driver_version','--format=csv,noheader'],
                           timeout=4, capture_output=True, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
        if int(p.stdout.split(b'.',1)[0]) < 527:return False
        import ctypes
        cuda=ctypes.WinDLL('nvcuda.dll',winmode=0x800)
        count=ctypes.c_int()
        return cuda.cuInit(0)==0 and cuda.cuDeviceGetCount(ctypes.byref(count))==0 and count.value>0
    except (AttributeError, OSError, ValueError, subprocess.SubprocessError):
        return False


def source_roots():
    """Only explicit folders and known installation layouts. Never scan a disk."""
    strata = LOCAL/'StrataChatRemote'
    yield HOME
    yield LOCAL/'AnimaLiteStandalone'
    yield strata
    try:
        stored = json.loads((strata/'components.json').read_text('utf8')).get('folder')
        if stored and Path(stored).is_absolute():
            yield Path(stored)
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    for path in os.environ.get('ANIMA_ASSETS','').split(os.pathsep):
        if path and Path(path).is_absolute():
            yield Path(path)


def model_options(root, row):
    file = row['file']
    for directory in (root, root/'models', root/'anima', root/'models/anima',
                      root/'anima12b/models', root/'anima/models'):
        yield directory/file
        original = unquote(urlsplit(row['url']).path.split('/')[-1])
        if file != original:
            yield directory/original


def engine_options(root, device):
    name = 'cuda12' if device == 'gpu' else 'cpu'
    for sub in ('',name,'art_'+device,'runtime/'+name,'engines/art_'+device,
                'engines/'+device, 'engines/'+VERSION+'/'+device, VERSION+'/'+device):
        yield root/sub


class Paused(Exception):
    pass


class SecureRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != 'https':
            raise ValueError('ダウンロード先を確認できません。')
        return super().redirect_request(req,fp,code,msg,headers,newurl)


@contextmanager
def windows_https(url,offset):
    """WinHTTP uses Schannel, including Windows' normal automatic root retrieval.
    No certificate exceptions or custom roots. Only the pinned downloads use it.
    """
    import ctypes as c
    from ctypes.wintypes import BOOL, DWORD, HANDLE, LPCWSTR
    parts=urlsplit(url)
    if parts.scheme!='https' or parts.port not in (None,443):
        raise ValueError('HTTPS 接続を確認してください。')
    lib=c.WinDLL('winhttp.dll',use_last_error=True)
    def call(name,result,types,*values):
        f=getattr(lib,'WinHttp'+name)
        f.restype=result
        f.argtypes=types
        value=f(*values)
        if not value:raise c.WinError(c.get_last_error())
        return value
    session=call('Open',HANDLE,[LPCWSTR,DWORD,LPCWSTR,LPCWSTR,DWORD],'AnimaLite/1.0',4,None,None,0)
    handles=[session]
    try:
        call('SetTimeouts',BOOL,[HANDLE]+[c.c_int]*4,session,8000,10000,10000,15000)
        host=call('Connect',HANDLE,[HANDLE,LPCWSTR,c.c_ushort,DWORD],session,parts.hostname,443,0)
        handles.append(host)
        req=call('OpenRequest',HANDLE,[HANDLE,LPCWSTR,LPCWSTR,LPCWSTR,LPCWSTR,c.c_void_p,DWORD],
                 host,'GET',parts.path,None,None,None,0x00800000)
        handles.append(req)
        # WINHTTP_OPTION_REDIRECT_POLICY_NEVER_REDIRECT_HTTPS_TO_HTTP
        policy=DWORD(1)
        call('SetOption',BOOL,[HANDLE,DWORD,c.c_void_p,DWORD],req,88,c.byref(policy),c.sizeof(policy))
        headers='Accept-Encoding: identity\r\n'
        if offset:
            headers+=f'Range: bytes={offset}-\r\n'
        call('SendRequest',BOOL,[HANDLE,LPCWSTR,DWORD,c.c_void_p,DWORD,DWORD,c.c_size_t],
             req,headers,len(headers),None,0,0,0)
        call('ReceiveResponse',BOOL,[HANDLE,c.c_void_p],req,None)
        def header(key):
            value=c.create_unicode_buffer(256)
            size=DWORD(c.sizeof(value))
            call('QueryHeaders',BOOL,[HANDLE,DWORD,LPCWSTR,c.c_void_p,c.POINTER(DWORD),c.c_void_p],
                 req,key,None,value,c.byref(size),None)
            return value.value
        status=int(header(19))  # WINHTTP_QUERY_STATUS_CODE
        if status not in (200,206):
            err=OSError('HTTP response')
            err.code=status
            raise err
        buffer=c.create_string_buffer(BLOCK)
        class Response:
            def read(self,n):
                received=DWORD()
                call('ReadData',BOOL,[HANDLE,c.c_void_p,DWORD,c.POINTER(DWORD)],
                     req,buffer,min(n,BLOCK),c.byref(received))
                return buffer[:received.value]
        response=Response()
        response.status=status
        response.headers={'Content-Range':header(53)} if status==206 else {}
        yield response
    finally:
        for handle in reversed(handles):
            call('CloseHandle',BOOL,[HANDLE],handle)


def fetch(row, target, check, progress, opener=None):
    """A .part is never used as a model. Resume only a matching byte range."""
    target.parent.mkdir(parents=True,exist_ok=True)
    temp = target.with_suffix(target.suffix+'.part')
    opener = opener or urllib.request.build_opener(SecureRedirect)
    native=False
    for attempt in range(3):
        check()
        try:
            offset = temp.stat().st_size if temp.is_file() else 0
            if offset > row['size']:
                temp.unlink()
                offset=0
            if offset < row['size']:
                headers={'User-Agent':'AnimaLite/1.0','Accept-Encoding':'identity'}
                if offset:
                    headers['Range']='bytes=%d-'%offset
                request=urllib.request.Request(row['url'],headers=headers)
                try:
                    stream=windows_https(row['url'],offset) if native else opener.open(request,timeout=30)
                except OSError as exc:
                    if not isinstance(getattr(exc,'reason',exc),ssl.SSLCertVerificationError):
                        raise
                    # A clean Windows installation may not have cached roots for
                    # all the CDN hosts in the store visible to OpenSSL yet.
                    native=True
                    stream=windows_https(row['url'],offset)
                with stream as response:
                    if response.status==200:
                        offset=0
                    elif response.status!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {offset}-'):
                        temp.unlink(missing_ok=True)
                        raise OSError('Invalid range')
                    progress(offset)
                    with temp.open('ab' if offset else 'wb') as out:
                        while chunk:=response.read(BLOCK):
                            check()
                            offset+=len(chunk)
                            if offset>row['size']:
                                raise ValueError('ファイルのサイズが一致しません。再試行してください。')
                            out.write(chunk)
                            progress(offset)
            if offset!=row['size']:
                raise OSError('Incomplete download')
            if not verified(temp,row,check):
                temp.unlink(missing_ok=True)
                raise ValueError('ファイルのSHA-256が一致しません。再試行してください。')
            check()
            os.replace(temp,target)
            return
        except (OSError,http.client.HTTPException) as exc:
            if attempt==2:
                if getattr(exc,'winerror',0) in (12037,12038,12045,12175):
                    raise ValueError('配布先の証明書を確認できません。PCの日時とWindowsの証明書更新を確認し、再開してください。') from exc
                code=getattr(exc,'code',None) or getattr(exc,'winerror',None)
                clue=f'（{code}）' if code else ''
                raise ValueError(f'{row["file"]} の取得に失敗しました{clue}。接続と空き容量を確認し、再開してください。') from exc
            time.sleep(1+attempt)


def fingerprint(path):
    s=path.stat()
    return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)


def verified(path,row,check):
    try:
        if not path.is_file() or path.stat().st_size!=row['size']:
            return False
        h=hashlib.sha256()
        with path.open('rb') as f:
            while block:=f.read(BLOCK):
                check()
                h.update(block)
        return h.hexdigest()==row['sha']
    except OSError:
        return False


def extract(zip_path, folder, allowed, check):
    # Use fixed destination names, never archive member paths.
    with zipfile.ZipFile(zip_path) as archive:
        for info in archive.infolist():
            check()
            name=info.filename.rsplit('/',1)[-1]
            if name not in allowed or info.is_dir():
                continue
            if info.file_size!=allowed[name]['size']:
                raise ValueError('エンジンの展開サイズが一致しません。')
            with archive.open(info) as src,(folder/name).open('wb') as dest:
                while chunk:=src.read(BLOCK):
                    check()
                    dest.write(chunk)


def binaries(device):
    return {k:v for k,v in MANIFEST['engines'][device].items() if k.endswith(('.exe','.dll'))}


def engine_ok(path, device, check):
    if not (path/'sd-cli.exe').is_file():
        return False
    expected=binaries(device)
    # Avoid loading an unlisted backend from an unrelated sd.cpp build.
    if any(f.name not in expected for f in path.glob('*.dll')):
        return False
    return all(verified(path/name,row,check) for name,row in expected.items())


class Setup:
    def __init__(self, data, roots=None):
        self.data=data
        self.roots=roots
        self.lock=threading.RLock()
        self.cancel=threading.Event()
        self.thread=None
        self.active={}
        self.checks={}
        self.state=dict(phase='idle',message='',device='',total=0,done=0)
        self.acceptance=data/'accepted-terms.txt'

    def running(self):
        return self.thread is not None and self.thread.is_alive()

    def update(self,**values):
        with self.lock:
            self.state.update(values)

    def status(self):
        with self.lock:
            return self.state.copy()

    def check(self):
        if self.cancel.is_set():
            raise Paused

    def valid(self,device):
        try:
            return device in self.active and all(fingerprint(p)==s for p,s in self.checks[device].items())
        except OSError:
            return False

    def accepted(self,revision):
        try:
            return self.acceptance.read_text('ascii').strip()==revision
        except (OSError,UnicodeError):
            return False

    def confirm(self,device,revision,consent):
        with self.lock:
            if (consent is not True or self.state['phase']!='review' or self.running()
                    or device!=self.state['device'] or self.state.get('revision')!=revision
                    or revision!=terms_version()):
                raise ValueError('最新の利用条件と準備内容を再確認してください。')
            self.data.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=self.data) as tmp:
                flag=Path(tmp)/'accepted'
                flag.write_text(revision,'ascii')
                os.replace(flag,self.acceptance)
            return self.start(device,force=True)

    def start(self,device,force=False):
        if device not in ('cpu','gpu'):
            raise ValueError('描画デバイスを確認してください。')
        with self.lock:
            if self.running():
                return self.status()
            if not force and self.valid(device) and self.state['device']==device and self.state['phase']=='ready':
                return self.status()
            self.active.clear()
            self.checks.clear()
            self.cancel.clear()
            self.state=dict(phase='checking',message='既存ファイルを確認中',device=device,done=0,total=0)
            self.thread=threading.Thread(target=self._run,args=(device,),daemon=False)
            self.thread.start()
            return self.status()

    def _run(self,device):
        try:
            self.prepare(device)
        except Paused:
            self.update(phase='paused',message='準備を中断しました。取得済みのデータは再開時に使います。')
        except ValueError as exc:
            self.update(phase='failed',message=str(exc))
        except (OSError,zipfile.BadZipFile) as exc:
            self.update(phase='failed',message=f'ファイルを準備できません。空き容量と書き込み先を確認してください（{getattr(exc,"winerror",None) or type(exc).__name__}）。')
        except Exception as exc:
            self.update(phase='failed',message='準備中にエラーが発生しました（'+type(exc).__name__+'）。')

    def prepare(self,device):
        import portable
        job=portable.Installation(self)
        job.plan()
        revision=terms_version()
        if not self.accepted(revision):
            self.check()
            self.update(phase='review',message='初回の準備と利用条件',device=device,
                        revision=revision,total=job.state['download'],done=0,
                        engineReused=not job.packs,cached=bool(job.packs) and not any(
                            p.suffix=='.zip' for _,p in job.downloads),
                        available=[not any(m['file']==r['file'] for r,_ in job.downloads)
                                   for m in MANIFEST['models']])
            return
        if job.changed:job.execute()
        self.check()
        models=[HOME/'models'/r['file'] for r in MANIFEST['models']]
        engines=HOME/'engines'/VERSION
        checks={HOME/rel:fingerprint(HOME/rel) for rel in job.rows}
        with self.lock:
            for kind in ('cpu','gpu'):
                self.active[kind]=(engines/kind/'sd-cli.exe',*models)
                self.checks[kind]=checks
            self.update(phase='ready',message='準備完了',done=0,total=0,
                        models=list(map(str,models)),engine=str(engines))


setup=Setup(DATA)


def paths(device):
    with setup.lock:
        if not setup.valid(device):
            raise ValueError('モデルかエンジンの準備が必要です。設定から再確認してください。')
        return setup.active[device]
