# しゃべる株先生 v2: 口パク(4段階)・まばたき・うなずき・寄り・上の見出し・字幕・BGM/効果音
# 使い方: python3 talk2.py ep.json [コマ番号...]   (voice.wav, timing.json, scr/ を先に用意)
import cv2, numpy as np, subprocess, sys, json, re, scipy.io.wavfile as w
from PIL import Image, ImageDraw, ImageFont
from mouth import state, x0, y0, x1, y1
FPS = 25
EP = json.load(open(sys.argv[1], encoding='utf-8'))
B = cv2.imread('base.png'); H, W = B.shape[:2]
sr, a = w.read('voice.wav'); a = a.astype(np.float32) / 32767
if a.ndim > 1: a = a.mean(1)
dur = len(a) / sr; N = int(dur * FPS) + 1
TIM = json.load(open('timing.json', encoding='utf-8'))
env = np.array([np.sqrt(np.mean(a[int(i/FPS*sr):int((i+1)/FPS*sr)]**2) + 1e-9) if int(i/FPS*sr) < len(a)-10 else 0.0 for i in range(N)])
env = np.clip(env / np.percentile(env, 95), 0, 1)
lv = np.select([env < 0.10, env < 0.35, env < 0.65], [0.0, 0.35, 0.7], 1.0)
for i in range(1, N-1):
    if lv[i] != lv[i-1] and lv[i] != lv[i+1]: lv[i] = lv[i-1]
# --- iPad
outer = np.float32([[34,1150],[1046,1150],[1066,1960],[14,1960]])
inner = np.float32([[58,1174],[1022,1174],[1040,1960],[40,1960]])
M = cv2.getPerspectiveTransform(np.float32([[0,0],[1200,0],[1200,960],[0,960]]), inner)
def poly(q):
    m = np.zeros((H,W), np.uint8); cv2.fillConvexPoly(m, q.astype(np.int32), 255, cv2.LINE_AA); return m.astype(np.float32)/255
fm = cv2.GaussianBlur(poly(outer), (5,5), 0); sm = poly(inner); sh = cv2.GaussianBlur(fm, (61,61), 0)
frameC = np.array([38,34,32], np.float32)
skin = B[948,370].astype(np.float32)
reg = np.zeros((H,W), bool); reg[1040:1560,0:360] = True
d = np.linalg.norm(B.astype(np.float32)-skin, axis=2)
hand = ((d < 70) & reg).astype(np.uint8)*255
n, lab, st, _ = cv2.connectedComponentsWithStats(hand); keep = np.zeros_like(hand)
for k in range(1, n):
    if st[k, cv2.CC_STAT_AREA] > 3000: keep[lab == k] = 255
cn, _ = cv2.findContours(keep, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); hm = np.zeros_like(keep); cv2.drawContours(hm, cn, -1, 255, -1)
hm = cv2.GaussianBlur(cv2.dilate(hm, np.ones((9,9),np.uint8)), (7,7), 0).astype(np.float32)/255
gl = np.zeros((960,1200,3), np.float32)
for yy in range(960): gl[yy] = max(0, 0.08-0.08*yy/400)
# --- blink
EYES = [(261,612,56,59), (513,660,56,60)]
def blink(img):
    for (ex,ey,ew,eh) in EYES:
        cx, cy = ex+ew//2, ey+eh//2
        col = img[ey+eh+14, cx].astype(int).tolist()
        cv2.ellipse(img, (cx,cy), (ew//2+8, eh//2+8), 0, 0, 360, col, -1, cv2.LINE_AA)
        cv2.ellipse(img, (cx,cy+6), (ew//2+2, 12), 0, 200, 340, (30,30,30), 6, cv2.LINE_AA)
    return img
rng = np.random.default_rng(7); blinks = set(); t = 1.2
while t < dur:
    f = int(t*FPS); blinks.update([f, f+1, f+2]); t += rng.uniform(2.6, 4.2)
# --- nods at sentence ends, punches at scene starts
nod = np.zeros(N)
for s, t0, t1 in TIM:
    c = t1*FPS
    for i in range(N): nod[i] += 14*np.exp(-((i-c)/3.5)**2)
punch = np.zeros(N)
for pt in EP.get('punch', []):
    for i in range(N):
        dt = i/FPS - pt
        if dt >= 0: punch[i] += 0.07*np.exp(-dt*2.2)*min(1, dt*8)
# --- overlays (banner + captions) drawn with PIL
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
def font(sz): return ImageFont.truetype(FB, sz)
def rich(draw, x, y, text, sz, stroke=8, fill=(255,255,255), hi=(255,214,64)):
    parts = re.split(r'(<y>.*?</y>)', text); f = font(sz)
    widths = []
    for p in parts:
        t = re.sub(r'</?y>', '', p); widths.append(draw.textlength(t, font=f))
    cx = x - sum(widths)/2
    for p, wd in zip(parts, widths):
        col = hi if p.startswith('<y>') else fill; t = re.sub(r'</?y>', '', p)
        draw.text((cx, y), t, font=f, fill=col, stroke_width=stroke, stroke_fill=(10,14,30)); cx += wd
def banner_img(t):
    im = Image.new('RGBA', (W, 330), (0,0,0,0)); dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((40, 28, W-40, 268), 34, fill=(8,20,44,215), outline=(242,193,78,255), width=5)
    tag = EP['banner_tag']; ft = font(44); tw = dr.textlength(tag, font=ft)
    dr.rounded_rectangle((W/2-tw/2-24, 48, W/2+tw/2+24, 112), 30, fill=(242,193,78,255))
    dr.text((W/2-tw/2, 50), tag, font=ft, fill=(11,31,58))
    base = 92; plain = re.sub(r'</?y>','',EP['banner'])
    while dr.textlength(plain, font=font(base)) > W-140: base -= 2
    s = 1 + 0.08*max(0, 1-t*3)
    rich(dr, W/2, 132+int(base*(1-s)/2), EP['banner'], int(base*s), stroke=6)
    return np.array(im)
def chunks():
    out = []
    for s, t0, t1 in TIM:
        parts = [p for p in re.split(r'(?<=、)', s) if p]
        segs = []
        for p in parts:
            p = p.strip()
            while len(p) > 24:
                segs.append(p[:20]); p = p[20:]
            if p: segs.append(p)
        tot = sum(len(x) for x in segs); tt = t0
        for sgm in segs:
            dt = (t1-t0)*len(sgm)/tot; out.append((sgm, tt, tt+dt)); tt += dt
    return out
CH = chunks()
def hl(s):
    return re.sub(r'([−\-+]?[0-9０-９][0-9０-９,，.]*(?:円|%|％|倍|番目|日)?)', r'<y>\1</y>', s)
def caption_img(i):
    t = i/FPS; cur = [c for c in CH if c[1] <= t < c[2]+0.12]
    im = Image.new('RGBA', (W, 180), (0,0,0,0))
    if cur:
        dr = ImageDraw.Draw(im); txt = cur[-1][0].rstrip('、。')
        if len(txt) <= 12: rich(dr, W/2, 50, hl(txt), 76, stroke=10)
        else:
            mid = len(txt)/2; best = None
            for k in range(3, len(txt)-2):
                if txt[k-1] in 'はがをにでとのも、' and (best is None or abs(k-mid) < abs(best-mid)): best = k
            if best is None or abs(best-mid) > 5: best = int(round(mid))
            for j, ln in enumerate([txt[:best], txt[best:]]): rich(dr, W/2, 4+j*86, hl(ln), 72, stroke=10)
    return np.array(im)
def over(base, rgba, y):
    h = rgba.shape[0]; al = rgba[...,3:4].astype(np.float32)/255
    seg = base[y:y+h].astype(np.float32); rgb = rgba[...,:3][...,::-1].astype(np.float32)
    base[y:y+h] = (seg*(1-al)+rgb*al).astype(np.uint8)
cache = {}
def mouthimg(o):
    if o not in cache: cache[o] = state(o)
    return cache[o]
def render(i):
    t = i/FPS; img = B.copy()
    img[y0:y1, x0:x1] = mouthimg(float(lv[i]))
    if i in blinks: img = blink(img)
    s = 1 + 0.006*np.sin(2*np.pi*t*0.6)
    A = cv2.getRotationMatrix2D((540,1150), 0.8*np.sin(2*np.pi*t*0.33), s); A[1,2] += -4*env[i] + nod[i]
    img = cv2.warpAffine(img, A, (W,H), borderMode=cv2.BORDER_REPLICATE)
    top = img.astype(np.float32)
    c = top*(1-0.45*sh[...,None]); c = c*(1-fm[...,None]) + frameC*fm[...,None]
    sc = cv2.imread(f'scr/{min(i, N-1):04d}.jpg').astype(np.float32)/255; sc = np.clip(sc*0.96+gl, 0, 1)
    wp = cv2.warpPerspective((sc*255).astype(np.uint8), M, (W,H), flags=cv2.INTER_AREA).astype(np.float32)
    c = c*(1-sm[...,None]) + wp*sm[...,None]
    hmw = cv2.warpAffine(hm, A, (W,H))[...,None]; c = c*(1-hmw) + top*hmw
    c = c.clip(0,255).astype(np.uint8)
    z = 1 + punch[i]
    if z > 1.001:
        Z = cv2.getRotationMatrix2D((540, 1250), 0, z); c = cv2.warpAffine(c, Z, (W,H), borderMode=cv2.BORDER_REPLICATE)
    over(c, banner_img(t), 0)
    over(c, caption_img(i), 968)
    return c
if len(sys.argv) > 2:
    for i in map(int, sys.argv[2:]): cv2.imwrite(f'pv_{i}.png', cv2.resize(render(i), (360,640)))
    sys.exit()
# --- audio: voice + BGM + pops
subprocess.run(['python3', 'bgm.py', 'bgm.wav', str(dur+1), str(EP.get('bgm_shift', -3)), str(EP.get('bgm_bpm', 96))], check=True)
srb, bg = w.read('bgm.wav'); bg = bg.astype(np.float32)/32767
if bg.ndim > 1: bg = bg.mean(1)
bg = np.interp(np.arange(len(a))*srb/sr, np.arange(len(bg)), bg)[:len(a)]
mix = a*1.0 + bg*0.10
pt = np.arange(int(sr*0.12))/sr; pop = np.sin(2*np.pi*(880+600*np.exp(-pt*40))*pt)*np.exp(-pt*30)*0.25
for p in EP.get('punch', []):
    k = int(p*sr); mix[k:k+len(pop)] += pop[:max(0, len(mix)-k)]
mix = mix/np.abs(mix).max()*0.95
w.write('mix.wav', sr, (mix*32767).astype(np.int16))
pr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r',str(FPS),'-i','-','-i','mix.wav','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',EP.get('out','kabu_talk2.mp4')], stdin=subprocess.PIPE)
for i in range(N): pr.stdin.write(render(i).tobytes())
pr.stdin.close(); pr.wait(); print('done', N)
