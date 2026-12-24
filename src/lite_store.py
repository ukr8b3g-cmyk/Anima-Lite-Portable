"""Anima Lite file metadata. Import data only, never paths or executable settings."""
import io
import json
import re
import struct
from PIL import Image, PngImagePlugin

PREFIX='AnimaLite/1\n'
FORMATS=('webp','png','jpg','avif')
FIELDS=('prompt','seed','width','height','steps','cfg','name','name2','strength','strength2','format','quality')


def portable(data):
    return {k:data[k] for k in FIELDS if k in data}


def embedded(data):
    raw=json.dumps(portable(data),ensure_ascii=True,separators=(',',':'))
    if data['format']=='png':
        meta=PngImagePlugin.PngInfo()
        meta.add_itxt('AnimaLite',raw)
        meta.add_itxt('parameters',data['prompt']+f"\nSteps: {data['steps']}, Sampler: Euler, CFG scale: {data['cfg']}, Seed: {data['seed']}, Size: {data['width']}x{data['height']}")
        return {'pnginfo':meta}
    payload=b'ASCII\0\0\0'+(PREFIX+raw).encode('ascii')
    if data['format']=='jpg' and len(payload)>65000:
        raise ValueError('JPEGの生成情報が長すぎます。情報の埋め込みをオフにするか、PNGを選んでください。')
    exif=Image.Exif()
    exif[37510]=payload
    return {'exif':exif.tobytes()}


def validate(d):
    if not isinstance(d,dict) or not isinstance(d.get('prompt'),str) or not d['prompt'].strip() or '\0' in d['prompt'] or len(d['prompt'])>60000:
        raise ValueError('読み込めるプロンプトがありません。')
    result={'prompt':d['prompt']}
    for field,low,high in [('width',16,2**31-1),('height',16,2**31-1),('steps',1,100),
                           ('seed',0,2**31-1),('quality',0 if d.get('format')=='png' else 1,100),
                           ('strength',0,2),('strength2',0,2),('cfg',.1,30)]:
        val=d.get(field)
        if type(val) not in (int,float) or not low<=val<=high: continue
        if field in ('strength','strength2','cfg'):
            result[field]=round(val,1)
        elif int(val)==val and (field not in ('width','height') or val%16==0):
            result[field]=int(val)
    for name in ('name','name2'):
        val=d.get(name)
        if isinstance(val,str) and re.fullmatch(r'[^:/\\\0]{1,240}\.safetensors',val,re.I):
            result[name]=val
    if d.get('format') in FORMATS: result['format']=d['format']
    if result.get('name')==result.get('name2'): result.pop('name2',None)
    return result


def parse_parameters(text):
    if not isinstance(text,str) or len(text)>128000: return {}
    parts=re.split(r'\r?\n(?=Steps:\s*\d+)',text,maxsplit=1,flags=re.I)
    if len(parts)!=2: return {}
    prompt=re.split(r'\r?\nNegative prompt:',parts[0],maxsplit=1,flags=re.I)[0]
    raw={'prompt':prompt.strip()}
    refs=re.findall(r'<lora:([^<>:]+):([0-9.]+)>',prompt,re.I)
    for tail,(name,strength) in zip(('','2'),refs):
        if re.fullmatch(r'\d+(?:\.\d+)?',strength):
            raw['name'+tail]=name+'.safetensors'
            raw['strength'+tail]=float(strength)
    raw['prompt']=re.sub(r'<lora:[^<>]+>','',prompt,flags=re.I).strip(' ,')
    for field,label in [('seed','Seed'),('cfg','CFG scale'),('steps','Steps')]:
        match=re.search(r'(?:^|,)\s*'+label+r':\s*(\d{1,20}(?:\.\d+)?)\s*(?:,|$)',parts[1],re.I)
        if match:raw[field]=float(match[1])
    size=re.search(r'Size:\s*(\d{1,8})[x×](\d{1,8})',parts[1],re.I)
    if size: raw.update(width=int(size[1]),height=int(size[2]))
    return raw


def import_image(blob):
    try:
        with Image.open(io.BytesIO(blob),formats=['PNG','JPEG','WEBP','AVIF']) as im:
            raw=im.info.get('AnimaLite')
            text=im.info.get('parameters')
            if not raw and not text:
                exif=im.getexif()
                comment=exif.get(37510) or exif.get_ifd(34665).get(37510) or exif.get(270)
                if isinstance(comment,bytes):
                    if comment.startswith(b'UNICODE\0'):
                        comment=comment[8:].decode('utf-16-be','replace')
                    else:
                        comment=comment.removeprefix(b'ASCII\0\0\0').decode('utf8','replace')
                if isinstance(comment,str):
                    if comment.startswith(PREFIX): raw=comment[len(PREFIX):]
                    else: text=comment
            if raw and len(raw)<=256000:
                return validate(json.loads(raw))
            if text: return validate(parse_parameters(text))
    except (Image.DecompressionBombError, OSError, ValueError, TypeError, KeyError, IndexError, struct.error, RecursionError, SyntaxError) as exc:
        raise ValueError('画像の生成情報を読み取れませんでした。') from exc
    return None


def trigger_words(path):
    # Only read the bounded safetensors header, never the tensor payload.
    try:
        with path.open('rb') as f:
            n=int.from_bytes(f.read(8),'little')
            if not 2<=n<=8*1024*1024:return ''
            meta=json.loads(f.read(n)).get('__metadata__',{})
        for k in ('modelspec.trigger_phrase','modelspec.trigger_words','ss_trigger_words','trigger_words',
                  'trainedWords','activation text','activation_text','trigger','trigger_word'):
            val=meta.get(k)
            if isinstance(val,str) and val.startswith('['):
                try:val=json.loads(val)
                except ValueError:pass
            if isinstance(val,list):val=', '.join(x for x in val if isinstance(x,str))
            if isinstance(val,str) and val.strip():return val.strip()[:2000]
    except (ValueError,OSError,AttributeError,RecursionError):
        pass
    return ''

