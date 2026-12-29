from playwright.sync_api import sync_playwright
import pathlib,json
page=(pathlib.Path(__file__).resolve().parent.parent/'assets/index.html') if pathlib.Path(__file__).parent.name=='tests' else pathlib.Path(__file__).resolve().parent/'assets/index.html'
STUB='''window.log=[];window.Native={http(id,u,k,body){let t;
 if(u.includes('generativelanguage')){const a=body.includes('inline_data')?'[{"word":"candid","meaning":"frank","unsure":true}]':body.includes('diary-style')?'{"title":"T","article":"A [[lucid]] day."}':'[{"word":"lucid","meaning":"clear"}]';t=JSON.stringify({candidates:[{content:{parts:[{text:a}]}}]})}
 else if(u.includes('wikipedia'))t='{"query":{"search":[{"pageid":5,"title":"Lucidity","snippet":"x"}]}}';else t='<rss><channel></channel></rss>';
 setTimeout(()=>window.__reply(id,200,t),60)},sync(){},night(){return false},bars(n){log.push(n)},todayWord(){return ''},opened(){return ''},
 daily(){return JSON.stringify({on:false,hour:9,minute:0,allowed:true})},setDaily(){log.push('set')},testDaily(){setTimeout(()=>window.__tested('Sent.'),30)}}'''
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':844});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.add_init_script(STUB);pg.goto(page.as_uri());pg.wait_for_timeout(400)
    pg.screenshot(path='/tmp/splash.png')
    assert pg.is_visible('#splash') and pg.evaluate('log.length')==0;pg.wait_for_selector('#splash',state='detached',timeout=3000);print('ok   splash leaves on its own')
    def check(ok,name):
        print('ok  ' if ok else 'FAIL',name);assert ok
    def shot(n): pg.screenshot(path=f'/tmp/{n}.png')
    shot('r1');check(pg.is_visible('#todayCard'),'today card')
    pg.click('#todayUsed');check('Used today' in pg.inner_text('#todayUsed') and '1 used' in pg.inner_text('#dayBtn'),'mark used')
    pg.click('#todayUsed');check('0 used' in pg.inner_text('#dayBtn'),'undo used')
    pg.locator('#list .item').first.click();shot('r2');pg.fill('#sentence','My sentence.');pg.click('#saveSentence')
    check('My sentence.' in pg.inner_text('#sentences') and 'used 1 time' in pg.inner_text('#meta'),'sentence saved and counted')
    pg.click('#editBtn');pg.fill('#eMean','changed');pg.click('#editForm .primary');check(pg.inner_text('#meaning')=='changed','edit')
    check(pg.evaluate('window.__back()') and pg.is_visible('#home'),'back to list')
    pg.evaluate("localStorage.setItem('key','x')");pg.click('#fab');shot('r3');pg.click('#typeBtn');pg.fill('#rw0','lucid');pg.click('#save');pg.wait_for_timeout(600)
    check('clear' in pg.inner_text('#list'),'typed word gets meaning')
    pg.click('#list .item');check('Wikipedia: Lucidity' in pg.inner_text('#links') and 'Search the web' in pg.inner_text('#links'),'articles listed');pg.click('#back')
    pg.click('#nav [data-v=read]');pg.click('#write');pg.wait_for_timeout(300);check(pg.inner_text('#artText')=='A lucid day.','article')
    pg.click('#nav [data-v=history]');shot('r4');check(pg.locator('#history .item').count()==2,'history days');pg.locator('#history .item').last.click()
    check(pg.is_visible('#list'),'day opens')
    pg.click('#fab');pg.set_input_files('#gal',files=[{'name':'a.png','mimeType':'image/png','buffer':pg.screenshot()}]);pg.click('#read');pg.wait_for_timeout(500)
    check(pg.input_value('#rw0')=='candid','photo read');pg.click('#save');pg.wait_for_timeout(400)
    pg.click('#gear');pg.select_option('#theme','night');pg.click('#dailyTest');pg.wait_for_timeout(150);check(pg.inner_text('#dailyNote')=='Sent.','test notification button');shot('r5')
    pg.click('#setBack');shot('r6');pg.locator('#list .item').first.click();shot('r7');pg.click('#back')
    pg.click('#list .item >> nth=0');pg.click('#del');pg.click('#del');check(pg.is_visible('#home'),'delete')
    pg.reload();pg.wait_for_timeout(300);check(pg.evaluate("document.documentElement.dataset.theme")=='night','night kept')
    print('page errors',errs);b.close()
