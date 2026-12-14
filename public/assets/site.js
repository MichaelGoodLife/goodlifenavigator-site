{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let store={};
try{store=JSON.parse(localStorage.getItem('gln')||'{}')}catch(e){}
store.done=store.done||{};store.fill=store.fill||{};
const save=()=>{try{localStorage.setItem('gln',JSON.stringify(store))}catch(e){}};

/* row arrows */
document.addEventListener('click',e=>{
  const a=e.target.closest('.arrow');if(!a)return;
  const s=document.getElementById(a.dataset.s);s.scrollBy({left:a.dataset.d*s.clientWidth*.9,behavior:'smooth'});
});

/* progress bars on tiles */
function bars(root=document){
  $$('.tile[data-slug]',root).forEach(t=>{
    const n=+t.dataset.n,d=(store.done[t.dataset.slug]||[]).length;
    const old=$('.prog',t);old&&old.remove();
    if(n&&d){const p=Math.round(100*d/n);$('.tb',t).insertAdjacentHTML('beforeend',`<div class="prog" aria-label="${p}% done"><span style="width:${p}%"></span></div>`)}
  });
}
bars();

/* toast */
let tt;function toast(m){const el=$('#toast');if(!el)return;el.textContent=m;el.classList.add('on');clearTimeout(tt);tt=setTimeout(()=>el.classList.remove('on'),2600)}

/* task page */
const task=$('.task[data-slug]');
if(task){
  const slug=task.dataset.slug;
  $$('.pr').forEach((pr,i)=>{
    const t=$('.pr-t',pr);let k=0;
    $$('mark',t).forEach(m=>{
      const ph=m.textContent.replace(/^\[|\]$/g,'');const id=`f-${slug}-${i}-${k++}`;
      const inp=document.createElement('input');inp.id=id;inp.placeholder=ph;inp.dataset.ph=ph;inp.setAttribute('aria-label',ph);
      inp.size=Math.max(10,Math.min(34,ph.length+2));inp.value=store.fill[id]||'';m.replaceWith(inp);
    });
  });
  const text=pr=>{let s='';$('.pr-t',pr).childNodes.forEach(n=>{s+=n.nodeType===3?n.textContent:(n.value!==undefined?(n.value.trim()||'['+n.dataset.ph+']'):n.textContent)});return s};
  const sync=()=>$$('.pr').forEach(pr=>{const a=$('[data-gpt]',pr);if(a)a.href='https://chatgpt.com/?q='+encodeURIComponent(text(pr))});
  sync();
  task.addEventListener('input',e=>{if(e.target.dataset.ph!==undefined){store.fill[e.target.id]=e.target.value;save();sync()}});
  task.addEventListener('click',e=>{
    const b=e.target.closest('[data-copy]');if(!b)return;
    const s=text(b.closest('.pr'));
    (navigator.clipboard?navigator.clipboard.writeText(s):Promise.reject()).then(()=>toast('Copied. Now paste it into your AI.'),()=>toast('Copy did not work here. Select the text and copy it.'));
  });
  const boxes=$$('.steps input');const dn=$('#done');
  const d=new Set(store.done[slug]||[]);
  boxes.forEach((b,i)=>{b.checked=d.has(i);b.addEventListener('change',()=>{b.checked?d.add(i):d.delete(i);store.done[slug]=[...d];save();dn.hidden=d.size<boxes.length;bars()})});
  if(dn)dn.hidden=d.size<boxes.length;
}

/* search (home has the index; other pages send people home with ?q=) */
const q=$('#q'),idx=window.GLN_INDEX,results=$('#results'),rows=$('#rows');
if(q&&idx&&results){
  const run=()=>{
    const s=q.value.trim();
    const intro=$('#how');
    if(!s){results.hidden=true;rows.hidden=false;if(intro)intro.hidden=false;return}
    if(intro)intro.hidden=true;
    const w=s.toLowerCase().split(/\s+/);
    const hit=idx.filter(t=>w.every(x=>t.hay.includes(x)));
    results.innerHTML=`<div class="pagehead pad"><h1>${hit.length} task${hit.length==1?'':'s'} for "${esc(s)}"</h1></div><section class="row pad">${hit.length?`<div class="grid">${hit.map(t=>t.html).join('')}</div>`:`<p class="empty">Nothing yet. Try a simpler word, like "scam", "Medicare", "trip" or "grandkids".</p>`}</section>`;
    results.hidden=false;rows.hidden=true;bars(results);
  };
  let qt;q.addEventListener('input',()=>{clearTimeout(qt);qt=setTimeout(run,200)});
  q.closest('form').addEventListener('submit',e=>{e.preventDefault();run()});
  const p=new URLSearchParams(location.search).get('q');if(p){q.value=p;run()}
}
}
