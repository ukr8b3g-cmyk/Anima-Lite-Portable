"""Check the final local package against its extracted tree and original sources."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
from PIL import Image

root=Path(__file__).resolve().parents[1]
dist=root/'dist'
folder=dist/'Anima Lite Portable'
archive=dist/'Anima-Lite-Portable-Windows-x64.zip'
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

with zipfile.ZipFile(archive) as z:
    entries=z.infolist()
    assert z.testzip() is None
    assert len(entries)==len({f.filename.casefold() for f in entries})
    on_disk={p.relative_to(dist).as_posix() for p in folder.rglob('*') if p.is_file()}
    assert on_disk==set(z.namelist())
    for item in entries:
        p=PurePosixPath(item.filename)
        assert p.parts[0]=='Anima Lite Portable' and '..' not in p.parts
        assert p.suffix.lower() not in {'.part','.gguf','.sqlite3','.log','.pyc','.lnk','.ps1'}
        assert p.name not in ('sd-server.exe','sd-cli.exe','ggml-cuda.dll','stable-diffusion.dll')
        assert not set(p.parts) & {'tests','checks','__pycache__','.git','.build-cache','downloads'}
        assert p.name not in {'tags_merged_dedup.csv','merged_translations_dedup.csv','anima_artists.csv','anima_characters.csv','accepted-terms.txt','sources.json','preferences.json'}
        data=z.read(item)
        assert (dist/p).read_bytes()==data
        if p.parts[1]!='runtime':
            assert not re.search(rb'(?i)[A-Z]:[/\\](?:Users|Projects|Documents|AppData|Program Files)[/\\]|hf_[a-zA-Z0-9]{25,}|gh[pousr]_[a-zA-Z0-9]{30,}|github_pat_[a-zA-Z0-9_]{20,}',data),p
    assert len([x for x in entries if x.filename.endswith('.safetensors')])==1
    uncompressed=sum(i.file_size for i in entries)

assert archive.with_suffix('.zip.sha256').read_text('ascii').split()==[digest(archive),archive.name]
assert digest(folder/'loras/lora_luc_anima.safetensors')=='571c4344bc310ea5d43046acafda50bafdc391de8c420851cdfec4bf3dec5307'
assert len(list((folder/'app/tags').rglob('*.csv')))==4
for p in [*list((root/'licenses').glob('*')),root/'LICENSE',root/'NOTICE.txt',root/'README.ja.md',root/'README.md',root/'THIRD_PARTY_NOTICES.md']:
    assert digest(p)==digest(folder/p.relative_to(root)),p
notice=(folder/'NOTICE.txt').read_text('utf8')
assert 'The CircleStone Model is licensed'+(folder/'licenses/CircleStone.md').read_text('utf8').split('“The CircleStone Model is licensed')[1].split('”')[0] in notice
assert all(x in notice for x in ['Modified by ukr8b3g-cmyk','Built on NVIDIA Cosmos','Licensed by NVIDIA Corporation under the NVIDIA Open Model License'])
assert (folder/'runtime/LICENSE.txt').is_file() and (folder/'runtime/pillow-13.0.0.dist-info/licenses/LICENSE').is_file()
for p in (root/'src').rglob('*'):
    if p.is_file() and p.suffix in {'.py','.html','.js','.css','.svg','.json'}:
        assert digest(p)==digest(folder/'app'/p.relative_to(root/'src'))
for base in (root,folder):
    for rel in ('README.md','README.ja.md','THIRD_PARTY_NOTICES.md','licenses/Luc-LoRA.md'):
        doc=base/rel
        content=doc.read_text('utf8')
        links=re.findall(r'\]\(([^)]+)\)',content)
        anchors={re.sub(r'[^\w -]','',heading.lower()).replace(' ','-')
                 for heading in re.findall(r'^#{1,6} (.+)$',content,re.M)}
        for link in links:
            if link.startswith('https://'):continue
            if link.startswith('#'):
                assert link[1:] in anchors,(doc,link)
                continue
            target=(doc.parent/link).resolve()
            assert target.is_relative_to(base) and target.is_file(),(doc,link)
            if target.suffix.lower() in {'.webp','.png'}:
                with Image.open(target) as im:im.verify()
    for lang in ('README.md','README.ja.md'):
        guide=(base/lang).read_text('utf8')
        assert 'TagComplete-Neo-Multi-CSV' in guide
        for row in json.loads((folder/'app/components.json').read_text('utf8'))['models']:
            assert row['file'] in guide
            if row['url'].startswith('https://huggingface.co/'):
                assert row['url'].replace('/resolve/','/blob/') in guide
        links=re.findall(r'!\[[^]]*\]\(([^)]+)\)',(base/lang).read_text('utf8'))
        screens = ('anima-lite', 'setup', 'tag-completion', 'offline', 'examples')
        for suffix in (('', '-en') if lang == 'README.md' else ('',)):
            for screen in screens:
                expected = f'readme/{screen}{suffix}.png'
                assert expected in links, expected
        assert 'Anima-Lite-Portable/releases/latest/download/Anima-Lite-Portable-Windows-x64.zip' in guide
        assert 'Anima-Lite/releases' not in guide
        for link in links:
            assert digest(base/link) == digest(folder/link), link
            with Image.open(base/link) as im:im.verify()
all_samples=json.loads((folder/'app/samples.json').read_text('utf8'))
assert len(all_samples)==10
for item in all_samples:
    with Image.open(folder/'app/samples'/item['file']) as im:
        im.load()
        assert im.size==(512,512) and im.format=='WEBP'
        assert not re.search(rb'(?:[a-zA-Z]:[/\\]|https?://)',im.info.get('exif',b''))
manifest=json.loads((folder/'app/components.json').read_text('utf8'))
output=dict(files=len(entries),installed_bytes=uncompressed,zip_bytes=archive.stat().st_size,
            sha256=digest(archive),readme_images=len(list((folder/'readme').iterdir())),samples=len(all_samples))
downloads=manifest['models']+manifest['cpu']+manifest['gpu']
assert all(row['url'].startswith('https://') and re.fullmatch('[a-f0-9]{64}',row['sha']) for row in downloads)
output['download']=sum(row['size'] for row in downloads)
output['prepared']=uncompressed+sum(row['size'] for row in manifest['models'])+sum(
    row['size'] for kind in ('cpu','gpu') for row in manifest['engines'][kind].values())
print(json.dumps(output,indent=2))
(root/'checks').mkdir(exist_ok=True)
(root/'checks/package.json').write_text(json.dumps(output,indent=2),encoding='utf8')
