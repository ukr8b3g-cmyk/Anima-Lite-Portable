"""File output and LoRA slot handling for Anima Lite."""
from datetime import datetime
from pathlib import Path
from PIL import features
import art_engine as engine

import assets
PICTURES = Path.home() / 'Pictures' / 'Anima Lite'
OUTPUT = assets.HOME/'Images' if assets.PORTABLE else PICTURES
SEED, STRENGTH, QUALITY = 4631, 0.6, 70
FORMATS = {'webp':'WEBP', 'png':'PNG', 'jpg':'JPEG', 'avif':'AVIF'}
EXAMPLE = ('1woman, solo, adult, short dark hair, amber eyes, blue jacket, cowboy shot, sunflower field, '
           'blue sky, clouds. A smiling adult woman in a blue jacket holds a bright sunflower in front of her. '
           'Warm sunlight falls from the right.')


class GPUUnavailable(ValueError):
    pass


def dimensions(w, h):
    try:
        width, height = int(w), int(h)
    except ValueError:
        raise ValueError('WとHには整数を入力してください。') from None
    if min(width, height) <= 0 or width % 16 or height % 16:
        raise ValueError('WとHは16以上の16の倍数で入力してください。')
    return width, height


def has_avif():
    return features.check('avif')


def save_options(fmt, quality):
    if not isinstance(fmt,str) or fmt not in FORMATS or type(quality) is not int or not (0 if fmt=='png' else 1) <= quality <= 100:
        raise ValueError('画像の形式と品質を確認してください。')
    if fmt == 'png':
        return dict(compress_level=round(quality * 9 / 100))
    if fmt == 'webp':
        return dict(quality=quality,lossless=False)
    if fmt == 'avif':
        if not has_avif():
            raise ValueError('この環境ではAVIFを保存できません。別の形式を選んでください。')
        return dict(quality=quality,max_threads=4)
    return dict(quality=quality)


def generate(prompt, width, height, name, control, strength=STRENGTH, seed=SEED, steps=8, cfg=1,
             *, device='gpu', quality=QUALITY, hold=False, format='webp', name2='', strength2=STRENGTH):
    encoding = save_options(format, quality)
    first = engine.lora_settings(dict(lora=name if strength else '', loraStrength=strength))
    second = engine.lora_settings(dict(lora=name2 if strength2 else '', loraStrength=strength2))
    if first and second and name == name2:
        raise ValueError('2つ目には別のLoRAを選んでください。')
    adapter = [first, second] if first and second else first or second
    lite = getattr(control,'lite_job',False) is True
    reuse = (not adapter or (lite and device=='gpu')) and (
        (lite and control.lite_batch) or (device=='gpu' and hold and steps==8 and cfg==1))
    if lite and adapter and reuse:
        from lite_jobs import LoRASet
        control.lite_loras=LoRASet(adapter)
    if not reuse:
        engine.release()
    if device == 'gpu':
        minimum = engine.gpu_limits(width, height)[1]
        warning = engine.gpu_warning(minimum=minimum)
        if warning and engine.anima_worker.worker.held():
            engine.release()
            control.check()
            warning = engine.gpu_warning(minimum=minimum)
        if warning:
            raise GPUUnavailable(warning)
    control.check()
    options = {'reuse': True} if reuse else {}
    image = engine.render_image(prompt, seed, device, control, width, height, adapter=adapter,
                                steps=steps, cfg=cfg, **options)
    control.check()
    folder=control.lite_output if lite else OUTPUT
    folder.mkdir(exist_ok=True,parents=True)
    if lite:
        control.saving()
        encoding.update(control.lite_metadata)
    label = 'off'
    if first and second:
        label = f'dual-{strength:g}-{strength2:g}'
    elif adapter:
        label = f"{Path(adapter['lora']).stem[:48]}_{adapter['loraStrength']:g}"
    path = folder / f'{datetime.now():%Y%m%d-%H%M%S-%f}_{label}_{width}x{height}_s{seed}_steps{steps}_cfg{cfg:g}.{format}'
    with path.open('xb') as f:
        try:
            image.save(f, format=FORMATS[format], **encoding)
            f.flush()
            control.check()
        except Exception:
            f.close()
            path.unlink(missing_ok=True)
            raise
    return path, {**first, **{key+'2':value for key,value in second.items()}}
