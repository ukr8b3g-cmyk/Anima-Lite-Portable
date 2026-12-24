"""Private, short-lived sd.cpp server for a sequence of CUDA drawings."""
import assets
import atexit
import base64
import http.client
import json
from pathlib import Path
import secrets
import socket
import subprocess
import tempfile
import threading
import time

IDLE_SECONDS = 60


class Worker:
    def __init__(self):
        self.lock = threading.RLock()
        self.timer = self.proc = self.work = None

    def _stop(self):
        if self.timer:
            self.timer.cancel()
            self.timer = None
        if self.proc:
            if self.proc.poll() is None:
                self.proc.kill()
            self.proc.wait()
            self.proc = None
        if self.work:
            self.work.cleanup()
            self.work = None

    def release(self):
        with self.lock:
            self._stop()

    def held(self):
        with self.lock:
            return self.proc is not None and self.proc.poll() is None

    def _expire(self, timer):
        with self.lock:
            if timer is self.timer:
                self._stop()

    def _start(self, command, control, loras=None):
        self._stop()
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            self.port = probe.getsockname()[1]
        self.headers = {'Authorization': 'Bearer ' + secrets.token_hex(32),
                        'Content-Type':'application/json'}
        self.work = tempfile.TemporaryDirectory(prefix='anima-lite-',ignore_cleanup_errors=True)
        cpu = getattr(control,'lite_cpu',False)
        args = [*command, '--listen-ip','127.0.0.1','--listen-port',str(self.port),
                '--api-key',self.headers['Authorization'][7:],'--autodl','off','--no-media-view',
                '--conditioning-cache-size','1' if not loras and getattr(control,'lite_batch',False) else '0','--mmap']
        if loras:
            args.extend(loras.stage(Path(self.work.name),control))
        if not cpu:
            args.extend(['--max-vram','3','--rng','cuda'])
        self.log_path = Path(self.work.name)/'progress.log' if hasattr(control,'observe') else None
        output = self.log_path.open('wb') if self.log_path else None
        try:
            self.proc = subprocess.Popen(args,cwd=self.work.name,env=assets.child_env(not cpu),
                creationflags=subprocess.CREATE_NO_WINDOW,stdin=subprocess.DEVNULL,
                stdout=output if output else subprocess.DEVNULL,stderr=subprocess.STDOUT)
        finally:
            if output: output.close()
        self.command = command
        self.lora_key = loras.key if loras else None
        deadline = time.monotonic()+20
        while self.proc.poll() is None and time.monotonic()<deadline:
            control.check()
            conn = http.client.HTTPConnection('127.0.0.1',self.port,timeout=.08)
            try:
                conn.request('GET','/sdapi/v1/samplers',headers=self.headers)
                if conn.getresponse().status == 200:
                    return
                break
            except OSError:
                control.wait(.025)
            finally:
                conn.close()
        raise OSError('Anima worker did not start')

    @staticmethod
    def _post(port, headers, body, control):
        conn = http.client.HTTPConnection('127.0.0.1',port,timeout=120)
        try:
            control.check()
            conn.connect()
            sock = conn.sock
            control.track(sock)
            try:
                conn.request('POST','/sdapi/v1/txt2img',json.dumps(body).encode(),headers)
                response = conn.getresponse()
                if response.status!=200:
                    raise OSError('Anima render failed')
                raw = json.loads(response.read(16_000_000))['images'][0]
                return base64.b64decode(raw.split(',')[-1],validate=True)
            finally:
                control.forget(sock)
        finally:
            conn.close()

    def render(self, command, prompt, seed, width, height, control, decode, *, loras=None):
        with self.lock:
            success = False
            try:
                if self.timer:
                    self.timer.cancel()
                    self.timer = None
                key=loras.key if loras else None
                reuse = (self.held() and getattr(self,'command',None)==command
                         and getattr(self,'lora_key',None)==key)
                if not reuse:
                    self._start(command,control,loras)
                if hasattr(control,'observe') and self.log_path:
                    control.observe(self.log_path, reused=reuse)
                body = dict(prompt=prompt,seed=seed,steps=getattr(control,'lite_steps',8),width=width,height=height,
                            sampler_name='Euler',cfg_scale=getattr(control,'lite_cfg',1.0),batch_size=1,n_iter=1)
                if loras:
                    loras.apply(body)
                    offset=self.log_path.stat().st_size
                port,headers = self.port,self.headers
                data = control.run(lambda:self._post(port,headers,body,control))
                if loras:
                    # Only this request's log can prove that every adapter was applied.
                    loras.verify(self.log_path,offset)
                image = decode(data,'PNG',(width,height))
                control.check()
                control.art_execution = '再利用' if reuse else '起動'
                timer = threading.Timer(getattr(control,'lite_idle',IDLE_SECONDS),lambda:self._expire(timer))
                timer.daemon = True
                self.timer = timer
                timer.start()
                success = True
                return image
            finally:
                if not success:
                    self._stop()


worker = Worker()
atexit.register(worker.release)
