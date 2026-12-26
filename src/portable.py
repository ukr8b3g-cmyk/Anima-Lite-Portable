"""Verify and prepare one self-contained installation in the running folder."""
from pathlib import Path
import os
import shutil
import stat
import tempfile
import time
import assets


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


def engine_files(device):
    return {f'engines/{assets.VERSION}/{device}/{n}':v
            for n,v in assets.MANIFEST['engines'][device].items()}


class Installation:
    def __init__(self, setup):
        self.root=assets.HOME
        self.setup=setup
        self.check=setup.check
        self.state={}

    def update(self,**values):
        self.state.update(values)
        stage=self.state.get('phase')
        if stage=='download':
            self.setup.update(phase='download',message='取得中　'+self.state['file'],
                              done=self.state.get('received',0),total=self.state['amount'])
        elif stage in ('extract','copy','verify','commit'):
            self.setup.update(phase='install',message='エンジンを展開・検証中',done=0,total=0)

    def plan(self):
        root=self.root
        self.work=inside(root,'.portable-work')
        self.rows={}
        self.downloads=[]
        self.packs={}
        self.changed={}
        self.sources={}
        roots=None
        for row in assets.MANIFEST['models']:
            self.rows['models/'+row['file']]=row
        for d in ('cpu','gpu'):
            self.rows.update(engine_files(d))
            dest=inside(root,'engines/'+assets.VERSION+'/'+d)
            if any(p.name not in assets.MANIFEST['engines'][d] for p in dest.glob('*.dll')):
                raise ValueError('エンジンに未登録のDLLがあります。空のフォルダーにZIPを展開し直してください。')
        self.fingerprints={}
        self.update(count=len(self.rows),size=sum(r['size'] for r in self.rows.values()))
        for index,(rel,row) in enumerate(self.rows.items()):
            self.check()
            self.update(file=rel,index=index)
            dest=inside(root,rel)
            self.fingerprints[rel]=assets.fingerprint(dest) if dest.exists() else None
            if assets.verified(dest,row,self.check):continue
            stage=inside(self.work,'new/'+rel)
            self.changed[rel]=row
            if assets.verified(stage,row,self.check):
                self.sources[rel]=stage
                continue
            if roots is None:
                choices=assets.source_roots() if self.setup.roots is None else self.setup.roots
                roots=list(dict.fromkeys([self.setup.data,*choices]))
            if rel.startswith('models/'):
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
                    changed=len(self.changed),file='',index=len(self.rows))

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
        if shutil.disk_usage(root if root.exists() else root.parent).free<self.state['required']:
            raise ValueError('保存先の空き容量が不足しています。')
        root.mkdir(exist_ok=True)
        work=inside(root,'.portable-work')
        work.mkdir(exist_ok=True)
        inside(work,'created').touch()
        for row,path in self.downloads:
            self.update(phase='download',file=row['file'],amount=row['size'],received=0)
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
        self.check()
        for rel,stamp in self.fingerprints.items():
            p=inside(root,rel)
            if (assets.fingerprint(p) if p.exists() else None)!=stamp:
                raise ValueError('パッケージの内容が変わりました。再確認してください。')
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
