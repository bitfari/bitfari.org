(function(){
  // Screen grid illustration
  var levels=['var(--l0)','var(--l1)','var(--l2)','var(--l3)','var(--l4)'];
  var cells=document.getElementById('cells'), s=7, cols=44;
  if(cells) for(var i=0;i<308;i++){
    s=(s*9301+49297)%233280;
    var v=(s/233280)*0.75+((i%cols)/cols)*0.45;
    var l=v<.35?0:v<.55?1:v<.75?2:v<.92?3:4;
    var el=document.createElement('span'); el.style.background=levels[l]; cells.appendChild(el);
  }

  // Audience tabs
  var data={
    advertisers:[
      ['01','Reach wider, go global','Real value, bold impact, a global market — all while spending pennies on the dollar.'],
      ['02','Ads tailored to people','Ads are built programmatically and tailored to each viewer’s profile, preferences, priorities and goals.'],
      ['03','Campaigns in minutes','Discover reach and foot traffic, then launch a programmatic campaign without the agency overhead.']],
    operators:[
      ['01','Set up a screen, earn today','Any screen, any OS, any location. Small businesses and people anywhere can join the network.'],
      ['02','Audited, then credited','Auditors inspect public locations and photograph ads for advertisers — you’re credited right away.'],
      ['03','Runs behind the scenes','Setup takes minutes. After that the network schedules and settles ads for you.']],
    community:[
      ['01','Evaluate ads, make money','Comment on ads, send feedback to advertisers and audit digital billboards to earn on the side.'],
      ['02','Connect anywhere','Even abroad, build an on-the-fly social network of like-minded people.'],
      ['03','Free message boards','Connect your building, office or school with a digital board the whole community can use.']]
  };
  var cardsEl=document.getElementById('cards'), tabs=document.querySelectorAll('.tab');
  function render(id){
    cardsEl.innerHTML='';
    data[id].forEach(function(c){
      var d=document.createElement('div'); d.className='card';
      var n=document.createElement('div'); n.className='num'; n.textContent=c[0];
      var h=document.createElement('h3'); h.textContent=c[1];
      var p=document.createElement('p'); p.textContent=c[2];
      d.append(n,h,p); cardsEl.appendChild(d);
    });
    tabs.forEach(function(t){t.setAttribute('aria-selected',t.dataset.tab===id?'true':'false')});
  }
  tabs.forEach(function(t){t.addEventListener('click',function(){render(t.dataset.tab)})});
  if(cardsEl) render('advertisers');

  // Dropdown menus
  var items=document.querySelectorAll('.menu > li');
  items.forEach(function(li){
    var b=li.querySelector('button');
    b.addEventListener('click',function(e){
      e.stopPropagation();
      var open=!li.classList.contains('open');
      items.forEach(function(o){o.classList.remove('open');o.querySelector('button').setAttribute('aria-expanded','false')});
      if(open){li.classList.add('open');b.setAttribute('aria-expanded','true')}
    });
  });
  document.addEventListener('click',function(){items.forEach(function(o){o.classList.remove('open');o.querySelector('button').setAttribute('aria-expanded','false')})});

  // Mobile menu
  var nav=document.getElementById('nav'), burger=document.getElementById('burger');
  burger.addEventListener('click',function(e){
    e.stopPropagation();
    var open=nav.classList.toggle('menu-open');
    burger.setAttribute('aria-expanded',open?'true':'false');
  });

  // Theme toggle
  var root=document.documentElement, tbtn=document.getElementById('themeToggle');
  function syncToggle(){
    var light=root.getAttribute('data-theme')==='light';
    var label=light?'Switch to dark mode':'Switch to light mode';
    tbtn.setAttribute('aria-label',label);tbtn.title=label;
    var m=document.querySelector('meta[name="theme-color"]'); if(m) m.content=light?'#f6f9fb':'#071019';
  }
  tbtn.addEventListener('click',function(){
    var next=root.getAttribute('data-theme')==='light'?'dark':'light';
    if(!window.matchMedia('(prefers-reduced-motion: reduce)').matches){
      root.classList.add('theming'); setTimeout(function(){root.classList.remove('theming')},400);
    }
    root.setAttribute('data-theme',next);
    try{sessionStorage.setItem('bitfari-theme',next);}catch(e){}
    syncToggle();
    document.dispatchEvent(new CustomEvent('themechange',{detail:next}));
  });
  syncToggle();

  // Site search (client-side, over assets/js/search-index.js)
  var q=document.getElementById('q'), box=document.getElementById('searchResults');
  var ROOT=document.documentElement.getAttribute('data-root')||'';
  function norm(t){return (t||'').toLowerCase();}
  function runSearch(){
    var term=norm(q.value.trim());
    box.innerHTML='';
    if(!term||!window.BITFARI_SEARCH){box.hidden=true;return;}
    var words=term.split(/\s+/);
    var hits=window.BITFARI_SEARCH.map(function(p){
      var ti=norm(p.t), tx=norm(p.x), score=0;
      for(var k=0;k<words.length;k++){
        var w=words[k]; if(ti.indexOf(w)<0&&tx.indexOf(w)<0) return null;
        score+=(ti.indexOf(w)>=0?10:0)+(tx.split(w).length-1);
      }
      return {p:p,score:score};
    }).filter(Boolean).sort(function(a,b){return b.score-a.score}).slice(0,7);
    if(!hits.length){var e=document.createElement('div');e.className='sr-empty';e.textContent='No pages match “'+q.value.trim()+'”';box.appendChild(e);}
    hits.forEach(function(h){
      var a=document.createElement('a');a.href=ROOT+h.p.u;
      var t=document.createElement('strong');t.textContent=h.p.t;
      var sub=document.createElement('span');sub.textContent=h.p.s;
      a.append(t,sub);box.appendChild(a);
    });
    box.hidden=false;
  }
  if(q&&box){
    q.addEventListener('input',runSearch);
    q.addEventListener('focus',runSearch);
    q.addEventListener('keydown',function(e){
      if(e.key==='Escape'){q.value='';box.hidden=true;q.blur();}
      if(e.key==='Enter'){var f=box.querySelector('a');if(f){window.location.href=f.href;}}
    });
    document.addEventListener('click',function(e){if(!e.target.closest('.search'))box.hidden=true;});
    document.addEventListener('keydown',function(e){
      if(e.key==='/'&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName)&&getComputedStyle(q.parentNode).display!=='none'){e.preventDefault();q.focus()}
    });
  }
})();
