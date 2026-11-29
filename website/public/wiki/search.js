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
