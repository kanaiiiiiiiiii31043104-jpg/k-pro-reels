# python3 run.py epdir   (epdir/ep.json: S, scenes[{at,...}], banner_tag, banner, out)
import sys, os, json, subprocess, shutil
K='/home/claude/kabu'; D=os.path.abspath(sys.argv[1]); ep=json.load(open(f'{D}/ep.json'))
for f in ['talk2.py','mouth.py','bgm.py','base.png']: shutil.copy(f'{K}/{f}', D)
os.chdir(D)
import pyopenjtalk, numpy as np, scipy.io.wavfile as w
sr=48000; out=[np.zeros(int(sr*0.25))]; t=0.25; tim=[]
for s in ep['S']:
    ss=s
    for k,v in ep.get('say',{}).items(): ss=ss.replace(k,v)
    x,_=pyopenjtalk.tts(ss,speed=1.38,half_tone=-2.0)
    tim.append([s,round(t,3),round(t+len(x)/sr,3)]); out.append(x); t+=len(x)/sr; out.append(np.zeros(int(sr*0.15))); t+=0.15
a=np.concatenate(out); a=a/np.abs(a).max()*0.89*32767
w.write('voice.wav',sr,a.astype(np.int16)); json.dump(tim,open('timing.json','w'),ensure_ascii=False)
dur=t; sc=ep['scenes']
for i,s in enumerate(sc):
    s['t0']=0 if i==0 else tim[s['at']][1]-0.1
    s['t1']=(tim[sc[i+1]['at']][1]-0.1) if i+1<len(sc) else dur+1
ep['punch']=[round(s['t0']+0.1,2) for s in sc[1:]]
json.dump(ep,open('ep.json','w'),ensure_ascii=False)
html=open(f'{K}/screen_gen.html').read().replace('__SCENES__',json.dumps(sc,ensure_ascii=False))
open('screen.html','w').write(html)
N=int(dur*25)+1
from playwright.sync_api import sync_playwright
os.makedirs('scr',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1200,'height':960}); pg.goto(f'file://{D}/screen.html'); pg.wait_for_timeout(300)
    for i in range(N): pg.evaluate(f'renderAt({i/25})'); pg.screenshot(path=f'scr/{i:04d}.jpg',type='jpeg',quality=88)
    b.close()
if len(sys.argv)>2: subprocess.run(['python3','talk2.py','ep.json',*sys.argv[2:]],check=True); sys.exit()
subprocess.run(['python3','talk2.py','ep.json'],check=True)
print('dur',round(dur,1))
