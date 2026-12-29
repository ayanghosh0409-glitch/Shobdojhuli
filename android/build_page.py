# Puts the starter words into the page. page.html is the source of the app's screens.
import json
page=open('page.html').read()
seed=json.load(open('seed.json'))
assert '/*SEED*/null' in page
open('assets/index.html','w').write(page.replace('/*SEED*/null',json.dumps(seed,ensure_ascii=False).replace('<','\\u003c')))
