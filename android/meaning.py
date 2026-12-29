# look up missing meanings
rep("placeholder:'Meaning (optional)'","placeholder:'Meaning (empty = look it up)'")
rep("""For meaning, use the noted meaning, or give a short one in the word\\'s own language. Never invent words; if a word is hard to read, give your best reading and start its meaning with "(check spelling) ". Reply with only a JSON array of {"word":"","meaning":""}.""",
    """For meaning, copy the noted meaning; if none is written, leave it empty. Never invent words; if a word is hard to read, give your best reading and set unsure to true. Reply with only a JSON array of {"word":"","meaning":"","unsure":false}.""")
rep("r.forEach(x=>x?.word&&addRow(String(x.word),String(x.meaning||'')));","r.forEach(x=>{if(x?.word){addRow(String(x.word),String(x.meaning||''));if(x.unsure)$('revRows').lastChild.dataset.unsure='1'}});")
rep("let i=0;","let i=0;const added=[];")
rep("words.push({id:Date.now()+'-'+i,word,meaning:b.value.trim(),lang:langOf(word),date:today(),created:Date.now()+i++,refs:[]});",
    "{const w={id:Date.now()+'-'+i,word,meaning:b.value.trim(),lang:langOf(word),date:today(),created:Date.now()+i++,refs:[]};if(r.dataset.unsure)w.note='Hard to read in the photo. Check the spelling.';words.push(w);added.push(w)}")
rep("persist();day=today();closeReview();render();","persist();day=today();closeReview();render();fillMeanings(added);")
rep("textContent:w.meaning||'No meaning yet'}));","textContent:w.meaning||(busy.has('m'+w.id)?'Looking up the meaning…':'No meaning yet')}));\n  if(w.auto)li.append(el('div',{className:'soft',textContent:'Meaning suggested by AI. Please check it.'}));")
rep("const acts=el('div',{className:'row'});","const acts=el('div',{className:'row'});\n  if(!w.meaning&&!busy.has('m'+w.id))acts.append(el('button',{className:'link',textContent:'Find meaning',onclick:()=>fillMeanings([w])}));")
rep("const patch={word,meaning:b.value.trim(),lang:langOf(word),note:''};","const patch={word,meaning:b.value.trim(),lang:langOf(word),note:'',auto:false};")
rep("Object.assign(w,patch);persist();done()","Object.assign(w,patch);persist();done();fillMeanings([w])")
rep("function row(w){","""async function fillMeanings(items){
  const need=items.filter(w=>!w.meaning&&!busy.has('m'+w.id));if(!need.length)return;
  need.forEach(w=>delete messages[w.id]);
  if(!localStorage.getItem('key')){need.forEach(w=>messages[w.id]='To get the meaning, add your Gemini key in the ☰ menu.');return render()}
  need.forEach(w=>busy.add('m'+w.id));render();
  try{
    const r=await ask('Give a short dictionary meaning for each word or phrase below. Explain Bengali words in Bengali and English words in English. If you do not recognise one, or it looks misspelled, return an empty meaning for it; do not guess. Reply with only a JSON array of {"word":"","meaning":""} in the same order.\\n\\n'+need.map(w=>w.word).join('\\n'));
    need.forEach((w,n)=>{
      const m=String((r.find?.(x=>x?.word===w.word)||r[n])?.meaning||'').trim();
      if(!words.includes(w)||w.meaning)return;
      if(m){w.meaning=m;w.auto=true;if(w.note?.startsWith('Meaning not settled'))w.note=''}
      else messages[w.id]='No meaning found. Check the spelling, then tap Edit.';
    });
    persist();
  }catch(e){need.forEach(w=>messages[w.id]=why(e))}
  need.forEach(w=>busy.delete('m'+w.id));render();
}
function row(w){""")
