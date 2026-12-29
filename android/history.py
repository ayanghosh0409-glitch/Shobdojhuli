# history menu: patches the page text held in `s` by build_page.py
def rep(a,b):
    global s
    assert a in s,a[:60]; s=s.replace(a,b,1)
rep('<header><h1>','<header><button id="menuBtn" aria-label="Open history">☰</button><h1>')
rep('<div id="days" aria-label="Days"></div>','''<div id="days" aria-label="Recent days"></div>
<div id="older" class="row" hidden><strong id="olderText"></strong><button class="link" id="recent">Back to recent days</button></div>''')
rep('</main>','''</main>
<dialog id="menu" aria-label="History">
<div class="row" style="justify-content:space-between"><h2>History</h2><button class="link" id="closeMenu">Close</button></div>
<label for="pick">Pick a day</label><input type="date" id="pick"><p id="pickNote" class="soft" role="status"></p>
<div id="history"></div>
</dialog>''')
rep('#preview{','''header{position:relative;padding-right:52px}#menuBtn{position:absolute;right:0;top:0;font-size:1.3rem;line-height:1;padding:8px 12px}
dialog{margin:0 0 0 auto;height:100%;max-height:100%;width:min(320px,88vw);border:0;padding:16px;background:var(--sheet);color:var(--ink);overflow-y:auto}
dialog::backdrop{background:#0007}#history h3{font:600 .9rem var(--body);color:var(--soft);margin:14px 0 4px}
#history button{display:block;width:100%;text-align:left;margin-top:6px}
#preview{''')
rep("$('days').replaceChildren(...days.map(","""const latest=days.slice(0,3),old=days.length>0&&!latest.includes(day);
  $('older').hidden=!old;$('olderText').textContent=old?'Showing '+nice(day):'';
  $('days').replaceChildren(...latest.map(""")
rep("function row(w){","""function goDay(d){day=d;editing=null;$('menu').close();render();scrollTo(0,0)}
function openMenu(){
  const days=[...new Set(words.map(w=>w.date))].sort().reverse(),box=$('history');let month='';
  box.replaceChildren();$('pickNote').textContent='';$('pick').value='';
  $('pick').min=days[days.length-1]||today();$('pick').max=today();
  for(const d of days){
    const m=new Date(d+'T12:00').toLocaleDateString('en-GB',{month:'long',year:'numeric'});
    if(m!==month){month=m;box.append(el('h3',{textContent:m}))}
    const ws=words.filter(w=>w.date===d),bn=ws.filter(w=>w.lang==='bn').length,en=ws.length-bn;
    box.append(el('button',{textContent:nice(d)+' · '+[bn&&bn+' বাংলা',en&&en+' English'].filter(Boolean).join(', '),onclick:()=>goDay(d)}));
  }
  $('menu').showModal();
}
$('menuBtn').onclick=openMenu;
$('closeMenu').onclick=()=>$('menu').close();
$('menu').onclick=e=>{if(e.target===$('menu')&&e.offsetX<0)$('menu').close()};
$('pick').onchange=()=>{const d=$('pick').value;if(!d)return;if(words.some(w=>w.date===d))goDay(d);else $('pickNote').textContent='No words saved on '+nice(d)+'.'};
$('recent').onclick=()=>goDay([...new Set(words.map(w=>w.date))].sort().pop()||today());
window.__back=()=>{if(!$('menu').open)return false;$('menu').close();return true};

function row(w){""")
rep('#preview{','''#days{display:grid;grid-template-columns:repeat(3,1fr);overflow:visible}#days button{white-space:normal;padding:6px 4px;font-size:.85rem}
#preview{''')
rep("'One short piece using all '+ws.length+' words of this day.'","(ws.length===1?'One short piece using this word.':'One short piece using all '+ws.length+' words of this day.')")
