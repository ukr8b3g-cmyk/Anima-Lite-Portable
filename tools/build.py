"""Build the independent x64 Windows ZIP using pinned dependencies and project resources."""
import argparse
import urllib.request
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import zipfile

BASE = Path(__file__).resolve().parents[1]
RES = BASE/'resources'
PACKS = Path(os.environ.get('ANIMA_BUILD_CACHE',BASE/'.build-cache'))
OUT = BASE/'dist'/'Anima Lite Portable'
ZIP = OUT.parent/'Anima-Lite-Portable-Windows-x64.zip'
DEPS = {'embed':'4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3',
        'pillow':'ff3fe9eb621fbb9db4c4be33ab946f6bac5f98ab50ca8d3260503653656c961b'}
DOWNLOAD = {
    'embed':'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip',
    'pillow':'https://files.pythonhosted.org/packages/ff/cd/73a79ecdc822076002eb24b5e1e4a530b0bb5310fcb6d239abbec877110b/pillow-13.0.0-cp312-cp312-win_amd64.whl'}
PINNED = {
    'loras/lora_luc_anima.safetensors':'571c4344bc310ea5d43046acafda50bafdc391de8c420851cdfec4bf3dec5307',
    'tags/tag_files/danbooru_20260731_lite.csv':'896d47ce56d0b81278bb0d96933d8fe27785636f51b8d84a7610eb3ec91b7ab9',
    'tags/translation_files/danbooru_translations_jp_lite_anima29.csv':'a02286460f2aa259e90dd30aa27c8b44b33507398265a21f53a4de5c4ccc3ff5'}
FILES = ('anima_lite.py anima_worker.py art_engine.py assets.py components.json job_control.py lite_jobs.py '
         'portable.py anima/portable.js lite_store.py lite_tags.py renderer.py anima/index.html anima/lite.css anima/lite.js anima/mark.svg '
         'anima/language.js anima/prompt.js anima/tools.js').split()
LICENSES = ('Apache-2.0.txt CircleStone.md dictionary-readme.txt Luc-LoRA.md NVIDIA-Open-Model.txt '
            'stable-diffusion.cpp.txt Strata-Chat-Remote.txt TAEHV.txt').split()
DOCS = 'README.md README.ja.md LICENSE NOTICE.txt THIRD_PARTY_NOTICES.md'.split()
files = set()


def redist():
    roots=[Path(os.environ[k]) for k in ('ANIMA_REDIST','VCToolsRedistDir') if os.environ.get(k)]
    for k in ('ProgramFiles','ProgramFiles(x86)'):
        if k in os.environ:
            vs=Path(os.environ[k])/'Microsoft Visual Studio/2022'
            roots.extend(sorted(vs.glob('*/VC/Redist/MSVC/14.*/x64'),reverse=True))
    for root in roots:
        for p in (root,root/'x64'):
            if all((p/('Microsoft.VC143.'+group)).is_dir() for group in ('CRT','OpenMP')):
                return p
    raise FileNotFoundError('Set ANIMA_REDIST to a licensed Visual C++ 2022 x64 redistributable folder.')


def dependency(name,expected):
    archive=PACKS/(name+'.zip')
    if not archive.exists():
        if 'ANIMA_BUILD_CACHE' in os.environ:
            raise FileNotFoundError(archive)
        PACKS.mkdir(exist_ok=True)
        with urllib.request.urlopen(DOWNLOAD[name],timeout=90) as r:
            if not r.geturl().startswith('https://'):
                raise ValueError('Expected HTTPS')
            data=r.read()
        if hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError('Bad download: '+name)
        archive.write_bytes(data)
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=expected:
        raise ValueError('Dependency mismatch: '+name)
    return archive


def path(rel):
    p = OUT/rel
    if not p.resolve().is_relative_to(OUT.resolve()):
        raise ValueError(rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    files.add(p)
    return p


def copy(source, rel):
    dest=path(rel)
    if dest.exists() and dest.read_bytes()==source.read_bytes():
        return
    if dest.exists() and rel.startswith('loras/'):
        raise ValueError('Existing LoRA was modified')
    shutil.copyfile(source,dest)


def build(stage=False):
    files.clear()
    msvc=redist()
    for rel,sha in PINNED.items():
        if hashlib.sha256((RES/rel).read_bytes()).hexdigest()!=sha:
            raise ValueError('Resource mismatch: '+rel)
    for name, expected in DEPS.items():
        archive=dependency(name,expected)
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                if not info.is_dir():
                    path('runtime/'+info.filename).write_bytes(z.read(info))
    path('runtime/python312._pth').write_text("python312.zip\n.\n../app\n",encoding='ascii')
    for group in ('CRT','OpenMP'):
        names=('vcomp140',) if group=='OpenMP' else (
            'concrt140','msvcp140','msvcp140_1','msvcp140_2','msvcp140_atomic_wait','msvcp140_codecvt_ids',
            'vccorlib140','vcruntime140','vcruntime140_1','vcruntime140_threads')
        for dll in names:
            f=msvc/('Microsoft.VC143.'+group)/(dll+'.dll')
            copy(f,'runtime/'+f.name)
    for name in FILES:
        copy(BASE/'src'/name,'app/'+name)
    for rel in [*PINNED,'tags/tag_files/common_main.csv','tags/translation_files/common_ja.csv','samples.json']:
        copy(RES/rel,rel if rel.startswith('loras/') else 'app/'+rel)
    for i in range(1,11):
        name=f'samples/{i:02}.webp'
        copy(RES/name,'app/'+name)
    for name in DOCS:
        copy(BASE/name,name)
    for name in LICENSES:
        copy(BASE/'licenses'/name,'licenses/'+name)
    for name in ('magic-library.webp','flowers.webp','snow.webp','balloons.webp','anima-lite.png',
                 'tag-completion.png','setup.png','anima-lite-en.png','setup-en.png',
                 'tag-completion-en.png','magic-library-cpu.webp','cpu-release.webp',
                 'offline.png','offline-en.png','examples.png','examples-en.png'):
        if not stage or (BASE/'readme'/name).is_file():
            copy(BASE/'readme'/name,'readme/'+name)
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    subprocess.run([compiler,'/nologo','/optimize+','/target:winexe','/platform:x64',
                    '/reference:System.Windows.Forms.dll','/codepage:65001',
                    '/win32icon:'+str(RES/'AnimaLite.ico'),'/out:'+str(path('Anima Lite Portable.exe')),
                    BASE/'tools/Launcher.cs'],check=True)
    manifest={p.relative_to(OUT).as_posix():dict(size=p.stat().st_size,sha=hashlib.sha256(p.read_bytes()).hexdigest())
              for p in sorted(files)}
    path('portable-files.json').write_text(json.dumps(manifest,sort_keys=True),encoding='utf8')
    if stage:
        return
    with zipfile.ZipFile(ZIP.with_suffix('.tmp'),'w',compression=zipfile.ZIP_DEFLATED) as z:
        for p in sorted(files):
            z.write(p,p.relative_to(OUT.parent).as_posix())
    with zipfile.ZipFile(ZIP.with_suffix('.tmp')) as z:
        if z.testzip() is not None:raise ValueError('Bad ZIP CRC')
    os.replace(ZIP.with_suffix('.tmp'),ZIP)
    digest=hashlib.sha256(ZIP.read_bytes()).hexdigest()
    ZIP.with_suffix('.zip.sha256').write_text(digest+'  '+ZIP.name+'\n',encoding='ascii')
    print(json.dumps(dict(files=len(files),bytes=sum(p.stat().st_size for p in files),
                          zip=ZIP.stat().st_size,sha256=digest)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',action='store_true',help='Prepare executable tree for screenshots only')
    build(parser.parse_args().stage)
