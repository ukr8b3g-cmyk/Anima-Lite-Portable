"""Build and verify movable installations without exporting the user's profile."""
from pathlib import Path
import hashlib
import json
import os
import platform
import shutil
import stat
import subprocess
import tempfile
import threading
import time
import assets

NAME='Anima Lite Portable'
EXE=NAME+'.exe'
DEVICES={'cpu':('cpu',),'gpu':('gpu',),'both':('cpu','gpu')}
MANIFEST='portable-files.json'
MARKER='portable.json'


def inside(root, rel):
    # A user-selected folder is not permission to follow junctions inside it.
    parts=Path(rel)
    if not parts.parts or parts.anchor or '..' in parts.parts or ':' in str(parts):
        raise ValueError('保存先を確認してください。')
    p=root
    for name in parts.parts:
        p=p/name
        try:
            info=p.lstat()
        except FileNotFoundError:
            continue
        if (getattr(info,'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT
                or stat.S_ISLNK(info.st_mode) or getattr(info,'st_nlink',1)>1 and stat.S_ISREG(info.st_mode)):
            raise ValueError('リンクを含む保存先は使用できません。')
    return p


def describe(path,check):
    size=path.stat().st_size
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        while chunk:=stream.read(assets.BLOCK):
            check()
            digest.update(chunk)
    return dict(size=size,sha=digest.hexdigest())


def installation(folder):
    folder=Path(folder).resolve(strict=True)
    if folder==assets.HOME or folder.is_relative_to(assets.HOME):
        raise ValueError('実行中のフォルダーの外を選んでください。')
    if (not (folder/NAME).exists() and (folder/'Anima Lite').is_dir()
            and ((folder/'Anima Lite'/EXE).is_file() or (folder/'Anima Lite/Anima Lite.exe').is_file())):
        folder=inside(folder,'Anima Lite')
    if not ((folder/MANIFEST).is_file() or (folder/'Anima Lite.exe').is_file()):
        folder=inside(folder,NAME)
    if folder==assets.HOME or folder in assets.HOME.parents or folder.is_relative_to(assets.DATA):
        raise ValueError('実行中のフォルダーの外を選んでください。')
    if folder.exists() and (not folder.is_dir() or (any(folder.iterdir()) and not (
            inside(folder,MANIFEST).is_file() or (inside(folder,'Anima Lite.exe').is_file() and
            inside(folder,'app/components.json').is_file()) or inside(folder,'.portable-work/created').is_file()))):
        raise ValueError('空の保存先か既存のAnima Liteを選んでください。')
    return folder


def engine_files(device):
    return {f'engines/{assets.VERSION}/{device}/{n}':v
            for n,v in assets.MANIFEST['engines'][device].items()}


def set_storage(enabled):
    if type(enabled) is not bool:raise ValueError('保存先を確認してください。')
    path=inside(assets.HOME,MARKER)
    data=json.loads(path.read_text('utf8')) if path.exists() else {}
    data.update(version=1,portable=enabled)
    with tempfile.TemporaryDirectory(dir=assets.HOME) as temp:
        stage=Path(temp)/MARKER
        stage.write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
        os.replace(stage,path)
    return dict(portable=enabled)


def system_info():
    gpu=''
    try:
        gpu=subprocess.run(['nvidia-smi.exe','--query-gpu=name,driver_version,memory.free,memory.total',
                            '--format=csv,noheader'],capture_output=True,timeout=4,check=True,
                           creationflags=subprocess.CREATE_NO_WINDOW).stdout.decode('utf8','replace').strip()
    except (OSError,subprocess.SubprocessError):
        pass
    return dict(cpu=os.environ.get('PROCESSOR_IDENTIFIER',platform.machine()),gpu=gpu,
                cuda=assets.has_cuda(),portable=assets.PORTABLE,home=str(assets.HOME),data=str(assets.DATA))


class Export:
    def __init__(self):
        self.lock=threading.RLock()
        self.cancel=threading.Event()
        self.thread=None
        self.target=None
        self.state=dict(phase='idle')

    def running(self):
        return self.thread is not None and self.thread.is_alive()

    def status(self):
        with self.lock:return self.state.copy()

    def update(self,**args):
        with self.lock:self.state.update(args)

    def check(self):
        if self.cancel.is_set():raise assets.Paused

    def pick(self,folder):
        with self.lock:
            if self.running():raise ValueError('処理中です。')
            if folder:
                self.target=installation(folder)
                self.state=dict(phase='idle')
            return dict(folder=str(self.target or ''))

    def start(self,opts,repair=False):
        with self.lock:
            if self.running():raise ValueError('処理中です。')
            mode=opts.get('mode')
            if not isinstance(mode,str) or mode not in DEVICES or (not repair and not self.target):
                raise ValueError('保存先と構成を確認してください。')
            self.root=assets.HOME if repair else self.target
            self.mode=mode
            self.opts=opts
            self.repair=repair
            self.cancel.clear()
            self.state=dict(phase='scan',folder=str(self.root),repair=repair,mode=mode)
            self.launch(self.plan)
            return self.status()

    def begin(self,approved):
        with self.lock:
            if self.running() or self.state.get('phase')!='review' or approved is not True:
                raise ValueError('作成内容を確認してください。')
            if not assets.setup.accepted(assets.terms_version()):
                raise ValueError('先に初回の利用条件を確認してください。')
            self.cancel.clear()
            self.update(phase='copy')
            self.launch(self.execute)
            return self.status()

    def launch(self,fn):
        def work():
            try:fn()
            except assets.Paused:self.update(phase='paused')
            except Exception as e:self.update(phase='error',message=str(e))
        self.thread=threading.Thread(target=work,daemon=False)
        self.thread.start()

    def plan(self):
        root=self.root
        self.work=inside(root,'.portable-work')
        self.rows={}
        self.downloads=[]
        self.packs={}
        self.changed={}
        self.extra=set()
        self.start_time=time.monotonic()
        self.sources={}
        manifest=assets.HOME/MANIFEST
        if not self.repair:
            self.rows=json.loads(manifest.read_text('utf8'))
            self.rows[MANIFEST]=describe(manifest,self.check)
            if self.opts.get('extra') is True:
                for p in (assets.HOME/'loras').glob('*.safetensors'):
                    rel='loras/'+p.name
                    if rel not in self.rows:
                        self.rows[rel]=describe(inside(assets.HOME,rel),self.check)
                        self.extra.add(rel)
            for rel in self.rows:self.sources[rel]=inside(assets.HOME,rel)
        roots=list(dict.fromkeys([assets.HOME,*assets.setup.sources,assets.DATA,*assets.source_roots()]))
        for row in assets.MANIFEST['models']:
            self.rows['models/'+row['file']]=row
        for d in DEVICES[self.mode]:
            self.rows.update(engine_files(d))
            dest=inside(root,'engines/'+assets.VERSION+'/'+d)
            if any(p.name not in assets.MANIFEST['engines'][d] for p in dest.glob('*.dll')):
                raise ValueError('エンジンに未登録のDLLがあります。別の保存先を選んでください。')
        self.fingerprints={}
        self.update(existing=(root/EXE).exists() or (root/'Anima Lite.exe').exists(),count=len(self.rows),size=sum(r['size'] for r in self.rows.values()))
        for index,(rel,row) in enumerate(self.rows.items()):
            self.check()
            self.update(file=rel,index=index)
            dest=inside(root,rel)
            self.fingerprints[rel]=assets.fingerprint(dest) if dest.exists() else None
            if assets.verified(dest,row,self.check):continue
            if rel in self.extra and dest.exists():
                raise ValueError('同名で内容の違うLoRAがあります。 '+dest.name)
            stage=inside(self.work,'new/'+rel)
            self.changed[rel]=row
            if assets.verified(stage,row,self.check):
                self.sources[rel]=stage
            elif rel.startswith('models/'):
                p=next((p for r in roots for p in assets.model_options(r,row)
                        if p!=dest and assets.verified(p,row,self.check)),None)
                if p:self.sources[rel]=p
                else:self.downloads.append((row,stage))
            elif rel.startswith('engines/'):
                d=rel.split('/')[2]
                choices=(directory/dest.name for r in roots for directory in assets.engine_options(r,d))
                p=next((p for p in choices if p!=dest and assets.verified(p,row,self.check)),None)
                if p:self.sources[rel]=p
                else:self.packs[d]=assets.MANIFEST[d]
        for group in self.packs.values():
            for row in group:
                z=inside(self.work,'cache/'+row['file'])
                if not assets.verified(z,row,self.check):self.downloads.append((row,z))
        free=shutil.disk_usage(root if root.exists() else root.parent).free
        n=sum(row['size'] for row,p in self.downloads)
        total=sum(row['size'] for row in self.changed.values())
        required=total+sum(row['size'] for row,p in self.downloads if p.suffix=='.zip')
        for rel,row in self.changed.items():
            staged=inside(self.work,'new/'+rel)
            if self.sources.get(rel)==staged:required-=row['size']
            elif staged.with_suffix(staged.suffix+'.part').exists():
                required-=min(staged.with_suffix(staged.suffix+'.part').stat().st_size,row['size'])
        required+=1024*1024
        self.update(phase='review',download=n,free=free,required=required,total=total,done=0,
                    changed=len(self.changed),extras=len(self.extra),file='',index=len(self.rows))

    def copy(self,src,path,row,done):
        part=inside(self.work,str(path.relative_to(self.work))+'.part')
        path.parent.mkdir(exist_ok=True,parents=True)
        with src.open('rb') as stream,part.open('a+b') as out:
            offset=out.tell()
            if offset:
                out.seek(0)
                while block:=out.read(assets.BLOCK):
                    self.check()
                    if stream.read(len(block))!=block:
                        stream.seek(0)
                        out.seek(0)
                        out.truncate()
                        break
            while block:=stream.read(assets.BLOCK):
                self.check()
                out.write(block)
                self.update(done=done+out.tell(),speed=(done+out.tell())/max(.1,time.monotonic()-self.started))
        if not assets.verified(part,row,self.check):raise ValueError('コピー元の内容が一致しません。 '+path.name)
        os.replace(part,path)

    def execute(self):
        root=self.root
        if not self.repair:
            if root.exists() and (root.resolve()!=root or root==assets.HOME):raise ValueError('保存先を再確認してください。')
        if shutil.disk_usage(root if root.exists() else root.parent).free<self.state['required']:
            raise ValueError('保存先の空き容量が不足しています。')
        root.mkdir(exist_ok=True)
        work=inside(root,'.portable-work')
        work.mkdir(exist_ok=True)
        inside(work,'created').touch()
        for row,path in self.downloads:
            self.update(phase='download',file=row['file'],amount=row['size'])
            inside(work,str(path.relative_to(work))+'.part')
            assets.fetch(row,path,self.check,lambda n:self.update(received=n))
        for d,rows in self.packs.items():
            self.update(phase='extract',file=d)
            with tempfile.TemporaryDirectory(dir=work) as tmp:
                for row in rows:
                    assets.extract(work/'cache'/row['file'],Path(tmp),assets.MANIFEST['engines'][d],self.check)
                for rel,row in engine_files(d).items():
                    if rel not in self.changed or rel in self.sources:continue
                    src=Path(tmp)/Path(rel).name
                    if not assets.verified(src,row,self.check):raise ValueError('エンジンの検証に失敗しました。')
                    p=inside(work,'new/'+rel)
                    p.parent.mkdir(exist_ok=True,parents=True)
                    os.replace(src,p)
        done=0
        self.started=time.monotonic()
        for rel,row in self.changed.items():
            self.check()
            self.update(phase='copy',file=rel,done=done)
            path=inside(work,'new/'+rel)
            src=self.sources.get(rel)
            if src and path!=src:self.copy(src,path,row,done)
            done+=row['size']
        self.update(phase='verify',done=done)
        for i,(rel,row) in enumerate(self.changed.items()):
            self.update(file=rel,index=i)
            if not assets.verified(inside(work,'new/'+rel),row,self.check):
                raise ValueError('ファイルの検証に失敗しました。 '+rel)
        pending=list(self.changed)
        if not self.repair:
            old=inside(root,MARKER)
            previous=json.loads(old.read_text('utf8')) if old.is_file() else {}
            modes=set(DEVICES[self.mode])
            if previous.get('mode') in DEVICES:modes.update(DEVICES[previous['mode']])
            for d in ('gpu','cpu'):
                if (root/'engines'/assets.VERSION/d/'sd-cli.exe').is_file():modes.add(d)
            marker=dict(version=1,portable=self.opts.get('portable') is True,
                        mode='both' if len(modes)>1 else self.mode)
            if self.opts.get('draft'):marker['draft']=self.opts['draft']
            if marker!=previous:
                p=inside(work,'new/'+MARKER)
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_text(json.dumps(marker,ensure_ascii=False),encoding='utf8')
                pending.append(MARKER)
        self.check()
        for rel,stamp in self.fingerprints.items():
            p=inside(root,rel)
            if (assets.fingerprint(p) if p.exists() else None)!=stamp:
                raise ValueError('パッケージの内容が変わりました。再確認してください。')
        if not self.repair:
            lock=inside(root,'Data/application.lock')
            if lock.exists():
                import msvcrt
                try:
                    with lock.open('r+b') as f:msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
                except OSError:raise ValueError('移動先のアプリを閉じてからやり直してください。') from None
        self.update(phase='commit',file='')
        # Only replace files whose staged contents passed verification. Keep
        # originals on the same volume until all replacements have succeeded.
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            moved=[]
            try:
                for rel in pending:
                    dest=inside(root,rel)
                    dest.parent.mkdir(exist_ok=True,parents=True)
                    backup=None
                    if dest.exists():
                        if not dest.is_file():raise ValueError('保存先を確認してください。')
                        backup=Path(tmp)/str(len(moved))
                        os.replace(dest,backup)
                    moved.append((dest,backup))
                    os.replace(inside(work,'new/'+rel),dest)
                # Retire only the known v0.1.1 launcher. Leave unknown user files untouched.
                legacy=inside(root,'Anima Lite.exe')
                if not self.repair and legacy.is_file() and describe(legacy,lambda:None)['sha']=='e06ad6c97584f79c16d3263204559d80eb4ee015ea8514c38af9f1db631d9169':
                    os.replace(legacy,Path(tmp)/'old-launcher')
            except Exception:
                for dest,backup in reversed(moved):
                    if backup:os.replace(backup,dest)
                    elif dest.exists():dest.unlink()
                raise
        for rows in self.packs.values():
            for row in rows:inside(work,'cache/'+row['file']).unlink(missing_ok=True)
        (work/'created').unlink(missing_ok=True)
        for p in sorted({p for f in pending for p in (work/'new'/f).parents if work in p.parents}
                        |{work/'cache',work/'new',work},key=lambda p:-len(p.parts)):
            try:p.rmdir()
            except OSError:pass
        self.update(phase='complete',file='',done=done)
