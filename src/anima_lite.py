"""Anima Lite for Windows. The application owns its local gallery and settings."""
from contextlib import closing
from datetime import date
from functools import lru_cache
import ctypes
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import msvcrt
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import subprocess
import threading
import time
import webbrowser

from PIL import Image
from job_control import Cancelled
import assets
import portable
import art_engine as engine
import renderer as preview
import lite_store
import lite_tags
from lite_jobs import Job

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'anima'
DATA = assets.DATA
TYPES = {'index.html':'text/html; charset=utf-8', 'lite.css':'text/css; charset=utf-8',
         'lite.js':'text/javascript; charset=utf-8','mark.svg':'image/svg+xml'}
TYPES.update({k:'text/javascript; charset=utf-8' for k in ('language.js','prompt.js','tools.js','portable.js')})
EXTENSIONS = {'.'+key:key for key in preview.FORMATS} | {'.jpeg':'jpg'}
OLD_NAME = re.compile(r'\d{8}-\d{6}-\d{6}_(.+)_(\d+)x(\d+)_s(\d+)_steps(\d+)_cfg([\d.]+)\.webp')


def settings(raw):
    def number(key, low, high, integer=False):
        v = raw.get(key)
        if type(v) not in ((int,) if integer else (int,float)) or not low <= v <= high:
            raise ValueError('数値を確認してください。')
        return v

    prompt = raw.get('prompt')
    if not isinstance(prompt,str) or not prompt.strip() or '\0' in prompt:
        raise ValueError('プロンプトを入力してください。')
    width, height = preview.dimensions(str(raw.get('width')), str(raw.get('height')))
    device = raw.get('device')
    if device not in ('gpu','cpu'):
        raise ValueError('描画に使うデバイスを選択してください。')
    seed = secrets.randbelow(2**31) if raw.get('random') is True else number('seed',0,2**31-1,True)
    name, name2 = raw.get('lora',''), raw.get('lora2','')
    if not isinstance(name,str) or not isinstance(name2,str):
        raise ValueError('LoRAを選び直してください。')
    if name and name == name2:
        raise ValueError('2つ目には別のLoRAを選んでください。')
    fmt = raw.get('format','webp')
    if fmt == 'jpeg':
        fmt = 'jpg'
    if not isinstance(fmt,str) or fmt not in preview.FORMATS:
        raise ValueError('保存形式を選び直してください。')
    return dict(prompt=prompt.strip(),width=width,height=height,name=name,seed=seed,format=fmt,
                name2=name2,strength2=number('strength2',0,2) if 'strength2' in raw else preview.STRENGTH,
                strength=number('strength',0,2),steps=number('steps',1,100,True),
                cfg=number('cfg',0.1,30),quality=number('quality',0 if fmt=='png' else 1,100,True),
                device=device,hold=raw.get('hold') is True)


def image_id(path,info=None):
    if info is None:info=path.lstat()
    if (not stat.S_ISREG(info.st_mode) or
            getattr(info,'st_file_attributes',0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError('通常の画像ファイルを選んでください。')
    key = f'{path.name}/{info.st_size}/{info.st_mtime_ns}'
    return hashlib.sha256(key.encode()).hexdigest()[:24]


def catalog():
    DATA.mkdir(exist_ok=True,parents=True)
    db = sqlite3.connect(DATA/'gallery.sqlite3',isolation_level=None)
    db.execute('CREATE TABLE IF NOT EXISTS images(id TEXT PRIMARY KEY, info TEXT NOT NULL)')
    db.execute('CREATE TABLE IF NOT EXISTS state(k TEXT PRIMARY KEY, value TEXT NOT NULL)')
    return db


@lru_cache(maxsize=128)
def thumbnail(path,key):
    # Key includes size and mtime. Reopening a tab does not re-encode every preview.
    fmt=preview.FORMATS[EXTENSIONS[path.suffix.lower()]]
    with Image.open(path,formats=[fmt]) as im, io.BytesIO() as out:
        im.thumbnail((176,176))
        im.save(out,format='WEBP',quality=80)
        return out.getvalue()


def legacy(path):
    info = dict(title=path.name,legacy=True,format=EXTENSIONS[path.suffix.lower()])
    match = OLD_NAME.fullmatch(path.name)
    if match:
        label,w,h,seed,steps,cfg = match.groups()
        name,_,strength = label.rpartition('_')
        try:
            info.update(width=int(w),height=int(h),seed=int(seed),steps=int(steps),cfg=float(cfg),
                        name=(name+'.safetensors' if name else ''),strength=float(strength or 0),
                        quality=preview.QUALITY)
        except ValueError:
            pass
    return info


class AnimaLite(ThreadingHTTPServer):
    request_queue_size = 24
    allow_reuse_address = False
    daemon_threads = True

    def __init__(self):
        super().__init__(('127.0.0.1',0),Handler)
        self.origin = 'http://127.0.0.1:' + str(self.server_port)
        self.prefix = '/' + secrets.token_urlsafe(24) + '/'
        self.files = {}
        self.job = None
        self.export=portable.Export()
        self.cuda = assets.has_cuda()
        self.mode=assets.PACKAGE.get('mode','')
        if self.mode in ('gpu','cpu') and all((assets.HOME/'engines'/assets.VERSION/k/'sd-cli.exe').is_file() for k in ('gpu','cpu')):
            self.mode='both'
        self.lock = threading.Lock()
        self.last = time.monotonic()
        self.closing = False
        self.timeout = .5
        self.state_lock=threading.RLock()
        self.state={}
        if (DATA/'gallery.sqlite3').is_file():
            with closing(catalog()) as db:
                self.state={k:json.loads(v) for k,v in db.execute('SELECT k,value FROM state')}
        self.prefs=dict(dictionaries=lite_tags.DEFAULT.copy(),suggest=True,rows=6,autoFormat=False,
                        folder='',daily=False,embed=True,remember=True,idle=60)
        self.prefs.update(self.state.get('prefs',{}))
        if assets.PORTABLE:
            location=self.prefs['folder']
            if location=='@pictures':self.prefs['folder']=str(preview.PICTURES)
            elif location.startswith('@/'):
                rel=Path(location[2:])
                self.prefs['folder']=str(assets.HOME/rel) if not rel.anchor and '..' not in rel.parts else ''
            elif location and not Path(location).is_dir():self.prefs['folder']=''
        self.tags=lite_tags.Dictionary(ROOT / 'tags',DATA/'tags')
        self.tags.recent=self.state.get('recent',{})

    @property
    def folder(self):
        return Path(self.prefs['folder']) if self.prefs['folder'] else preview.OUTPUT

    def persist(self,key,data):
        with self.state_lock, closing(catalog()) as db:
            db.execute('INSERT OR REPLACE INTO state VALUES (?,?)',(key,json.dumps(data,ensure_ascii=False)))
            self.state[key]=data

    def preferences(self,raw):
        with self.state_lock:
            p=self.prefs.copy()
            if raw.get('language') in ('ja','en'):p['language']=raw['language']
            for k in ('suggest','daily','embed','remember','autoFormat'):
                if type(raw.get(k)) is bool:p[k]=raw[k]
            if raw.get('rows') in (4,6,8,10):p['rows']=raw['rows']
            if raw.get('idle') in (0,30,60,120):p['idle']=raw['idle']
            if isinstance(raw.get('dictionaries'),dict):
                p['dictionaries']={k:raw['dictionaries'].get(k) is True for k in lite_tags.FILES}
            if raw.get('pictures') is True:
                preview.PICTURES.mkdir(parents=True,exist_ok=True)
                p['folder']=str(preview.PICTURES)
            elif raw.get('resetFolder') is True:p['folder']=''
            elif raw.get('folder') and raw['folder']==getattr(self,'picked',None):p['folder']=self.picked
            stored=p.copy()
            if assets.PORTABLE and p['folder']:
                path=Path(p['folder'])
                if path==preview.PICTURES:stored['folder']='@pictures'
                elif path.is_relative_to(assets.HOME):stored['folder']='@/'+path.relative_to(assets.HOME).as_posix()
            self.persist('prefs',stored)
            self.prefs=p
            if not p['remember']:self.persist('draft',{})
            return p

    def trigger(self,raw):
        name=raw.get('name')
        if name not in engine.lora_list()['names']:raise ValueError('LoRAを選び直してください。')
        path=engine.LORA_DIR/name
        cachekey=image_id(path)
        with self.state_lock:
            saved=dict(self.state.get('triggers',{}))
            if 'text' in raw:
                if not isinstance(raw['text'],str) or len(raw['text'])>2000:raise ValueError('キーワードが長すぎます。')
                if raw['text'].strip(): saved[cachekey]=raw['text'].strip()
                else:saved.pop(cachekey,None)
                self.persist('triggers',saved)
            return dict(text=saved.get(cachekey) or lite_store.trigger_words(path),manual=cachekey in saved)

    def favorite(self,raw):
        name=raw.get('title','')
        if not isinstance(name,str) or not 1<=len(name.strip())<=80:raise ValueError('名前を入力してください。')
        name=name.strip()
        with self.state_lock:
            saved=self.state.get('favorites',{}).copy()
            if raw.get('remove') is True:saved.pop(name,None)
            else:
                if not isinstance(raw.get('data'),dict):raise ValueError('設定を確認してください。')
                params=settings(dict(raw['data'],random=False))
                saved[name]=dict(params,random=raw['data'].get('random') is True)
            self.persist('favorites',saved)
            return saved

    def imported(self,blob):
        data=lite_store.import_image(blob)
        if data:return data
        # Also restore an identical local file saved without embedded settings.
        for row in self.history():
            if 'prompt' not in row:continue
            path=self.files[row['id']]
            if path.stat().st_size==len(blob) and path.read_bytes()==blob:
                return lite_store.portable(row)
        raise ValueError('この画像に対応する生成情報がありません。入力内容は変更していません。')

    def samples(self):
        result = []
        for item in json.loads((ROOT/'samples.json').read_text('utf-8')):
            path = ROOT / 'samples' / item['file']
            if path.is_file():
                key = image_id(path)
                result.append(dict(id=key,title=item['title'],width=512,height=512,prompt=item['prompt'],
                                   seed=item['seed'],steps=8,cfg=1,name=item.get('name',''),strength=.6,sample=True))
                self.files[key] = path
        return result

    def history(self):
        folder=self.folder
        if not folder.is_dir():return []
        paths={}
        folders=[folder]
        custom=folder!=preview.OUTPUT
        # Windows directory entries already carry size, attributes and mtime.
        # Check the full path again on fetch. Only descend into one date level.
        for directory in folders:
            try:
                with os.scandir(directory) as entries:
                    for entry in entries:
                        try:
                            if directory==folder and re.fullmatch(r'\d{4}-\d{2}-\d{2}',entry.name):
                                info=entry.stat(follow_symlinks=False)
                                if stat.S_ISDIR(info.st_mode) and not getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT:
                                    folders.append(Path(entry.path))
                                continue
                            if custom and not re.match(r'^\d{8}-\d{6}-\d{6}_',entry.name):continue
                            if os.path.splitext(entry.name)[1].lower() not in EXTENSIONS: continue
                            path=Path(entry.path)
                            paths[image_id(path,entry.stat(follow_symlinks=False))]=path
                        except (ValueError,OSError):continue
            except FileNotFoundError:
                continue
        records={}
        if paths and (DATA/'gallery.sqlite3').is_file():
            with closing(catalog()) as db:
                ids=list(paths)
                for i in range(0,len(ids),500):
                    part=ids[i:i+500]
                    marks=','.join('?' for _ in part)
                    for key,info in db.execute(f'SELECT id,info FROM images WHERE id IN ({marks})',part):
                        records[key]=json.loads(info)
        self.files.update(paths)
        return [{'format':EXTENSIONS[path.suffix.lower()]} | (records.get(key) or legacy(path)) | {'id':key}
                for key,path in sorted(paths.items(),key=lambda x:x[1].name,reverse=True)]

    def _one(self,params,control,embed):
        start=time.monotonic()
        control.lite_metadata=lite_store.embedded(params) if embed else {}
        path,adapter=preview.generate(control=control,**params)
        key=image_id(path)
        self.files[key]=path
        info=dict(params,id=key,title=path.name,seconds=round(time.monotonic()-start,2),
                  execution=control.art_execution,**adapter)
        info['name']=adapter.get('lora','')
        info['name2']=adapter.get('lora2','')
        try:
            with closing(catalog()) as db:
                db.execute('INSERT OR REPLACE INTO images VALUES (?,?)',
                           (key,json.dumps(info,ensure_ascii=False)))
        except (OSError,sqlite3.Error):
            info['notice']='画像を保存しました。生成条件の記録には失敗しました。'
        return info

    def render(self,raw):
        return self.batch(dict(raw,count=1))['items'][0]

    def batch(self,raw):
        params=settings(raw)
        count=raw.get('count',1)
        if type(count) is not int or count not in (1,2,4,8):
            raise ValueError('生成枚数を選んでください。')
        folder=self.folder
        if self.prefs['folder'] and not folder.is_dir():
            raise ValueError('保存先が見つかりません。設定から選び直してください。')
        if self.prefs['daily']:
            folder=folder/date.today().isoformat()
            if folder.is_symlink() or folder.is_junction():raise ValueError('日付フォルダーを確認してください。')
        idle=self.prefs['idle']
        params['hold']=params['hold'] and bool(idle)
        control=Job(count,params,idle,folder)
        embed=self.prefs['embed']
        with self.lock:
            if self.export.running():raise ValueError('処理中です。')
            if self.job:raise ValueError('画像を生成中です。完了後にもう一度お試しください。')
            self.job=control
        result={'items':control.completed}
        try:
            first=params['seed']
            for i in range(count):
                control.check()
                control.begin(i+1)
                # One random starting seed or an explicit seed; each subsequent image is reproducible.
                params['seed']=(first+i)%(2**31)
                info=self._one(params,control,embed)
                control.completed.append(info)
            return result
        except Cancelled:
            if count==1:raise
            return dict(result,cancelled=True)
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            if not control.completed:raise
            return dict(result,partialError=str(exc))
        finally:
            if count>1 and (control.lite_cpu or not params['hold'] or control.is_set()
                            or params['cfg']!=1 or params['steps']!=8 or len(control.completed)<count):
                engine.release()
            with self.lock:
                self.job=None
            control.finished.set()

    def dispatch(self, action, raw):
        self.last = time.monotonic()
        if action == 'close':
            self.closing = True
            return {}
        if action in ('init','ping'):
            self.closing = False
        if action == 'init':
            return dict(samples=self.samples(),history=self.history(),names=engine.lora_list()['names'],
                        cuda=self.cuda,portable=assets.PORTABLE,mode=self.mode,pictures=str(preview.PICTURES),
                        model=engine.MODEL,example=preview.EXAMPLE,seed=preview.SEED,
                        avif=preview.has_avif(), prefs=self.prefs,defaultFolder=str(preview.OUTPUT),
                        favorites=self.state.get('favorites',{}),draft=self.state.get('draft',assets.PACKAGE.get('draft',{})) if self.prefs['remember'] else {})
        if action=='portable-info':return portable.system_info()
        if action=='portable-pick':
            folder=assets.choose_folder(Path.home(), self.prefs.get('language'))
            return self.export.pick(folder)
        if action=='portable-status':return self.export.status()
        if action=='portable-stop':
            self.export.cancel.set()
            return self.export.status()
        if action in ('portable-scan','portable-start','portable-storage'):
            with self.lock:
                if self.job or assets.setup.running() or self.export.running():
                    raise ValueError('処理中です。')
                if action=='portable-storage':
                    return portable.set_storage(raw.get('portable'))
                if action=='portable-start':
                    if self.export.repair:engine.release()
                    return self.export.begin(raw.get('approved'))
                opts=dict(mode=raw.get('mode'),portable=raw.get('portable') is True,extra=raw.get('extra') is True)
                if isinstance(raw.get('draft'),dict):
                    draft=raw['draft']
                    settings(draft)
                    opts['draft']={k:draft[k] for k in ('prompt','width','height','steps','cfg','strength','strength2',
                        'seed','format','quality','random','lora','lora2','hold','count') if k in draft}
                return self.export.start(opts,raw.get('repair') is True)
        if action=='setup-status':return assets.setup.status()
        if action=='setup-pause':
            assets.setup.cancel.set()
            return assets.setup.status()
        if action in ('setup-start','setup-source','setup-clear','setup-recheck','setup-accept'):
            device=raw.get('device')
            if device not in ('gpu','cpu') or device=='gpu' and not self.cuda:
                raise ValueError('この環境ではCPUを選んでください。')
            if action=='setup-source':
                folder=assets.choose_folder(Path.home(), self.prefs.get('language'))
                if not folder:return assets.setup.status()
            with self.lock:
                if self.export.running():raise ValueError('処理中です。')
                if self.job:
                    raise ValueError('画像の生成中です。')
                if action=='setup-accept':
                    return assets.setup.confirm(device,raw.get('revision'),raw.get('consent'))
                if action in ('setup-source','setup-clear'):
                    engine.release()
                    assets.setup.edit_roots(folder if action=='setup-source' else '')
                if action=='setup-recheck':
                    engine.release()
                return assets.setup.start(device,force=action=='setup-recheck')
        if action=='preferences':return self.preferences(raw)
        if action=='draft':
            if self.prefs['remember']:
                self.persist('draft',raw)
            return {}
        if action=='pick-folder':
            path=assets.choose_folder(self.folder, self.prefs.get('language'))
            if path:self.picked=path
            return dict(folder=path)
        if action=='favorite':return self.favorite(raw)
        if action=='trigger':return self.trigger(raw)
        if action=='tags-open':
            if not self.tags.folder.is_dir():raise ValueError('タグ辞書のフォルダーが見つかりません。')
            os.startfile(self.tags.folder)
            return {}
        if action=='tags-prepare':
            return self.tags.prepare(self.prefs['dictionaries'],raw.get('force') is True)
        if action=='tags-status':return self.tags.status()
        if action=='tags':
            return self.tags.search(raw,self.prefs['dictionaries']) if self.prefs['suggest'] else []
        if action=='tag-used':
            tag=raw.get('tag')
            if isinstance(tag,str) and 0<len(tag)<512:
                with self.state_lock:
                    recent=self.tags.recent
                    recent.pop(tag,None)
                    recent[tag]=time.time_ns()
                    while len(recent)>200:recent.pop(next(iter(recent)))
                    self.persist('recent',recent)
            return {}
        if action=='progress':
            job=self.job
            if not job:return {}
            status=job.status()
            if raw.get('received')==len(status['items']):status.pop('items')
            return status
        if action == 'ping':
            return {}
        if action == 'history':
            return self.history()
        if action in ('loras','open-loras'):
            return engine.lora_list(action=='open-loras')
        if action == 'output':
            if not self.prefs['folder']:self.folder.mkdir(exist_ok=True)
            if not self.folder.is_dir():raise ValueError('設定から保存先を選び直してください。')
            os.startfile(self.folder)
            return {}
        if action == 'generate':
            return self.batch(raw) if 'count' in raw else self.render(raw)
        if action == 'stop':
            with self.lock:
                if self.job:
                    self.job.cancel()
            return {}
        if action == 'release':
            with self.lock:
                if not self.job:
                    engine.release()
            return {}
        raise ValueError('操作を確認してください。')

    def run(self):
        try:
            while True:
                self.handle_request()
                if time.monotonic()-self.last > (3 if self.closing else 180):
                    if self.closing or not self.job:
                        break
        finally:
            assets.setup.cancel.set()
            self.export.cancel.set()
            if self.export.thread:self.export.thread.join()
            with self.lock:
                job = self.job
                if job:
                    job.cancel()
            if job:
                job.finished.wait(5)
            engine.release()


class Handler(BaseHTTPRequestHandler):
    # Reuse Edge's loopback sockets for completion, thumbnails and progress.
    protocol_version='HTTP/1.1'
    disable_nagle_algorithm=True
    timeout=25

    def log_message(self,*args):
        pass

    def send(self, data, mime='application/json; charset=utf-8', status=200):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def valid(self):
        return (self.headers.get('Host') == self.server.origin[7:] and
                self.path.startswith(self.server.prefix))

    def do_GET(self):
        if not self.valid():
            return self.send_error(404)
        route = self.path[len(self.server.prefix):] or 'index.html'
        try:
            if route in TYPES:
                return self.send((ASSETS/route).read_bytes(),TYPES[route])
            if route.startswith('license/') and route[8:] in assets.TERMS:
                return self.send((assets.HOME/'licenses'/assets.TERMS[route[8:]]).read_bytes(),
                                 'text/plain; charset=utf-8')
            if route=='license/notice':
                return self.send((assets.HOME/'NOTICE.txt').read_bytes(),'text/plain; charset=utf-8')
            kind,_,key = route.partition('/')
            path = self.server.files.get(key)
            if kind in ('image','thumb') and path and image_id(path)==key:
                fmt = preview.FORMATS[EXTENSIONS[path.suffix.lower()]]
                if kind=='image':
                    return self.send(path.read_bytes(),'image/'+fmt.lower())
                return self.send(thumbnail(path,key),'image/webp')
        except (OSError,ValueError,Image.DecompressionBombError):
            pass
        self.send_error(404)

    def do_POST(self):
        if not self.valid() or self.headers.get('Origin') != self.server.origin:
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length','0'))
            action=self.path[len(self.server.prefix):]
            if not 0 < size <= (64*1024*1024 if action=='import' else 256*1024):
                return self.send_error(413)
            if action=='import':
                result=self.server.imported(self.rfile.read(size))
            else:
                data=json.loads(self.rfile.read(size))
                if not isinstance(data,dict):
                    return self.send_error(400)
                result=self.server.dispatch(action,data)
        except Cancelled:
            result = {'cancelled':True}
        except preview.GPUUnavailable as exc:
            result = {'error':str(exc),'canUseCpu':True}
        except ValueError as exc:
            result = {'error':str(exc)}
        except (OSError,subprocess.SubprocessError,sqlite3.Error,OverflowError) as exc:
            result = {'error':f'処理を完了できませんでした。{exc}'}
        try:
            self.send(json.dumps(result,ensure_ascii=False).encode('utf8'))
        except ConnectionError:
            pass


def open_window(url):
    edge = Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
    if edge.is_file():
        subprocess.Popen([str(edge),'--app='+url,'--no-first-run','--disable-background-mode',
                          '--user-data-dir='+str(DATA/'Edge'),'--window-size=1320,900'])
    elif not webbrowser.open(url):
        raise OSError('ブラウザーを起動できません。')


def launch():
    DATA.mkdir(parents=True,exist_ok=True)
    with (DATA/'application.lock').open('a+b') as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            raise ValueError('Anima Lite はすでに起動しています。閉じた直後は数秒待ってください。') from None
        with AnimaLite() as server:
            open_window(server.origin + server.prefix)
            server.run()


if __name__ == '__main__':
    try:
        launch()
    except Exception as error:
        ctypes.windll.user32.MessageBoxW(None,str(error),'Anima Lite Portable',16)
