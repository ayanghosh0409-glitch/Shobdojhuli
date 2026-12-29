import re,json
s=open('../web/word-diary.html').read()
def sub(a,b,c=1):
    global s
    assert s.count(a)>=1,a[:50]; s=s.replace(a,b,c)
# head
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
s=s.replace(':root{--paper',':root{--paper',1)
s=re.sub(r'@media\(prefers-color-scheme:dark\).*\n:root\[data-theme=dark\].*\n','',s)
sub('<h2>Add words</h2>','<h2>Add words</h2>')
sub('</header>','</header>\n<details class="sheet" id="settings"><summary>Settings</summary><p class="soft">Photo reading and article writing use your own free Gemini key. It stays on this phone. <a href="https://aistudio.google.com/apikey">Get a key</a></p><div class="row" style="margin-top:8px"><input id="key" type="password" placeholder="Paste your Gemini API key" aria-label="Gemini API key"><input id="model" placeholder="Model (leave empty for automatic)" aria-label="Model"><button class="main" id="saveKey">Save</button></div></details>')
# script
js=s[s.index('<script type="module">'):s.index('</script>')+9]
a=js.index('/* keep unsaved review rows'); 
start=js.index("const $=i=>")
body=js[start:a]
body=body.replace("db=null,sample=null,limits=null,","")
# storage layer
body=body.replace("db.doc('words/'+w.id).delete().catch(e=>say(why(e)))","{words=words.filter(x=>x.id!==w.id);persist();render()}")
body=body.replace("try{await db.doc('words/'+w.id).update(patch);done()}catch(e){say(why(e))}","Object.assign(w,patch);persist();done()")
# references from free sources
i=body.index('async function findRefs'); j=body.index('function renderArt')
refs='''async function findRefs(w){
  busy.add(w.id);delete messages[w.id];render();
  const q=encodeURIComponent('"'+w.word+'"'),bn=w.lang==='bn',found=[];let ok=0;
  try{
    const r=await http('https://'+(bn?'bn':'en')+'.wikipedia.org/w/api.php?action=query&list=search&format=json&srlimit=3&srprop=snippet&srsearch='+q);
    if(r.status===200){ok++;for(const p of JSON.parse(r.text).query.search){
      const line=new DOMParser().parseFromString(p.snippet,'text/html').body.textContent;
      found.push({url:'https://'+(bn?'bn':'en')+'.wikipedia.org/?curid='+p.pageid,title:'Wikipedia: '+p.title,line:line.slice(0,160)+'…'});
    }}
  }catch{}
  try{
    const r=await http('https://news.google.com/rss/search?q='+q+(bn?'&hl=bn&gl=BD&ceid=BD:bn':'&hl=en-IN&gl=IN&ceid=IN:en'));
    if(r.status===200){ok++;const x=new DOMParser().parseFromString(r.text,'text/xml');
      [...x.querySelectorAll('item')].map(n=>({url:n.querySelector('link')?.textContent||'',title:n.querySelector('title')?.textContent||''}))
        .filter(n=>n.title.toLowerCase().includes(w.word.toLowerCase())).slice(0,3).forEach(n=>found.push({url:n.url,title:n.title,line:'News headline'}));
    }
  }catch{}
  const have=new Set((w.refs||[]).map(x=>x.url)),fresh=found.filter(f=>!have.has(f.url));
  if(fresh.length){w.refs=[...fresh,...(w.refs||[])].slice(0,8);persist()}
  else messages[w.id]=ok?'No new article found this time.':'Could not connect. Check your internet and try again.';
  busy.delete(w.id);render();
}

'''
body=body[:i]+refs+body[j:]
body=body.replace("if(sample&&limits?.webSearch)","")
body=body.replace("$('write').hidden=!sample;","")
body=body.replace("await db.doc('articles/'+key).set({","arts[key]=({").replace("updated:Date.now()});","updated:Date.now()});persist();")
i=body.index("const r=await sample.json('Write"); 
body=body.replace("const r=await sample.json('Write","const r=await ask('Write").replace(",{cache:false});\n    if(!r?.article)",");\n    if(!r?.article)")
body=body.replace("if(!db)return say('Saving is not available in this view.');\n","")
body=body.replace("await db.collection('words').add({word,","words.push({id:Date.now()+'-'+i,word,").replace("refs:[]});\n      r.remove();","refs:[]});\n      r.remove();").replace("day=today();closeReview();","persist();day=today();closeReview();")
body=body.replace("function show(blob){","function show(blob){")
body=body.replace("const r=await sample.json('This photo","const r=await ask('This photo").replace(",{images:photo,cache:false});",",await shrink(photo));")
body=body.replace("Allow it to use","")
why_old=body[body.index('const why=e=>'):body.index('const dayWords')]
why_new='''const why=e=>({no_key:'Add your Gemini key in Settings first.',bad_key:'The Gemini key was not accepted. Check it in Settings.',rate_limited:'The free limit is used up for now. Try again later.',offline:'Could not connect. Check your internet.',invalid_json:'The answer came back garbled. Try again.'}[e&&e.code]||'That did not work. Please try again.');
'''
body=body.replace(why_old,why_new)
seed=json.load(open('seed.json'))
pre='''
const SEED='''+json.dumps(seed,ensure_ascii=False).replace('<','\\u003c')+''';
const waiting={};let seq=0;
window.__reply=(id,status,text)=>{waiting[id]?.({status,text});delete waiting[id]};
const http=(url,key='',body='')=>new Promise(res=>{waiting[++seq]=res;Native.http(seq,url,key,body)});
async function ask(prompt,image){
  const key=localStorage.getItem('key');if(!key){$('settings').open=true;throw{code:'no_key'}}
  const parts=[{text:prompt}];if(image)parts.unshift({inline_data:{mime_type:'image/jpeg',data:image}});
  const body=JSON.stringify({contents:[{parts}],generationConfig:{responseMimeType:'application/json'}});
  const own=localStorage.getItem('model');let last={code:'upstream'};
  for(const m of own?[own]:['gemini-3.1-flash-lite','gemini-2.5-flash','gemini-2.5-flash-lite']){
    const r=await http('https://generativelanguage.googleapis.com/v1beta/models/'+encodeURIComponent(m)+':generateContent',key,body);
    if(r.status===200){try{const t=JSON.parse(r.text).candidates[0].content.parts.filter(p=>!p.thought).map(p=>p.text||'').join('');return JSON.parse(t.replace(/^```(json)?|```$/g,'').trim())}catch{throw{code:'invalid_json'}}}
    if(r.status===0)throw{code:'offline'};
    if(r.status===401||r.status===403||(r.status===400&&r.text.includes('API_KEY')))throw{code:'bad_key'};
    last={code:r.status===429?'rate_limited':'upstream'};
  }
  throw last;
}
async function shrink(blob){
  const img=await createImageBitmap(blob),k=Math.min(1,1600/Math.max(img.width,img.height));
  const c=el('canvas',{width:img.width*k,height:img.height*k});c.getContext('2d').drawImage(img,0,0,c.width,c.height);
  return c.toDataURL('image/jpeg',.85).split(',')[1];
}
const persist=()=>{try{localStorage.setItem('diary',JSON.stringify({words,arts}))}catch{say('This phone could not save. Free some space and try again.')}};
'''
post='''
$('key').value=localStorage.getItem('key')||'';$('model').value=localStorage.getItem('model')||'';
$('saveKey').onclick=()=>{localStorage.setItem('key',$('key').value.trim());localStorage.setItem('model',$('model').value.trim());$('settings').open=false;say('')};
let stored=null;try{stored=JSON.parse(localStorage.getItem('diary'))}catch{}
({words,arts}=stored||SEED);loaded=true;render();
'''
body=body.replace("function say(m)",pre+"\nfunction say(m)",1)
s=s.replace(js,'<script>\n(()=>{\n'+body+post+'})();\n</script>')
s=s.replace('#preview{','summary{cursor:pointer;font-weight:600;color:var(--accent)}#settings input{flex:1 1 100%}#preview{')
exec(open('history.py').read())
exec(open('layout.py').read())
exec(open('brand_page.py').read())
exec(open('meaning.py').read())
exec(open('daily.py').read())
assert not re.search(r'\bdb\.|sample|claude\.',s), re.findall(r'.{30}(?:\bdb\.|sample|claude\.).{30}',s)
open('assets/index.html','w').write(s)
