from pathlib import Path
import time,csv,io
root=Path(__file__).resolve().parent
from functools import lru_cache
import numpy as np,onnxruntime as ort
from PIL import Image,ImageOps
from devices import adapters, cpu_name

try:
    cards = adapters() if "DmlExecutionProvider" in ort.get_available_providers() else []
except Exception:
    cards = []
cpu = "CPU · " + cpu_name()
options = {"auto": "自动 · GPU 优先" if cards else "自动 · CPU"}
options.update({f"gpu:{a.index}": "GPU · " + a.name for a in cards})
options["cpu"] = cpu
failed = set()
eva = root / "model" / "wd-eva02-large-v3"

@lru_cache(maxsize=1)
def labels():
    with open(eva / "selected_tags.csv", encoding="utf-8-sig") as f:
        return [(r["name"], r["category"]) for r in csv.DictReader(f)]

cache={}
def tensor(data):
    with Image.open(io.BytesIO(data)) as im:
        if im.width*im.height>40000000:raise ValueError('图片超过 4000 万像素')
        im=ImageOps.exif_transpose(im).convert('RGBA')
        im=im.resize(tuple(max(1,round(448*x/max(im.size))) for x in im.size),Image.Resampling.LANCZOS)
        bg=Image.new('RGB',(448,448),'white')
        bg.paste(im,((448-im.width)//2,(448-im.height)//2),im)
        return np.asarray(bg,dtype=np.float32)[None,:,:,::-1].copy()
def infer(x,device):
    key=device
    if key not in cache:
        cache.clear()
        providers=['CPUExecutionProvider']
        opts=ort.SessionOptions()
        if device.startswith('gpu:'):
            gpu=int(device.split(':')[1])
            opts.enable_mem_pattern=False
            opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
            providers.insert(0,('DmlExecutionProvider',{'device_id':str(gpu)}))
        s=ort.InferenceSession(str(eva/'model.onnx'),sess_options=opts,providers=providers)
        if device.startswith('gpu:') and 'DmlExecutionProvider' not in s.get_providers():raise RuntimeError()
        s.disable_fallback()
        cache[key]=s
    s=cache[key]
    return s.run(None,{s.get_inputs()[0].name:x})[0][0]

def run_device(x, device):
    if device not in options:
        raise ValueError("无效设备")
    targets = [k for k in options if k.startswith("gpu:")] if device == "auto" else [device]
    for key in targets:
        if key == "cpu" or (device == "auto" and key in failed):
            continue
        try:
            result = infer(x, key)
            failed.discard(key)
            return result, options[key]
        except Exception as err:
            print(options[key], "DirectML", type(err).__name__, flush=True)
            cache.pop(key, None)
            failed.add(key)
    fallback = "（GPU 不可用，已回退）" if targets and device != "cpu" else ""
    return infer(x, "cpu"), cpu + fallback

def predict(data,device="auto"):
    start=time.perf_counter()
    table=labels()
    p,used=run_device(tensor(data),device)
    if len(p)!=len(table):raise ValueError('模型和词表不匹配')
    ids=set(np.flatnonzero(p>=.1))
    ids.update(i for i,t in enumerate(table) if t[1]=='9')
    tags=[[table[i][0],round(float(p[i]),4),table[i][1]] for i in sorted(ids,key=lambda i:-p[i])]
    return dict(tags=tags,device=used,ms=round(1000*(time.perf_counter()-start)))
