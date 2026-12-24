"""Live renderer state. Only the current job is observed; no simulated progress."""
import io
import re
import shutil
import subprocess
import threading
import time

from job_control import Control
import art_engine as engine


class LoRASet:
    """Anima Lite's validated selection for one sd-server request."""
    def __init__(self, adapter):
        self.items=adapter if isinstance(adapter,list) else [adapter]
        self.files=[engine.LORA_DIR/item['lora'] for item in self.items]
        self.key=tuple(self.fingerprint(p) for p in self.files)
        self.aliases=['selected','selected2'][:len(self.items)]

    @staticmethod
    def fingerprint(path):
        info=path.lstat()
        return (path,info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns)

    def stage(self, folder, control):
        for path,alias,expected in zip(self.files,self.aliases,self.key):
            control.check()
            shutil.copyfile(path,folder/(alias+'.safetensors'))
            if self.fingerprint(path)!=expected:
                raise ValueError('読み込み中にLoRAが変更されました。')
        return ['--lora-model-dir',str(folder),'--lora-apply-mode','forward']

    def apply(self, body):
        # The CLI removes each "<lora:...>" but leaves its separator. This
        # whitespace affects Anima's tokenizer. sd-server takes a JSON array.
        body['prompt']+=' '*len(self.items)
        body['lora']=[dict(path=name+'.safetensors',multiplier=item['loraStrength'])
                      for name,item in zip(self.aliases,self.items)]

    def verify(self, path, offset):
        with path.open('rb') as f:
            f.seek(offset)
            log=io.BytesIO(f.read())
        results=[engine.lora_result(log,name) for name in self.aliases]
        for item,result in zip(self.items,results):
            item.update(result)


class Job(Control):
    lite_job=True

    def __init__(self,count,params,idle,folder):
        super().__init__()
        self.lite_cpu=params['device']=='cpu'
        self.lite_steps=params['steps']
        self.lite_cfg=params['cfg']
        self.lite_output=folder
        self.lite_batch=count>1
        self.lite_idle=idle or 60
        self.lite_metadata={}
        self.completed=[]
        self.count=count
        self.monitor=threading.Lock()
        self.last_gpu=0
        self.free=None
        self.begin(1)

    def begin(self,index):
        with self.monitor:
            self.log=None
            self.index=index
            self.step=0
            self.art_execution='単発'
            self.phase='準備中'
            self.start=time.monotonic()

    def observe(self, path, reused=False):
        with self.monitor:
            self.log=path
            self.offset=path.stat().st_size if reused else 0
            self.tail=b''
            self.phase='プロンプトを処理中' if reused else 'モデル読み込み中'

    def saving(self):
        with self.monitor:
            self.log=None
            self.phase='保存中'

    def _gpu(self):
        try:
            r=subprocess.run(['nvidia-smi.exe','-i','0','--query-gpu=memory.free','--format=csv,noheader,nounits'],
                 capture_output=True,check=True,timeout=2,creationflags=subprocess.CREATE_NO_WINDOW)
            self.free=int(r.stdout.strip())
        except (OSError,ValueError,subprocess.SubprocessError):
            self.free=None

    def read_log(self):
        if not self.log: return
        try:
            with self.log.open('rb') as f:
                f.seek(self.offset)
                buf=f.read(262144)
                self.offset=f.tell()
        except OSError:
            return
        if not buf:return
        buf=self.tail+buf
        self.tail=buf[-100:]
        for m in re.finditer(rb'sampling started|\|\s*(\d+)/(\d+)\s+-|sample completed|vae_decode completed|encoding prompt|DGL execution completed',buf):
            if m[1]:
                if int(m[2])==self.lite_steps:
                    self.step=int(m[1])
                    self.phase='サンプリング中'
            elif m[0]==b'sampling started': self.phase='サンプリング中'
            elif m[0]==b'encoding prompt': self.phase='プロンプトを処理中'
            elif m[0]==b'sample completed': self.phase='デコード中'
            else: self.phase='画像を取得中'

    def status(self):
        with self.monitor:
            self.read_log()
            now=time.monotonic()
            if not self.lite_cpu and now-self.last_gpu>=2 and not self.is_set():
                self.last_gpu=now
                threading.Thread(target=self._gpu,daemon=True).start()
            return dict(index=self.index,count=self.count,phase=self.phase,step=self.step,
                        steps=self.lite_steps,free=self.free,seconds=round(now-self.start,2),
                        items=list(self.completed))

