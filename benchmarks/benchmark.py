"""Python 3.11+. Starts one release server on an unused loopback port."""
import base64, hashlib, io, json, os, socket, subprocess, sys, time, urllib.request, urllib.error, wave
from pathlib import Path
import numpy as np

def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def run(exe, models, flags, endpoint, body, inspect, runs):
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = 'http://127.0.0.1:' + str(port)
    result = dict(server=sha(exe), models={Path(f).name:sha(f) for f in models},
                  request=body, runs=[])
    with open('server.log','wb') as log:
        start=time.perf_counter()
        proc=subprocess.Popen([exe, *flags, str(port)],stdout=log,stderr=subprocess.STDOUT,
                              creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            while time.perf_counter()-start < 300:
                if proc.poll() is not None: raise RuntimeError('See server.log')
                try:
                    with urllib.request.urlopen(base+'/health', timeout=2): break
                except urllib.error.HTTPError as e:
                    if e.code == 404: break
                except (OSError,TimeoutError): pass
                time.sleep(.2)
            else: raise TimeoutError()
            result['ready_seconds']=round(time.perf_counter()-start,3)
            for _ in range(runs):
                req=urllib.request.Request(base+endpoint,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
                start=time.perf_counter()
                try:
                    with urllib.request.urlopen(req,timeout=600) as r: raw=r.read()
                except urllib.error.HTTPError as e:
                    print(e.read()[:320]); raise
                dt=round(time.perf_counter()-start,3)
                stats=inspect(raw)
                result['runs'].append(dict(seconds=dt, **stats))
                print(result['runs'][-1],flush=True)
                Path('results.json').write_text(json.dumps(result,indent=2)+'\n')
        finally:
            if proc.poll() is None: proc.terminate()
            proc.wait(timeout=20)

def check(raw):
    with wave.open(io.BytesIO(raw),'rb') as w:
        assert w.getsampwidth()==2
        frames=w.getnframes()
        rate=w.getframerate()
        audio=np.frombuffer(w.readframes(frames),dtype='<i2').astype(float)/32768
        assert audio.size and np.max(np.abs(audio))>0
        return dict(rate=rate,frames=frames,duration=round(frames/rate,4),
            rms=round(float(np.sqrt(np.mean(audio**2))),6),sha256=hashlib.sha256(raw).hexdigest())
exe,model,backend=sys.argv[1:]
run(exe,[model,Path(model).parent/'embeddings/alba.safetensors'],
    ['--task','tts','--family','pocket_tts','--model',model,'--voice-id','alba','--seed','42',
     '--backend',backend,'--threads','12','--host','127.0.0.1','--port'],
    '/v1/audio/speech',dict(model='pocket_tts',input='The red ceramic cup is on the table.',response_format='wav'),check,3)

