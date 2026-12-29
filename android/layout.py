# settings in the menu; words and article as two tabs
a=s.index('<details class="sheet" id="settings">'); b=s.index('</details>',a)+len('</details>')
box=s[a:b].replace('class="sheet" ',''); s=s[:a]+s[b:]
rep('aria-label="Open history"','aria-label="Open menu"')
rep('<dialog id="menu" aria-label="History">','<dialog id="menu" aria-label="Menu">')
rep('<h2>History</h2><button class="link" id="closeMenu">Close</button></div>','<h2>Menu</h2><button class="link" id="closeMenu">Close</button></div>\n<h3>History</h3>')
rep('<div id="history"></div>\n</dialog>','<div id="history"></div>\n<hr>'+box+'\n</dialog>')
a=s.index('<div class="row" id="tabs"'); b=s.index('</div>',a)+len('</div>')
tabs=s[a:b].replace(' style="margin-bottom:10px"',''); s=s[:a]+s[b:]
rep('<section class="sheet">\n\n<ol id="list">',tabs+'\n<div id="views"><button data-v="words">Words</button><button data-v="article">Article</button></div>\n<section class="sheet" id="wordBox">\n<ol id="list">')
rep('#preview{','''#views{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid var(--rule)}#views button{border:0;border-radius:0;border-bottom:3px solid transparent;color:var(--soft)}
#views button[aria-pressed=true]{color:var(--accent);border-bottom-color:var(--accent)}hr{border:0;border-top:1px solid var(--rule);margin:20px 0 12px}
#preview{''')
rep("editing=null,loaded=false;","editing=null,loaded=false,view='words';")
rep("$('artBox').hidden=!ws.length;","""$('artBox').hidden=!ws.length||view!=='article';$('wordBox').hidden=view==='article'&&ws.length>0;
  for(const b of $('views').children)b.setAttribute('aria-pressed',b.dataset.v===view);""")
rep("$('settings').open=true;throw","openMenu();$('settings').open=true;$('settings').scrollIntoView();throw")
rep("$('settings').open=false;say('')","$('settings').open=false;$('menu').close();say('')")
rep("$('recent').onclick=","for(const b of $('views').children)b.onclick=()=>{view=b.dataset.v;render()};\n$('recent').onclick=")
