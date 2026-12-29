# daily word notification: settings in the menu, words copied to the app, open a word from a notification
rep('<details id="settings">' if '<details id="settings">' in s else '<details  id="settings">',
    '''<section id="daily" hidden><h3>Daily word</h3><label><input type="checkbox" id="dailyOn"> Notify me once a day</label>
<div class="row"><label for="dailyAt">Time</label><input type="time" id="dailyAt" value="09:00"><button class="link" id="dailyTest">Send a test now</button></div><p id="dailyNote" class="soft" role="status"></p></section>
'''+('<details id="settings">' if '<details id="settings">' in s else '<details  id="settings">'))
rep("localStorage.setItem('diary',JSON.stringify({words,arts}))","localStorage.setItem('diary',JSON.stringify({words,arts}));Native.sync?.(JSON.stringify(words))")
rep('#preview{','#daily label{display:block}#daily input[type=checkbox]{width:auto;margin:0 8px 0 0}#daily input[type=time]{flex:1;min-width:10.5em}#preview{')
rep("function row(w){","""function dailyShow(){
  if(!Native.daily)return;const d=JSON.parse(Native.daily()),two=n=>String(n).padStart(2,'0');
  $('daily').hidden=false;$('dailyOn').checked=d.on;$('dailyAt').value=two(d.hour)+':'+two(d.minute);
  $('dailyNote').textContent=d.on&&!d.allowed?'Notifications are blocked. Allow them in your phone settings.':d.on?'It may arrive a few minutes late.':'';
}
function dailySave(){const [h,m]=($('dailyAt').value||'09:00').split(':').map(Number);Native.setDaily($('dailyOn').checked,h,m);dailyShow()}
function openWord(){
  const id=Native.opened?.(),w=words.find(x=>x.id===id);if(!w)return;
  day=w.date;lang=w.lang;view='words';editing=null;$('menu').close();render();
  document.querySelector('[data-id="'+CSS.escape(w.id)+'"]')?.scrollIntoView();
}
window.__daily=dailyShow;window.__open=openWord;window.__tested=t=>{$('dailyNote').textContent=t};

function row(w){""")
rep("const li=el('li',{},","const li=el('li',{},") 
rep("const acts=el('div',{className:'row'});","li.dataset.id=w.id;\n  const acts=el('div',{className:'row'});")
rep("persist();day=today();closeReview();render();fillMeanings(added);",
    "persist();day=today();closeReview();render();fillMeanings(added);(async()=>{for(const w of added)await findRefs(w)})();")
rep("({words,arts}=stored||SEED);loaded=true;render();","""({words,arts}=stored||SEED);loaded=true;render();
$('dailyOn').onchange=dailySave;$('dailyAt').onchange=dailySave;
$('dailyTest').onclick=()=>{$('dailyNote').textContent='Sending…';Native.testDaily()};
Native.sync?.(JSON.stringify(words));dailyShow();openWord();""")
