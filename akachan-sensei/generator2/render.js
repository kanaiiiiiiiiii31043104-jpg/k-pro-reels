// Usage: node render.js ep.json  -> ov_ng.png, ov_ok.png, card.png (1080x1920)
const { chromium } = require('playwright');
const ep = require(require('path').resolve(process.argv[2]));
const css = `html,body{margin:0;width:1080px;height:1920px;font-family:'Noto Sans CJK JP',sans-serif;background:transparent}
.top{position:absolute;top:70px;left:0;right:0;text-align:center}
.title{display:inline-block;background:rgba(255,255,255,.95);color:#222;font-weight:900;font-size:66px;padding:14px 46px;border-radius:26px;box-shadow:0 6px 18px rgba(0,0,0,.18)}
.lab{display:block;width:max-content;margin:-8px auto 0;color:#fff;font-weight:900;font-size:50px;padding:4px 30px;border-radius:14px}
.ng{background:#E5483B}.ok{background:#21A05A}
.cap{position:absolute;left:0;right:0;bottom:430px;text-align:center;font-weight:900;color:#fff;
 -webkit-text-stroke:12px rgba(0,0,0,.85);paint-order:stroke fill;line-height:1.25}
.l1{font-size:62px}.l2{font-size:62px;color:#FFE14D}.en{font-size:46px;margin-top:6px}
.card{position:absolute;inset:0;background:#FFF5F8}
.ch{background:#FF6FA5;color:#fff;font-weight:900;font-size:70px;text-align:center;padding:150px 40px 50px}
.it{margin:60px 80px 0;background:#fff;border:5px solid #FF8FB8;border-radius:34px;padding:40px 36px;display:flex;align-items:center;gap:30px}
.n{flex:none;width:84px;height:84px;border-radius:50%;background:#FF6FA5;color:#fff;font-weight:900;font-size:50px;display:flex;align-items:center;justify-content:center}
.t{font-weight:900;font-size:52px;color:#222;line-height:1.3}
.cta{text-align:center;margin-top:90px;font-weight:900;font-size:56px;color:#E0457F}
.ce{text-align:center;margin-top:18px;font-weight:800;font-size:42px;color:#666}
.cs{text-align:center;margin-top:14px;font-weight:700;font-size:36px;color:#999}`;
const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;');
const ov = (lab, c) => `<div class="top"><div class="title">${esc(ep.title)}</div><div class="lab ${lab}">${lab=='ng'?'✕ NG':'〇 OK'}</div></div>
<div class="cap"><div class="l1">${esc(c[0])}</div><div class="l2">${esc(c[1])}</div>${c[2]?`<div class="en">${esc(c[2])}</div>`:''}</div>`;
const card = `<div class="card"><div class="ch">${esc(ep.card_title)}</div>${ep.tips.map((t,i)=>`<div class="it"><div class="n">${i+1}</div><div class="t">${esc(t)}</div></div>`).join('')}
<div class="cta">${esc(ep.cta)}</div><div class="ce">${esc(ep.end_en)}</div><div class="cs">赤ちゃん先生</div></div>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for (const [name,body] of [['ov_ng.png',ov('ng',ep.ng)],['ov_ok.png',ov('ok',ep.ok)],['card.png',card]]){
 await p.setContent(`<html><head><meta charset="utf-8"><style>${css}</style></head><body>${body}</body></html>`);
 await p.screenshot({path:name,omitBackground:true});}
await b.close();})();
