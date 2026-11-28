// node mont.js ep.json -> seg_i.png for each segment, card.png
const { chromium } = require('playwright');
const ep = require(require('path').resolve(process.argv[2]));
const css = `html,body{margin:0;width:1080px;height:1920px;font-family:'Noto Sans CJK JP',sans-serif;background:transparent}
.top{position:absolute;top:70px;left:0;right:0;text-align:center}
.title{display:inline-block;background:rgba(255,255,255,.95);color:#222;font-weight:900;font-size:62px;padding:14px 40px;border-radius:26px;box-shadow:0 6px 18px rgba(0,0,0,.18)}
.lab{display:block;width:max-content;margin:-8px auto 0;color:#fff;font-weight:900;font-size:48px;padding:4px 30px;border-radius:14px}
.ng{background:#E5483B}.ok{background:#21A05A}.pk{background:#FF6FA5}
.big{position:absolute;left:0;right:0;top:620px;text-align:center;font-weight:900;font-size:120px;color:#fff;-webkit-text-stroke:16px rgba(0,0,0,.85);paint-order:stroke fill;line-height:1.2}
.big .y{color:#FFE14D}
.cap{position:absolute;left:0;right:0;bottom:430px;text-align:center;font-weight:900;color:#fff;-webkit-text-stroke:12px rgba(0,0,0,.85);paint-order:stroke fill;line-height:1.25}
.l1{font-size:60px}.l2{font-size:62px;color:#FFE14D}.en{font-size:46px;margin-top:6px}
.card{position:absolute;inset:0;background:#FFF5F8}
.ch{background:#FF6FA5;color:#fff;font-weight:900;font-size:64px;text-align:center;padding:140px 40px 46px;line-height:1.25}
.it{margin:30px 70px 0;background:#fff;border:5px solid #FF8FB8;border-radius:30px;padding:24px 30px;display:flex;align-items:center;gap:26px}
.n{flex:none;width:74px;height:74px;border-radius:50%;background:#FF6FA5;color:#fff;font-weight:900;font-size:44px;display:flex;align-items:center;justify-content:center}
.t{font-weight:900;font-size:44px;color:#222;line-height:1.3}.t small{display:block;font-size:32px;color:#777;font-weight:700}
.cta{text-align:center;margin-top:50px;font-weight:900;font-size:52px;color:#E0457F}
.ce{text-align:center;margin-top:14px;font-weight:800;font-size:40px;color:#666}
.cs{text-align:center;margin-top:12px;font-weight:700;font-size:32px;color:#999}`;
const esc = s => String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;');
const seg = s => `${s.title!==null?`<div class="top"><div class="title">${esc(s.title??ep.title)}</div>${s.label?`<div class="lab ${s.lc||'pk'}">${esc(s.label)}</div>`:''}</div>`:''}
${s.big?`<div class="big" style="font-size:${s.bs||120}px">${s.big.map((l,i)=>`<div class="${i?'y':''}">${esc(l)}</div>`).join('')}</div>`:''}
${s.lines?`<div class="cap">${s.lines[0]?`<div class="l1">${esc(s.lines[0])}</div>`:''}${s.lines[1]?`<div class="l2">${esc(s.lines[1])}</div>`:''}${s.lines[2]?`<div class="en">${esc(s.lines[2])}</div>`:''}</div>`:''}`;
const card = `<div class="card"><div class="ch">${esc(ep.card_title).replace(/\n/g,'<br>')}</div>${ep.tips.map((t,i)=>`<div class="it"><div class="n">${i+1}</div><div class="t">${esc(t[0])}${t[1]?`<small>${esc(t[1])}</small>`:''}</div></div>`).join('')}
<div class="cta">${esc(ep.cta)}</div><div class="ce">${esc(ep.end_en)}</div><div class="cs">${esc(ep.source||'赤ちゃん先生')}</div></div>`;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const jobs=ep.segs.map((s,i)=>[`seg_${i}.png`,seg(s)]);jobs.push(['card.png',card]);
for (const [name,body] of jobs){await p.setContent(`<html><head><meta charset="utf-8"><style>${css}</style></head><body>${body}</body></html>`);await p.screenshot({path:name,omitBackground:true});}
await b.close();})();
