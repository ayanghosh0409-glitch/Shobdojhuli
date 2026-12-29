import pathlib
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':760});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script('''window.Native={http(id,u,k,body){const t=body.includes('inline_data')?'[{"word":"lucid","meaning":"","unsure":true},{"word":"candid","meaning":"frank","unsure":false}]':body.includes('qzxv')?'[{"word":"qzxv","meaning":""}]':body.includes('lucid')?'[{"word":"lucid","meaning":"clear"}]':'[{"word":"serene","meaning":"calm and peaceful"}]';setTimeout(()=>window.__reply(id,200,JSON.stringify({candidates:[{content:{parts:[{text:t}]}}]})),100)}};if(!localStorage.diary)localStorage.diary='{"words":[],"arts":{}}';''')
    pg.goto((pathlib.Path(__file__).resolve().parent.parent/'assets/index.html').as_uri())
    def typed(w):
        pg.click('#typeBtn');pg.fill('#rw0',w);pg.click('#save');pg.wait_for_timeout(300)
    typed('serene');print(pg.inner_text('#list'))
    pg.evaluate("localStorage.setItem('key','x')");pg.click('text=Find meaning');pg.wait_for_timeout(300);print(pg.inner_text('#list'))
    typed('qzxv')
    pg.set_input_files('#gal',files=[{'name':'a.png','mimeType':'image/png','buffer':pg.screenshot()}]);pg.click('#read');pg.wait_for_timeout(400);pg.click('#save');pg.wait_for_timeout(400)
    print(pg.inner_text('#list'),errs)
    b.close()
