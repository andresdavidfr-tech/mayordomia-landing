"""Genera un reel vertical 1080x1920 de MayordomIA. Uso: python3 -I make_reel.py [DIA 21..27] [salida.mp4]
Sin DIA usa el de hoy (hora Argentina); fuera de 21-27 rota los 7 temas."""
import sys, json, os, subprocess, shutil, datetime, pathlib, asyncio
HERE = pathlib.Path(__file__).resolve().parent
topics = json.load(open(HERE/'topics.json', encoding='utf-8'))
today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))
key = sys.argv[1] if len(sys.argv) > 1 else str(today.day)
if key not in topics:
    key = sorted(topics)[(today.toordinal()) % len(topics)]
out = sys.argv[2] if len(sys.argv) > 2 else str(HERE/f'reel-{key}.mp4')
T = topics[key]
FPS, DUR = 24, 14.0
html = """<!doctype html><meta charset=utf-8><style>
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;overflow:hidden;background:#EFE5CF;font-family:'DM Sans';color:#23221E;position:relative}
.c1{position:absolute;width:1100px;height:1100px;border-radius:50%;background:#DFD0AE;left:-520px;top:-380px;opacity:.7}
.c2{position:absolute;width:900px;height:900px;border-radius:50%;background:#8A9A5B;right:-460px;bottom:-420px;opacity:.5}
.abs{position:absolute;left:0;right:0;text-align:center}
.brand{top:210px;display:flex;justify-content:center;align-items:center;gap:20px}
.brand img{height:96px}.pill{background:#23221E;color:#DFD0AE;border-radius:999px;padding:12px 34px;font:800 44px Montserrat}.pill b{color:#fff}
.tag{top:350px;font:700 30px 'DM Sans';letter-spacing:.18em;text-transform:uppercase;color:#6d7a44}
.hook{top:410px;padding:0 90px;font:800 74px/1.08 Montserrat;letter-spacing:-.02em}
.chat{position:absolute;top:900px;left:80px;right:80px;display:flex;flex-direction:column;gap:26px}
.b{max-width:80%;padding:26px 32px;border-radius:34px;font:500 40px/1.25 'DM Sans';box-shadow:0 6px 0 rgba(35,34,30,.08)}
.b.c{align-self:flex-start;background:#FAF5EA;border-bottom-left-radius:8px}
.b.a{align-self:flex-end;background:#8A9A5B;border-bottom-right-radius:8px}
.who{font:700 24px 'DM Sans';opacity:.6;margin-bottom:6px;letter-spacing:.06em;text-transform:uppercase}
.end{top:560px;padding:0 80px}
.end h2{font:800 96px/1.04 Montserrat;letter-spacing:-.025em}
.end .p{display:inline-block;margin-top:56px;background:#8A9A5B;border-radius:999px;padding:18px 44px;font:700 38px 'DM Sans'}
.end .u{margin-top:60px;font:700 40px 'DM Sans'}.end .m{margin-top:18px;font:500 34px 'DM Sans'}
</style><body><div class=c1></div><div class=c2></div>
<div class="abs brand" id=brand><img src=logo.png><span class=pill>Mayordom<b>IA</b></span></div>
<div class="abs tag" id=tag></div><div class="abs hook" id=hook></div><div class=chat id=chat></div>
<div class="abs end" id=end><h2>Atiende como vos.<br>Sin dormir.</h2><div class=p>Instalación y primer mes sin costo</div>
<div class=u>mayordomia-landing.vercel.app</div><div class=m>Escribinos por privado · holamayordomia@gmail.com</div></div>
<script>
const T=__T__;const $=id=>document.getElementById(id);
$('tag').textContent=T.tag;$('hook').textContent=T.hook;
const chat=$('chat');T.chat.forEach(([w,t],i)=>{const d=document.createElement('div');d.className='b '+w;d.innerHTML='<div class=who>'+(w=='c'?'Cliente':'MayordomIA')+'</div>'+t;d.dataset.s=3.4+i*2.1;chat.appendChild(d)});
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ease=p=>1-Math.pow(1-p,3);
function show(el,t,s,d=.45,rise=36){const p=ease(cl((t-s)/d));el.style.opacity=p;el.style.transform='translateY('+((1-p)*rise)+'px)'}
window.draw=t=>{show($('brand'),t,.1);show($('tag'),t,.5);show($('hook'),t,.9,.7);
 const fade=1-ease(cl((t-10.6)/.5));
 [...chat.children].forEach(d=>{show(d,t,+d.dataset.s);d.style.opacity=d.style.opacity*fade});
 $('hook').style.opacity=$('hook').style.opacity*fade;$('tag').style.opacity=$('tag').style.opacity*fade;
 show($('end'),t,11.0,.7,50)}
draw(0)
</script>""".replace('__T__', json.dumps(T, ensure_ascii=False))
(HERE/'_reel.html').write_text(html, encoding='utf-8')
frames = HERE/'_frames'
shutil.rmtree(frames, ignore_errors=True); frames.mkdir()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=shutil.which('google-chrome') or '/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto((HERE/'_reel.html').as_uri()); await pg.wait_for_timeout(600)
        for i in range(int(FPS*DUR)):
            await pg.evaluate(f'draw({i/FPS})')
            await pg.screenshot(path=str(frames/f'f{i:04d}.jpg'), type='jpeg', quality=88)
        await b.close()
asyncio.run(main())
subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',str(frames/'f%04d.jpg'),
 '-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','20',
 '-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','96k',out], check=True)
shutil.rmtree(frames, ignore_errors=True)
print(out, key)
