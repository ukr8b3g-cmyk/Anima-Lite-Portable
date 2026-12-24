"""Local Anima rendering, including the short-lived CUDA worker."""
import http.client
from contextlib import nullcontext
import io
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import time

import assets
import anima_worker

release = anima_worker.worker.release

MODEL = 'Anima Turbo v1.2b Q4_K_M'
LORA_DIR = assets.HOME / 'loras'


def lora_list(open_folder=False):
    try:
        LORA_DIR.mkdir(exist_ok=True)
        if getattr(LORA_DIR.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT or LORA_DIR.is_symlink():
            raise ValueError('LoRAの専用フォルダーを確認してください。')
        names = []
        for path in LORA_DIR.iterdir():
            if path.suffix.lower() != '.safetensors':
                continue
            try:
                info = path.lstat()
            except FileNotFoundError:
                continue
            if stat.S_ISREG(info.st_mode) and not getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                names.append(path.name)
        if open_folder:
            os.startfile(LORA_DIR)
        return {'names': sorted(names, key=str.casefold)}
    except OSError as exc:
        raise ValueError('LoRAフォルダーを開けません。場所とアクセス権を確認してください。') from exc


def lora_settings(args):
    name = args.get('lora', '')
    if name == '':
        return {}
    if not isinstance(name, str) or name not in lora_list()['names']:
        raise ValueError('選んだLoRAが見つかりません。画像生成設定で一覧を更新し、選び直してください。')
    strength = args.get('loraStrength', 0.6)
    if type(strength) not in (int, float) or not 0.1 <= strength <= 2:
        raise ValueError('LoRAの強さは0.1〜2.0で指定してください。')
    return dict(lora=name, loraStrength=strength)


def lora_result(log, alias=None):
    log.seek(0)
    data = log.read()
    if alias:
        # Multiple LoRAs can have overlapping tensor names. Check each file separately.
        pattern = rb'[/\\]' + re.escape(alias.encode()) + rb'\.safetensors(?:\s|$)'
        data = b'\n'.join(line for line in data.splitlines() if re.search(pattern, line))
    counts = [tuple(map(int, m)) for m in re.findall(
        rb'\(\s*(\d+)\s*/\s*(\d+)\s*\) LoRA tensors have been applied', data)]
    if not counts or not any(n for n, _ in counts):
        raise ValueError('LoRAを適用できませんでした。Anima対応のファイルを選び直してください。')
    applied = sum(n for n, _ in counts)
    return dict(loraApplied=applied, loraTotal=max(applied, max(total for _, total in counts)))


def decode(data, fmt, expected=None):
    from PIL import Image
    with Image.open(io.BytesIO(data), formats=[fmt]) as im:
        if (expected and im.size != expected) or getattr(im, 'is_animated', False):
            raise ValueError('生成画像のサイズが正しくありません。')
        return im.convert('RGB')


def gpu_limits(width, height):
    # The TAEHV decoder cannot use the engine's tiled fallback. Give the
    # full decode graph headroom while leaving small jobs at their old budget.
    pixels = width * height
    if pixels > 1024 * 768:
        return '3.0', 5
    if pixels > 768 * 768:
        return '2.375', 4
    return '1.75', 4


def make_room(loading=False):
    if anima_worker.worker.held() and (loading or gpu_warning(retries=0,minimum=4)):
        release()


def gpu_warning(retries=3, minimum=4):
    try:
        info = subprocess.run(['nvidia-smi.exe', '-i', '0', '--query-gpu=memory.free,utilization.gpu',
                               '--format=csv,noheader,nounits'], capture_output=True, timeout=4,
                              creationflags=subprocess.CREATE_NO_WINDOW, check=True)
        free, load = map(int, info.stdout.split(b','))
    except (OSError, ValueError, subprocess.SubprocessError):
        return 'GPUの空き容量が確認できません。'
    if free < minimum * 1024:
        return f'空きVRAMは{free} MiBです。{minimum} GiB以上が必要です。'
    if load >= 80:
        # A single sample often still covers the just-finished LLM decode.
        if retries:
            time.sleep(.35)
            return gpu_warning(retries-1, minimum)
        return f'GPUが高負荷です（使用率{load}%）。'
    return ''


def render_image(prompt, seed, device, control, width, height, *, adapter=None, steps=8, cfg=1, reuse=False):
    if re.search(r'<\s*lora\s*:', prompt, re.I):
        raise ValueError('プロンプト内のLoRA指定を外し、LoRAの一覧から選んでください。')
    gpu = device == 'gpu'
    exe,weights,encoder,decoder = assets.paths(device)
    threads = min(12 if gpu else 24, os.cpu_count() or 1)
    server = exe.with_name('sd-server.exe')
    batch = getattr(control,'lite_batch',False)
    loras=getattr(control,'lite_loras',None) if gpu and adapter and reuse else None
    if reuse and (not adapter or loras) and (batch or (gpu and steps==8 and cfg==1)) and server.is_file():
        command = [server,'--diffusion-model',weights,'--llm',encoder,'--taesd',decoder,
                   '-t',str(threads),'--steps',str(steps),'--sampling-method','euler','--cfg-scale',f'{cfg:g}']
        try:
            if loras:
                return anima_worker.worker.render(command,prompt,seed,width,height,control,decode,loras=loras)
            return anima_worker.worker.render(command,prompt,seed,width,height,control,decode)
        except (OSError,http.client.HTTPException,ValueError,KeyError,IndexError,TypeError,subprocess.SubprocessError):
            control.check()
            warning = gpu_warning(minimum=gpu_limits(width,height)[1]) if gpu else ''
            if warning:
                raise ValueError(warning)
            control.art_execution = '単発（高速起動に失敗）'
    if gpu:
        release()
    with tempfile.TemporaryDirectory(prefix='anima-draw-') as work:
        path = Path(work) / 'image.png'
        # Only the fixed alias reaches sd.cpp. Keep paths, punctuation and LoRA
        # syntax out of the scene sent to the text model and the stored prompt.
        adapters = adapter if isinstance(adapter, list) else ([adapter] if adapter else [])
        aliases = ['selected' if not i else f'selected{i+1}' for i in range(len(adapters))]
        for item, alias in zip(adapters, aliases):
            control.check()
            try:
                shutil.copyfile(LORA_DIR / item['lora'], Path(work) / (alias+'.safetensors'))
            except OSError as exc:
                raise ValueError('LoRAを読み込めません。ファイルと空き容量を確認してください。') from exc
            prompt += f" <lora:{alias}:{item['loraStrength']:g}>"
        command = [exe, '--diffusion-model', weights, '--llm', encoder, '--steps', str(steps),
                   '--taesd', decoder, '-W', str(width), '-H', str(height), '--cfg-scale', str(cfg),
                   '--sampling-method', 'euler', '-t', str(threads), '-s', str(seed),
                   '-p', prompt, '-o', path]
        if gpu:
            command.extend(['--rng', 'cuda', '--max-vram', gpu_limits(width, height)[0]])
        if adapter:
            command.extend(['--lora-model-dir', work, '--lora-apply-mode', 'forward'])
        control.check()
        log_path=Path(work)/'engine.log'
        capture = log_path.open('w+b') if adapter or hasattr(control,'observe') else nullcontext(subprocess.DEVNULL)
        if hasattr(control,'observe'):
            control.observe(log_path)
        with capture as log, subprocess.Popen(command, cwd=work, env=assets.child_env(gpu),
                              creationflags=subprocess.CREATE_NO_WINDOW,
                              stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT) as proc:
            try:
                while proc.poll() is None:
                    if control.wait(.075):
                        control.check()
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
            control.check()
            for item, alias in zip(adapters, aliases):
                try:
                    item.update(lora_result(log, alias if len(adapters)>1 else None))
                except ValueError as exc:
                    if len(adapters) == 1:
                        raise
                    raise ValueError(f"「{item['lora']}」を適用できませんでした。Anima用のLoRAを選んでください。") from exc
        control.check()
        if proc.returncode or not path.is_file():
            raise ValueError('画像生成に失敗しました。空きメモリや実行方式を確認してください。')
        return decode(path.read_bytes(), 'PNG', (width, height))
