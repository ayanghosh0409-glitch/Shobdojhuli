import pathlib
from playwright.sync_api import sync_playwright
import json
words=[{"id":str(i),"word":w,"meaning":"m","lang":l,"date":d,"created":i,"refs":[]} for i,(w,l,d) in enumerate([("serene","en","2026-12-28"),("নদী","bn","2026-12-27"),("lucid","en","2026-12-20"),("candid","en","2026-12-02")])]
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':760});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script('''window.Native={http(id){setTimeout(()=>window.__reply(id,200,JSON.stringify({candidates:[{content:{parts:[{text:'{"title":"T","article":"A [[serene]] day."}'}]}}]})),50)}};if(!localStorage.diary)localStorage.diary=%s'''%json.dumps(json.dumps({"words":words,"arts":{}})))
    pg.goto((pathlib.Path(__file__).resolve().parent.parent/'assets/index.html').as_uri());pg.wait_for_timeout(0)
    pg.click('#views [data-v=article]');print('list hidden',pg.is_hidden('#wordBox'))
    pg.click('#write');pg.wait_for_timeout(200);print('no key opens settings',pg.is_visible('#key'));pg.wait_for_timeout(0)
    pg.fill('#key','x');pg.click('#saveKey');print('menu closed',pg.is_hidden('#menu'))
    pg.click('#write');pg.wait_for_timeout(300);print(pg.inner_text('#text'));pg.wait_for_timeout(0)
    pg.click('#views [data-v=words]');print('article hidden',pg.is_hidden('#artBox'));pg.click('#menuBtn');pg.click('#history button >> nth=3');print(pg.inner_text('#olderText'),errs)
    b.close()
