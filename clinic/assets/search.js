/* Sight Savers Optics · P2 · smart search: index (assets/search-index.json), fuzzy matching, live dropdown and search.html results. */
(function(){
'use strict';
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>Array.from(r.querySelectorAll(s));
const AR=document.documentElement.lang==='ar';
const V=(document.currentScript&&(document.currentScript.src.split('v=')[1]||''))||'';
const esc=s=>String(s==null?'':s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const T=AR?{sug:'اقتراحات',prod:'المنتجات',brand:'الماركات',care:'الخدمات',store:'الفروع',faq:'مساعدة',all:'عرض كل النتائج',pop:'عمليات بحث شائعة',recent:'شوهدت مؤخراً',popd:'',none:'لا توجد نتائج مطابقة.',book:'احجز',res:'نتيجة'}
  :{sug:'Suggestions',prod:'Products',brand:'Brands',care:'Services',store:'Stores',faq:'Help',all:'See all results',pop:'Popular searches',recent:'Recently viewed',popd:'',none:'No matches.',book:'Book',res:'results'};

/* ---------- normalising + matching ---------- */
const norm=s=>String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
  .replace(/[\u064B-\u065F\u0670\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي')
  .replace(/[^\p{L}\p{N}+]+/gu,' ').trim();
const arVar=t=>(/^ال[\u0621-\u064A]{2,}/.test(t)?[t,t.slice(2)]:[t]);
const toks=s=>{const o=[];norm(s).split(' ').filter(Boolean).forEach(t=>arVar(t).forEach(x=>o.push(x)));return o;};
const STOP=new Set(['for','the','a','an','and','of','to','in','my','me','near','with','lens','lenses','store','shop','buy','عدسات','في','من']);
const SYN={astig:['toric'],astigmatism:['toric'],cyl:['toric'],cylinder:['toric'],dailies:['daily'],daily:['dailies'],oneday:['daily'],'1day':['daily'],
  fortnightly:['weekly'],biweekly:['weekly'],color:['coloured'],colored:['coloured'],colour:['coloured'],contacts:['contact'],specs:['glasses'],spectacles:['glasses'],
  kc:['keratoconus'],shortsighted:['myopia'],nearsighted:['myopia'],amblyopia:['lazy'],orthok:['ortho'],licence:['license'],license:['licence'],drop:['drops'],
  solutions:['solution'],kids:['children'],kid:['child'],child:['children'],blurred:['blurry'],blur:['blurry'],
  'يوميه':['daily'],'شهريه':['monthly'],'ملونه':['coloured'],'نظارات':['glasses'],'محلول':['solution'],'قطره':['drops'],'كرامه':['karama'],'برجمان':['burjuman']};
const MED=['keratoconus','cornea','corneal','scleral','myopia','shortsighted','blurry','lazy','amblyopia','halos','ghosting','glare','vision','reading','bioptic','ortho',
  'قرنيه','مخروطيه','قصر','ضعف','كسل'];
// Damerau-Levenshtein (optimal string alignment) with a cut-off
function dl(a,b,lim){if(Math.abs(a.length-b.length)>lim)return lim+1;const m=a.length,n=b.length;let d=[];for(let i=0;i<=m;i++){d[i]=[i];}for(let j=0;j<=n;j++)d[0][j]=j;
  for(let i=1;i<=m;i++){let rowMin=1e9;for(let j=1;j<=n;j++){const c=a[i-1]===b[j-1]?0:1;let v=Math.min(d[i-1][j]+1,d[i][j-1]+1,d[i-1][j-1]+c);
    if(i>1&&j>1&&a[i-1]===b[j-2]&&a[i-2]===b[j-1])v=Math.min(v,d[i-2][j-2]+1);d[i][j]=v;if(v<rowMin)rowMin=v;}if(rowMin>lim)return lim+1;}return d[m][n];}
function tokScore(q,list){let best=0;const lim=q.length>=8?2:(q.length>=4?1:0);
  for(const t of list){if(t===q)return 1;
    if(q.length>=2&&t.startsWith(q)){best=Math.max(best,.86-Math.min(.12,(t.length-q.length)*.01));continue;}
    if(lim){const d=Math.min(dl(q,t,lim),t.length>q.length?dl(q,t.slice(0,q.length),lim):9);if(d<=lim)best=Math.max(best,d===1?.66:.5);}}
  return best;}
const variants=q=>[[q,1]].concat((SYN[q]||[]).map(s=>[s,.92]));
let IDX=null,loading=null;
function prep(d){d._t=toks(d.title+' '+(d.t_ar||''));d._b=toks(d.brand||'');d._a=toks((d.aliases||[]).join(' '));d._y=toks((d.body||'')+' '+(d.b_ar||''));d._n=norm(AR&&d.t_ar?d.t_ar:d.title);return d;}
const ROOT=(document.documentElement.getAttribute('data-root')||'');
// page links in the index are relative to the language root; pages in a subfolder (stores/) need ../ in front
const UP=AR?ROOT.replace(/^\.\.\//,''):ROOT;
const tt=d=>AR&&d.t_ar?d.t_ar.replace(/([A-Za-z])-([A-Za-z])/g,'$1\u2011$2'):d.title, bb=d=>AR&&d.b_ar?d.b_ar:(d.body||''), im=d=>d.image?ROOT+d.image:'';
function load(){if(IDX)return Promise.resolve(IDX);if(loading)return loading;
  loading=fetch((document.documentElement.getAttribute('data-root')||'./').replace(/\/?$/, '/')+'assets/search-index.json'+(V?'?v='+V:'')).then(r=>r.json()).then(j=>{j.docs.forEach(prep);j._s=j.suggest.map(s=>({s,_t:toks(s)}));IDX=j;return j;});return loading;}
function scoreDoc(d,qt){let total=0,matched=0,need=0;
  for(const q of qt){const stop=STOP.has(q);if(!stop)need++;let best=0;
    for(const [v,w] of variants(q)){best=Math.max(best,w*Math.max(4*tokScore(v,d._t),3*tokScore(v,d._b),2.5*tokScore(v,d._a),1*tokScore(v,d._y)));}
    if(best>0){total+=best;if(!stop)matched++;}}
  return {total,matched,need};}
function medIntent(qt){return qt.some(q=>q.length>=4&&MED.some(m=>m.startsWith(q)||(q.length>=5&&dl(q,m.slice(0,q.length),1)<=1)||m===q));}
function search(q){
  const qt=toks(q);if(!qt.length||!IDX)return {qt,res:[],med:false};
  let res=[];
  for(const d of IDX.docs){const s=scoreDoc(d,qt);if(s.total>0&&s.matched>=s.need)res.push({d,s:s.total});}
  // no doc has every term: keep only the docs matching the most terms, so one weak term alone never wins
  if(!res.length){let best=1;const part=[];for(const d of IDX.docs){const s=scoreDoc(d,qt);if(s.matched>=1){part.push({d,s:s.total*.4,m:s.matched});if(s.matched>best)best=s.matched;}}
    res=part.filter(r=>r.m===best);}
  const nq=norm(q);
  res.forEach(r=>{if(r.d._n.startsWith(nq))r.s+=2;r.s*=1+.08*(r.d.pop||0);});
  const med=medIntent(qt);
  res.sort((a,b)=>(med?((b.d.type==='clinic')-(a.d.type==='clinic')):0)||b.s-a.s);
  return {qt,res,med};
}
function suggest(qt,n=3){if(!IDX||!qt.length)return [];return IDX._s.map(x=>{let ok=0,sc=0;for(const q of qt){let b=0;for(const [v,w] of variants(q))b=Math.max(b,w*tokScore(v,x._t));if(b>0){ok++;sc+=b;}}return {s:x.s,ok,sc};})
  .filter(x=>x.ok===qt.length).sort((a,b)=>b.sc-a.sc).slice(0,n).map(x=>x.s);}
window.SSOsearch={load,search,suggest,norm,dl};

/* ---------- live dropdown (combobox + listbox): header search and the home-page search ---------- */
const KIND=AR?{clinic:'العناية بالبصر',service:'الخدمات',store:'الفروع',brand:'العلامات',faq:'مساعدة'}:{clinic:'Vision care',service:'Services',store:'Stores',brand:'Brands',faq:'Help'};
const MAXR=7;
/* result counts for the live regions: correct EN singular/plural and Arabic plural forms */
const AR_PR=AR&&window.Intl&&Intl.PluralRules?new Intl.PluralRules('ar'):null;
function nRes(n){if(!AR)return n+(n===1?' result':' results');const f=AR_PR?AR_PR.select(n):(n===0?'zero':n===1?'one':n===2?'two':n%100>=3&&n%100<=10?'few':'many');
  return {zero:'لا توجد نتائج',one:'نتيجة واحدة',two:'نتيجتان',few:n+' نتائج'}[f]||n+' نتيجة';}
function showing(k,n){return k<n?(AR?`عرض ${k} من ${n<=10?n+' نتائج':n+' نتيجة'}`:`Showing ${k} of ${n} results`):nRes(n);}
window.SSOsearch_count={nRes,showing};
function rowHtml(d){return `<span class="sdd-thumb"><img src="${esc(im(d))}" alt="" loading="lazy" decoding="async" width="56" height="56"></span>`+
  `<span class="sdd-main"><span class="sdd-t">${esc(tt(d))}</span><span class="sdd-s">${esc(bb(d))}</span></span><span class="sdd-k">${esc(KIND[d.type]||'')}</span>`;}
function listFor(q){
  if(!q.trim()){const docs=(IDX.popular||[]).map(t=>IDX.docs.find(d=>d.title===t)).filter(Boolean);return {head:T.pop,docs,total:0,empty:false};}
  const {res}=search(q);const seen=new Set(),all=[];
  for(const r of res){const k=r.d.url+'|'+tt(r.d);if(seen.has(k))continue;seen.add(k);all.push(r.d);}
  return {head:'',docs:all.slice(0,MAXR),total:all.length,empty:!all.length};
}
function makeDropdown(qi,box,st,onEscape){
  let act=-1,tmr;
  const items=()=>Array.from(box.querySelectorAll('.sdd-opt'));
  function render(){
    const q=qi.value,qt=q.trim();const {head,docs,total,empty}=listFor(q);let html='';const pfx=box.id+'-o';
    if(head)html+=`<p class="sdd-gh mono" role="presentation">${esc(head)}</p>`;
    docs.forEach((d,i)=>{html+=`<a class="sdd-opt" role="option" id="${pfx}${i}" href="${esc(UP+d.url)}" tabindex="-1" aria-selected="false">${rowHtml(d)}</a>`;});
    if(empty)html+=`<p class="sdd-none" role="presentation"><b>${esc(AR?`لا توجد نتائج لـ «${qt}».`:`No results for “${qt}”.`)}</b> ${AR?'جرّب «فحص النظر» أو «عدسات لاصقة»، أو اسألنا عبر واتساب.':'Try “eye test” or “contact lenses”, or ask us on WhatsApp.'}</p>`;
    if(qt&&total>docs.length)html+=`<a class="sdd-opt sdd-all" role="option" id="${pfx}all" href="${UP}search.html?q=${encodeURIComponent(qt)}" tabindex="-1" aria-selected="false">${T.all} (${total}) →</a>`;
    box.innerHTML=html;act=-1;qi.removeAttribute('aria-activedescendant');
    const open=!!html;qi.setAttribute('aria-expanded',open?'true':'false');box.classList.toggle('open',open);
    clearTimeout(tmr);tmr=setTimeout(()=>{if(st)st.textContent=qt?(total?showing(docs.length,total):T.none):'';},400);
  }
  function setAct(i){const els=items();if(!els.length)return;act=(i+els.length)%els.length;
    els.forEach((e,k)=>{e.classList.toggle('active',k===act);e.setAttribute('aria-selected',k===act?'true':'false');});
    qi.setAttribute('aria-activedescendant',els[act].id);els[act].scrollIntoView({block:'nearest'});}
  function close(){box.classList.remove('open');qi.setAttribute('aria-expanded','false');act=-1;qi.removeAttribute('aria-activedescendant');}
  const go=()=>load().then(render).catch(()=>{box.innerHTML=`<p class="sdd-none">${AR?'تعذّر تحميل البحث.':'Search could not load.'}</p>`;box.classList.add('open');});
  qi.addEventListener('input',go);
  qi.addEventListener('focus',go);
  qi.addEventListener('keydown',e=>{
    const open=box.classList.contains('open');
    if(e.key==='ArrowDown'){e.preventDefault();if(!open)go().then(()=>setAct(0));else setAct(act+1);}
    else if(e.key==='ArrowUp'){e.preventDefault();if(open)setAct(act<=0?items().length-1:act-1);}
    else if(e.key==='Enter'&&open&&act>=0){e.preventDefault();location.href=items()[act].getAttribute('href');}
    else if(e.key==='Escape'){if(open){e.preventDefault();e.stopPropagation();close();}else if(onEscape)onEscape();}
    else if(e.key==='Tab')close();
  });
  box.addEventListener('mousemove',e=>{const o=e.target.closest('.sdd-opt');if(o){const i=items().indexOf(o);if(i!==act)setAct(i);}});
  box.addEventListener('mousedown',e=>{if(e.target.closest('.sdd-opt'))e.preventDefault();});
  document.addEventListener('click',e=>{if(!box.contains(e.target)&&e.target!==qi)close();});
  return {render:go,close};
}
// header search panel
const sp=$('#search'),sb=$('[data-search]'),qi=$('#q'),dd=$('#sdd'),st=$('[data-sstatus]');
if(sp&&qi&&dd){
  let ctl=null;
  const setSearch=o=>{sp.classList.toggle('open',o);if(sb)sb.setAttribute('aria-expanded',o);
    if(o){qi.focus();ctl.render();}else{ctl.close();if(sb)sb.focus();}};
  ctl=makeDropdown(qi,dd,st,()=>setSearch(false));
  if(sb)sb.addEventListener('click',()=>setSearch(!sp.classList.contains('open')));
  const cx=$('[data-search-close]');if(cx)cx.addEventListener('click',()=>setSearch(false));
  document.addEventListener('click',e=>{if(sp.classList.contains('open')&&!sp.contains(e.target)&&!e.target.closest('[data-search]'))setSearch(false);});
}
// other search boxes on the page (home-page hero): the same live dropdown under the field
$$('form.xq-s').forEach((f,n)=>{const inp=$('input[type=search]',f);if(!inp)return;
  const box=document.createElement('div');box.className='search-dd xq-dd';box.id='xqdd'+n;box.setAttribute('role','listbox');
  box.setAttribute('aria-label',AR?'نتائج البحث':'Search results');
  const live=document.createElement('p');live.className='sr';live.setAttribute('aria-live','polite');
  f.classList.add('xq-live');f.appendChild(box);f.appendChild(live);
  inp.setAttribute('role','combobox');inp.setAttribute('aria-autocomplete','list');inp.setAttribute('aria-controls',box.id);
  inp.setAttribute('aria-expanded','false');inp.setAttribute('autocomplete','off');
  makeDropdown(inp,box,live,null);
});
/* ---------- search.html results page ---------- */
const page=$('[data-search-page]');
if(page){
  const inp=$('#sq'),list=$('[data-sres]'),cnt=$('[data-scount]'),empty=$('[data-sempty]');
  const P=new URLSearchParams(location.search);inp.value=P.get('q')||'';let ft=P.get('type')||'all';
  const TY={brand:d=>d.type==='brand',service:d=>d.type==='clinic'||d.type==='service',store:d=>d.type==='store',faq:d=>d.type==='faq'};
  const label=AR?{product:'منتج',brand:'علامة',clinic:'العناية بالبصر',service:'الخدمة',store:'الفرع',faq:'مساعدة'}:{product:'Product',brand:'Brand',clinic:'Vision care',service:'Service',store:'Store',faq:'Help'};
  function item(d,i,med){
    const top=med&&i===0&&d.type==='clinic';
    const thumb=d.image?`<a class="sres-th" href="${d.url}" tabindex="-1" aria-hidden="true"><img src="${im(d)}" alt="" loading="lazy"></a>`:`<span class="sres-th sres-ic" aria-hidden="true"><svg class="ico l"><use href="#i-${{brand:'star',clinic:'eye',service:'cal',store:'pin',faq:'info'}[d.type]||'search'}"/></svg></span>`;
    let acts='';
    if(d.cta)acts=`<a class="btn btn-ink btn-sm" href="${d.cta}">${d.type==='store'?(AR?'احجز هنا':'Book here'):(AR?'احجز تقييماً':'Book an assessment')}</a>`;
    else if(d.type==='service'&&/book\.html/.test(d.url))acts=`<a class="btn btn-ink btn-sm" href="${d.url}">${T.book}</a>`;
    return `<li class="sres-item${top?' sres-med':''}">${thumb}<div class="sres-b"><span class="mono">${label[d.type]}${d.brand&&d.type==='product'?' · '+esc(d.brand):''}</span><h2><a href="${d.url}">${esc(tt(d))}</a></h2><p class="small muted">${esc(bb(d))}</p></div><div class="sres-acts">${acts}</div></li>`;}
  function run(){
    load().then(()=>{const q=inp.value.trim();const {res,med}=search(q);
      const counts={all:res.length};Object.keys(TY).forEach(k=>counts[k]=res.filter(r=>TY[k](r.d)).length);
      $$('[data-sf]').forEach(c=>{c.setAttribute('aria-pressed',c.dataset.sf===ft);$('.n',c).textContent=counts[c.dataset.sf]||0;});
      const shown=ft==='all'?res:res.filter(r=>(TY[ft]||(()=>true))(r.d));
      list.innerHTML=shown.slice(0,40).map((r,i)=>item(r.d,i,med)).join('');
      cnt.textContent=q?(AR?`${showing(Math.min(shown.length,40),shown.length)} لـ «${q}»`:`${showing(Math.min(shown.length,40),shown.length)} for “${q}”`):(AR?'اكتب للبحث':'Type to search');
      empty.hidden=!!(q&&shown.length);
      var eh=$('[data-sempty-h]');if(eh)eh.textContent=q?(AR?`لا توجد نتائج لـ «${q}».`:`No results for “${q}”.`):'';
      const u=new URL(location);u.searchParams.set('q',q);if(ft!=='all')u.searchParams.set('type',ft);else u.searchParams.delete('type');history.replaceState(null,'',u);
      document.title=(q?(AR?`«${q}» · `:`“${q}” · `):'')+(AR?'البحث · Sight Savers Optics':'Search · Sight Savers Optics');});}
  let t;inp.addEventListener('input',()=>{clearTimeout(t);t=setTimeout(run,150);});
  $('#sform').addEventListener('submit',e=>{e.preventDefault();run();});
  $$('[data-sf]').forEach(c=>c.addEventListener('click',()=>{ft=c.dataset.sf;run();}));
  load().then(()=>{var pop=$('[data-spop]');if(pop)pop.innerHTML='';run();});
}
})();
