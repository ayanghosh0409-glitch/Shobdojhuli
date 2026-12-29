exec(open('brand.py').read())
rep('<title>Word diary</title>','<title>Shobdojhuli</title>')
a=s.index('<header>'); b=s.index('</header>')
s=s[:a]+'<header><button id="menuBtn" aria-label="Open menu">☰</button><div class="brand">'+mark()+'<div><h1>Shobdojhuli</h1><p class="bn" lang="bn">শব্দঝুলি</p></div></div><p class="soft">Collect words. Make them yours.</p>'+s[b:]
rep('--accent:#1f4e9c','--accent:#1d3461')
rep('--margin:#c2413b','--margin:#d9542f')
rep('--mark:#ffe58a','--mark:#ffe1a8')
rep('#preview{','.brand{display:flex;gap:10px;align-items:center}#logo{width:52px;height:52px;flex:none}.bn{font:400 1rem var(--display);color:var(--margin);line-height:1.2}.brand h1{font-size:1.7rem}header>.soft{margin-top:8px}\n#preview{')
