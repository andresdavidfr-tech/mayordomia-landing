"""Genera los 3 flyers del día (1080x1350). Uso: python3 -I make_flyers.py DIA carpeta_salida"""
import sys, json, pathlib, shutil, asyncio, html
HERE = pathlib.Path(__file__).resolve().parent
day, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
F = json.load(open(HERE/'flyers.json', encoding='utf-8'))[day]
E = html.escape
CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:'DM Sans';}
.top{position:absolute;left:80px;top:78px;display:flex;align-items:center;gap:16px}.top img{height:78px}
.pill{background:#111;color:#C9BA9E;border-radius:999px;padding:10px 28px;font:800 36px Montserrat}.pill b{color:#fff}
.kick{position:absolute;left:80px;top:230px;font:700 28px 'DM Sans';letter-spacing:.18em;text-transform:uppercase}
.h{position:absolute;left:80px;right:80px;font:800 92px/1.04 Montserrat;letter-spacing:-.025em}
.s{position:absolute;left:80px;right:100px;font:500 42px/1.3 'DM Sans'}
.foot{position:absolute;left:80px;right:80px;bottom:60px;font:700 32px 'DM Sans'}.foot small{display:block;font:500 28px 'DM Sans';margin-top:8px;opacity:.85}
.c1{position:absolute;border-radius:50%;width:700px;height:700px;right:-300px;top:-250px;opacity:.18}
ul{position:absolute;left:80px;right:80px;top:640px;list-style:none;padding:0}
li{font:600 42px/1.25 'DM Sans';padding:26px 0 26px 80px;position:relative;border-top:3px solid rgba(35,34,30,.15)}
li:before{content:'';position:absolute;left:8px;top:32px;width:42px;height:42px;border-radius:50%;background:#8A9A5B}
li:after{content:'✓';position:absolute;left:19px;top:34px;font:800 30px Montserrat;color:#23221E}
.chip{position:absolute;left:80px;background:#23221E;color:#FAF5EA;border-radius:999px;padding:16px 38px;font:700 34px 'DM Sans'}
"""
def page(bg, fg, circle, body):
    return f"<!doctype html><meta charset=utf-8><style>{CSS}body{{background:{bg};color:{fg}}}.c1{{background:{circle}}}</style><body><div class=c1></div><div class=top><img src=logo.png><span class=pill>Mayordom<b>IA</b></span></div>{body}"
a = page('#171612','#FAF5EA','#C9BA9E', f"<style>.pill{{outline:2px solid #C9BA9E}}.top img{{background:#EFE5CF;border-radius:18px;padding:6px 8px}}</style><div class=kick style='color:#C9BA9E'>{E(F['rubro'])}</div><div class=h style='top:330px;color:#FAF5EA'>{E(F['a'][0])}</div><div class=s style='top:900px;color:#DFD0AE'>{E(F['a'][1])}</div><div class=foot style='color:#C9BA9E'>Atiende como vos. Sin dormir.<small>mayordomia-landing.vercel.app</small></div>")
b = page('#EFE5CF','#23221E','#8A9A5B', f"<div class=kick style='color:#6d7a44'>La propuesta</div><div class=h style='top:320px;font-size:82px'>{E(F['b'][0])}</div><ul>{''.join('<li>'+E(x)+'</li>' for x in F['b'][1])}</ul><div class=foot>Instalación y primer mes sin costo<small>Hasta el 31/01/2027 · mayordomia-landing.vercel.app</small></div>")
c = page('#8A9A5B','#23221E','#FAF5EA', f"<div class=kick>{E('Para '+F['rubro'].lower()) if F['rubro'] not in ('Promo','Nochebuena','Navidad','Siempre hay una persona') else 'Promo de lanzamiento'}</div><div class=h style='top:330px;font-size:104px'>Instalación y primer mes sin costo</div><div class=s style='top:830px;color:#23221E'>Contratando hasta el <b>31/01/2027</b>, paquetes Inicial y Profesional. Probá la simulación gratis en la web.</div><div class=chip style='top:1050px'>WhatsApp 11 3404 1112</div><div class=foot style='color:#23221E'>holamayordomia@gmail.com<br>mayordomia-landing.vercel.app<small>No incluye costos de terceros (Meta, Google).</small></div>")
for n, h in (('a',a),('b',b),('c',c)):
    (HERE/f'_f{n}.html').write_text(h, encoding='utf-8')
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch(executable_path=shutil.which('google-chrome') or '/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await br.new_page(viewport={'width':1080,'height':1350})
        for n in 'abc':
            await pg.goto((HERE/f'_f{n}.html').as_uri()); await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(out/f'flyer-{day}-{n}.png'))
        await br.close()
asyncio.run(main())
for n in 'abc': (HERE/f'_f{n}.html').unlink()
print('ok', day)
