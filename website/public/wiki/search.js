// The wiki's search box: our own script, no outside services. Reads wiki/data/search.json.
(function(){
  var box=document.getElementById('wiki-q'), list=document.getElementById('wiki-results'), data=null;
  if(!box)return;
  function load(cb){ if(data)return cb(); var x=new XMLHttpRequest(); x.open('GET','wiki/data/search.json');
    x.onload=function(){ try{data=JSON.parse(x.responseText);}catch(e){data=[];} cb(); }; x.send(); }
  function show(q){ q=q.trim().toLowerCase(); list.innerHTML=''; if(!q)return;
    var words=q.split(/\s+/), hits=[];
    data.forEach(function(d){ var hay=(d.t+' '+d.k+' '+d.w).toLowerCase(), ok=words.every(function(w){return hay.indexOf(w)>=0;});
      if(ok)hits.push([d.t.toLowerCase().indexOf(q)===0?0:d.t.toLowerCase().indexOf(q)>=0?1:2,d]); });
    hits.sort(function(a,b){return a[0]-b[0]||a[1].t.localeCompare(b[1].t);});
    hits.slice(0,25).forEach(function(h){ var li=document.createElement('li'), a=document.createElement('a');
      a.href=h[1].u; a.textContent=h[1].t; li.appendChild(a); var s=document.createElement('span'); s.className='k';
      s.textContent=' '+h[1].k; li.appendChild(s); list.appendChild(li); });
    if(!hits.length){ var li=document.createElement('li'); li.textContent='Nothing found.'; list.appendChild(li); } }
  box.addEventListener('input',function(){ load(function(){show(box.value);}); });
  document.getElementById('wiki-form').addEventListener('submit',function(ev){ ev.preventDefault();
    load(function(){ show(box.value); var a=list.querySelector('a'); if(a&&list.children.length===1)location.href=a.href; }); });
  var m=location.search.match(/[?&]q=([^&]*)/); if(m){ box.value=decodeURIComponent(m[1].replace(/\+/g,' ')); load(function(){show(box.value);}); }
})();

// "Ask the Arbiter" (roadmap AI1): a box under the search on every page. The answers come from POST api/ask
// (tools/login_server.py + tools/ask_arbiter.py). Without that service or an AI key, the box says the Arbiter rests.
(function(){
  var after=document.getElementById('wiki-results');
  if(!after||document.getElementById('ask-arbiter'))return;
  var REST='The Arbiter is resting. The wiki\'s pages still hold every record: try the search box above.';
  var ERR='The Arbiter cannot be reached just now. Try again in a little while.';
  var box=document.createElement('div'); box.id='ask-arbiter'; box.className='ask-box';
  box.innerHTML='<div class="ask-title">Ask the Arbiter</div><form class="ask-form"><input id="ask-q" type="text" maxlength="300" '+
    'placeholder="Ask about a monster, an item, a quest..." autocomplete="off"><button class="btn small" type="submit">Ask</button></form>'+
    '<div class="ask-answer" aria-live="polite"></div>';
  after.parentNode.insertBefore(box, after.nextSibling);
  var q=box.querySelector('input'), btn=box.querySelector('button'), out=box.querySelector('.ask-answer');
  function say(text, links){ out.textContent=''; var p=document.createElement('p'); p.textContent=text; out.appendChild(p);
    var ok=(links||[]).filter(function(l){ return l&&/^wiki\/[a-z0-9_-]+\.html$/.test(l.url); });
    if(!ok.length)return;
    var d=document.createElement('div'); d.className='ask-links'; d.appendChild(document.createTextNode('From the wiki: '));
    ok.forEach(function(l,i){ if(i)d.appendChild(document.createTextNode(', ')); var a=document.createElement('a');
      a.href=l.url; a.textContent=l.title; d.appendChild(a); });
    out.appendChild(d); }
  function rest(msg){ q.disabled=true; btn.disabled=true; box.className='ask-box resting'; say(msg||REST); }
  var x=new XMLHttpRequest(); x.open('GET','api/ask');
  x.onload=function(){ try{ var s=JSON.parse(x.responseText); if(s.online!==true)rest(s.message); else if(s.max_question_chars)q.maxLength=s.max_question_chars; }catch(e){ rest(); } };
  x.onerror=function(){ rest(); }; x.send();
  box.querySelector('form').addEventListener('submit',function(ev){ ev.preventDefault(); var text=q.value.trim(); if(!text||btn.disabled)return;
    btn.disabled=true; say('The Arbiter reads the ledger...');
    var y=new XMLHttpRequest(); y.open('POST','api/ask'); y.setRequestHeader('Content-Type','application/json');
    y.onload=function(){ btn.disabled=false; try{ var r=JSON.parse(y.responseText); if(r.status==='offline')rest(r.answer); else say(r.answer, r.links); }catch(e){ say(ERR); } };
    y.onerror=function(){ btn.disabled=false; say(ERR); };
    y.send(JSON.stringify({question:text, who:who()})); });
  // this browser's own random id: friends behind one address each get their own daily count (tools/ask_arbiter.py)
  function who(){ try{ var w=localStorage.getItem('arbiter-who'); if(!w||!/^[A-Za-z0-9]{16,40}$/.test(w)){
    w=''; var c='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';
    for(var i=0;i<24;i++){ w+=c.charAt(Math.floor(Math.random()*c.length)); } localStorage.setItem('arbiter-who',w); }
    return w; }catch(e){ return ''; } }
})();
