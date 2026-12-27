// Onglet Métiers de l'explorateur : un réseau de métiers, année par année. Il vit dans son propre shadow root.
// Données : metiers.json, généré par scripts/build.py. Les intitulés y sont rangés par data/occupations.json.
self.Vues??={};
// Familles de métiers et leur teinte, communes à cet onglet et aux couleurs de l'arbre.
Vues.familles=Object.fromEntries(Object.entries({'Terre':140,'Bras loués':62,'Moulin et table':95,'Commerce':345,'Fil et cuir':300,'Bois, fer et pierre':30,'Loi, charges et rentes':245}).map(([f,h])=>[f,`oklch(.8 .13 ${h})`]));
Vues.metiers=async(R,ctx,d)=>{
R.innerHTML=`<style>
:host{--bg:#1f2529;--pan:#262d32;--ink:#f1f3f2;--mute:#a7b0b5;--line:#3c464c;display:grid;grid-template:minmax(0,1fr) auto/minmax(0,1fr) 380px;background:var(--bg);color:var(--ink)}
:host([hidden]){display:none}
*{box-sizing:border-box;min-width:0}
button{font:inherit;color:inherit;cursor:pointer;background:none;border:1px solid #59646a;border-radius:8px;min-height:44px;padding:0 13px}
button[aria-pressed=true]{background:var(--ink);color:#15191c;border-color:var(--ink);font-weight:700}
:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
#stage{position:relative;overflow:hidden}
#head{position:absolute;left:18px;top:14px;width:320px;pointer-events:none}
h2{font-size:20px;line-height:1.1;font-weight:800;margin:0}
#yr{font-size:72px;line-height:1;font-weight:800;font-variant-numeric:tabular-nums}
#cnt{margin:0;color:var(--mute);font-size:15px}
svg{display:block;width:100%}
#net{position:absolute;inset:0;height:100%}
.n{cursor:pointer}.n circle{transition:transform .35s,opacity .35s}.n text{font-size:13px;font-weight:600;fill:var(--ink);text-anchor:middle;paint-order:stroke;stroke:var(--bg);stroke-width:4px;stroke-linejoin:round;transition:opacity .35s;pointer-events:none}
.n.in text{fill:#12171a;stroke:none}.n .c{font-weight:500}
.n.off{cursor:default}.n.off circle{opacity:.35}.n.off text{opacity:0}
.n:focus{outline:none}.n:focus-visible .h,.n.sel .h{stroke:#fff;stroke-width:2.5px}
.h{fill:none;stroke:none;vector-effect:non-scaling-stroke}
.z{opacity:.07}.g{font-size:14px;fill:var(--mute);text-anchor:middle;transition:opacity .35s}
.l{fill:none;stroke:#dfe6e4;stroke-linecap:round;opacity:.5}.l.p{stroke-dasharray:1 6}
#net.pick .l{opacity:.1}#net.pick .l.on{opacity:.95}#net.pick .n:not(.on) circle{opacity:.3}
#side{grid-row:1/3;grid-column:2;overflow-y:auto;padding:18px 20px 24px;border-left:1px solid var(--line);background:var(--pan);font-size:15px}
#side h3{font-size:26px;line-height:1.1;margin:0}#side h4{font-size:15px;margin:20px 0 4px}#side p{margin:8px 0;color:var(--mute)}
.m{height:10px;border-radius:5px;background:#414c53;margin:12px 0;overflow:hidden}.m i{display:block;height:100%;background:var(--ink)}
.row{display:grid;grid-template-columns:12px minmax(0,1fr) auto;gap:10px;align-items:center;width:calc(100% + 16px);margin-inline:-8px;padding:5px 8px;text-align:start;border:0;line-height:1.25}.row:hover{background:#36404680}.row i{width:12px;height:12px;border-radius:50%}.row small{display:block;color:var(--mute);font-size:13px}.row b{font-weight:600}.row em{font-style:normal;font-variant-numeric:tabular-nums}
#bar{grid-column:1;padding:8px 18px 12px;font-size:14px}
.r{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;color:var(--mute)}.r button{color:var(--ink)}.r button[aria-pressed=true]{color:#15191c}.r span svg{display:inline-block;width:30px;height:8px;margin-right:7px;vertical-align:1px}
${Vues.friseCSS(52,'#f1f3f2')}
#ax{display:flex;justify-content:space-between;color:var(--mute);font-size:13px}
.seg{display:flex}.seg button{border-radius:0}.seg button:first-child{border-radius:8px 0 0 8px}.seg button:last-child{border-radius:0 8px 8px 0;border-left:0}
.r .seg{gap:0}#h{overflow:visible}#ax.gn span{flex:1;text-align:center;font-size:11px;white-space:nowrap}
@media(max-width:820px){#ax.gn span:nth-child(even){visibility:hidden}.lg{display:none}.r{column-gap:12px}}
@media(max-width:820px){:host{display:flex;flex-direction:column}#stage{flex:none}#head{position:static;width:auto;padding:12px 14px 0}#yr{font-size:56px}#net{position:static;height:900px}#bar{order:-1;position:sticky;top:var(--haut,52px);z-index:1;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 14px}#hs{margin-top:6px}#side{border:0;border-top:1px solid var(--line)}}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
</style>
<div id="stage"><div id="head"><h2>Les métiers des ancêtres</h2><div id="yr"></div><p id="cnt" aria-live="polite"></p></div><svg id="net" role="group" aria-label="Réseau des métiers"></svg></div>
<div id="bar"><div class="r"><button id="pl">Lecture</button><span class="seg" role="group" aria-label="Chronologie"><button id="an" aria-pressed="true">Année</button><button id="gn" aria-pressed="false">Génération</button></span><button id="al" aria-pressed="false">Toutes<span class="lg"> les époques</span></button><span><svg><path d="M2 4H28" stroke="#dfe6e4" stroke-width="2.5" stroke-linecap="round"/></svg>Exercés par la même personne</span><span><svg><path d="M2 4H28" stroke="#dfe6e4" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="1 6"/></svg>Du parent à l'enfant</span></div>
<div id="hs"><svg id="h" preserveAspectRatio="none" aria-hidden="true"></svg><input id="y" type="range" step="1" aria-label="Année"></div><div id="ax"></div></div>
<aside id="side"></aside>`;
const D=await fetch('metiers.json').then(r=>{if(!r.ok)throw Error('metiers.json');return r.json()});
const $=i=>R.getElementById(i),esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),pl=(n,s)=>n.toLocaleString('fr-FR')+' '+(n>1?s.replace(/(\S+)/g,'$1s'):s),still=matchMedia('(prefers-reduced-motion:reduce)');
const Y0=D.debut,Y1=D.fin;R.querySelector('h2').textContent='Les métiers des ancêtres '+D.de;R.getElementById('y').min=Y0;R.getElementById('y').max=Y1;
const T=D.table.map(([name,group,note],k)=>({k,name,group,note,x:0,y:0}));
const PE=D.people.map(([n,name,a,b,years,raw,m,kid])=>({n,name,a,b,years,raw,m,kid})),BY=new Map(PE.map(p=>[p.n,p]));
// Familles : place visée en paysage et en portrait. Les familles proches se touchent.
const G=Object.entries({'Terre':[.42,.62,.5,.1],'Bras loués':[.1,.8,.2,.34],'Moulin et table':[.45,.97,.8,.34],'Commerce':[.74,.6,.12,.52],'Fil et cuir':[.8,.95,.75,.52],'Bois, fer et pierre':[.92,.3,.5,.72],'Loi, charges et rentes':[.58,.08,.5,.95]}).map(([name,at])=>({name,col:Vues.familles[name],at,m:T.filter(t=>t.group===name)}));
for(const g of G)for(const t of g.m)t.col=g.col;
for(const t of T)t.col??='#a7b0b5';
const S={y:Math.round((Y0+Y1)/2),g:8,par:false,all:true,sel:-1};let W=0,H=0,play=0;

// ---------- Générations : la personne de départ est la I. Une personne présente à plusieurs endroits compte à la plus proche.
const gen=n=>n.toString(2).length,rom=g=>['X'.repeat(g/10|0),['','I','II','III','IV','V','VI','VII','VIII','IX'][g%10]].join('');
const {M}=await ctx.pret,parGen=[],vus=new Set;
for(const n of[...M.keys()].sort((a,b)=>a-b)){const p=M.get(n),id=p.id??n;if(p.st==='h'||vus.has(id))continue;vus.add(id);parGen[gen(n)]=(parGen[gen(n)]||0)+1}
const GN=PE.map(p=>gen(p.n)),G0=Math.min(...GN),G1=Math.max(...GN),NG=G1-G0+1;
const lignee=g=>g===1?D.de.replace(/^(de |d['’])/,''):g===2?'les parents':'les '+'arrière-'.repeat(Math.max(0,g-3))+'grands-parents';

// ---------- Comptes. Le temps t est une année, l'opposé d'une génération (t < 0), ou 0 pour tout.
const LK=[];                                           // liens possibles : [métier, métier, 's' même personne ou 'p' parent vers enfant, personne qui date le lien]
for(const p of PE){for(let i=0;i<p.m.length;i++)for(let j=i+1;j<p.m.length;j++)LK.push([p.m[i],p.m[j],'s',p]);
 const e=BY.get(p.kid);if(e&&!p.m.some(k=>e.m.includes(k)))for(const a of p.m)for(const b of e.m)LK.push([a,b,'p',e])}
const live=(p,t)=>t<0?gen(p.n)===-t:p.a<=t&&p.b>=t,memo=new Map;
const count=y=>{if(memo.has(y))return memo.get(y);const L=y?PE.filter(p=>live(p,y)):PE,c=T.map(()=>0),l=new Map;for(const p of L)for(const k of p.m)c[k]++;
 for(const[a,b,t,p]of LK)if(!y||live(p,y)){const k=t+Math.min(a,b)+'-'+Math.max(a,b);l.set(k,(l.get(k)||0)+1)}
 for(const k of l.keys())if(k.slice(1).split('-').some(i=>!c[i]))l.delete(k);   // pas de trait vers un métier absent cette année-là
 const o={L,c,l,tot:y<0?parGen[-y]||0:y?D.adults[y-D.y0]||0:D.total};memo.set(y,o);return o};
const temps=()=>S.all?0:S.par?-S.g:S.y,now=()=>count(temps()),peak=T.map(()=>0);for(let y=Y0;y<=Y1;y++)count(y).c.forEach((v,k)=>peak[k]=Math.max(peak[k],v));
// Une génération réunit plus de monde qu'une année : ses bulles sont réduites à la même échelle, et les places ne bougent pas.
const gpeak=T.map(()=>0);for(let g=G0;g<=G1;g++)count(-g).c.forEach((v,k)=>gpeak[k]=Math.max(gpeak[k],v));
const rg=Math.min(1,Math.max(...peak,1)/Math.max(...gpeak,1)),enGen=(v,k)=>v&&Math.max(.01,Math.min(v*rg,peak[k]));
const all=count(0).c,ratio=Math.sqrt(Math.max(...peak,1)/Math.max(...all,1));   // « toutes les époques » a sa propre échelle

// ---------- Places : fixes d'une année à l'autre, seules les tailles changent
const net=$('net'),pen=document.createElement('canvas').getContext('2d');let K=10;
const size=(v,whole)=>v?Math.max(5,K*Math.sqrt(v)*(whole?ratio:1)):3;
const apart=(B,n,gap,pull,box)=>{for(let i=0;i<n;i++){for(const b of B)if(!b.fix){b.x+=(b.tx-b.x)*pull*Math.max(0,1-i/n*1.6);b.y+=(b.ty-b.y)*pull*Math.max(0,1-i/n*1.6)}
 for(const a of B)for(const b of B)if(a.id<b.id){const dx=b.x-a.x,dy=b.y-a.y,ox=a.w+b.w+gap-Math.abs(dx),oy=a.h+b.h+gap-Math.abs(dy);if(ox<=0||oy<=0)continue;
  const s=a.fix||b.fix?1:.5,mv=(o,x,y)=>{if(!o.fix){o.x+=x*s;o.y+=y*s}};if(ox<oy){const q=dx<0?-ox:ox;mv(a,-q,0);mv(b,q,0)}else{const q=dy<0?-oy:oy;mv(a,0,-q);mv(b,0,q)}}
 if(box)for(const b of B)if(!b.fix){b.x=Math.max(b.w+8,Math.min(W-b.w-8,b.x));b.y=Math.max(b.h+8,Math.min(H-b.h-8,b.y))}}};
const place=()=>{const wide=innerWidth>820;
 for(K=wide?Math.min(14,Math.sqrt(W*H)/58):11;K>5;K*=.92){
  const boxes=G.map((g,id)=>{const N=[...g.m].sort((a,b)=>peak[b.k]-peak[a.k]).map((t,i)=>{pen.font='600 13px Archivo,Arial,sans-serif';const r=Math.max(size(peak[t.k]),size(all[t.k],1)),tw=pen.measureText(t.name+' 00').width/2;
    t.tw=pen.measureText(t.name).width;return{id:i,t,r,w:Math.max(r,tw),h:r+(r>tw?0:9),x:Math.cos(i*2.4)*Math.sqrt(i)*40,y:Math.sin(i*2.4)*Math.sqrt(i)*24,tx:0,ty:0}});
   apart(N,300,6,.08);const x0=Math.min(...N.map(b=>b.x-b.w)),x1=Math.max(...N.map(b=>b.x+b.w)),y0=Math.min(...N.map(b=>b.y-b.h)),y1=Math.max(...N.map(b=>b.y+b.h));
   pen.font='14px Archivo,Arial,sans-serif';const w=Math.max((x1-x0)/2,pen.measureText(g.name).width/2),[lx,ly,px,py]=g.at;
   return{id,g,N,cx:(x0+x1)/2,cy:(y0+y1)/2,w,h:(y1-y0)/2+12,tx:(wide?lx:px)*W,ty:(wide?ly:py)*H}});
  for(const b of boxes){b.x=b.tx;b.y=b.ty}
  const hd=$('head'),A=[...boxes];if(wide)A.push({id:99,fix:1,x:hd.offsetWidth/2+9,y:hd.offsetHeight/2+7,w:hd.offsetWidth/2+9,h:hd.offsetHeight/2+7});
  apart(A,700,22,.05,1);
  const bad=A.some(a=>A.some(b=>a.id<b.id&&a.w+b.w-Math.abs(a.x-b.x)>1&&a.h+b.h-Math.abs(a.y-b.y)>1));
  for(const b of boxes){b.g.x=b.x;b.g.y=b.y-b.h+10;b.g.box=[b.x-b.w-6,b.y-b.h-6,2*b.w+12,2*b.h+12];for(const q of b.N){q.t.x=b.x+q.x-b.cx;q.t.y=b.y+q.y-b.cy+12-(q.h-q.r)}}
  if(!bad)break}
 net.setAttribute('viewBox',`0 0 ${W} ${H}`);
 net.innerHTML=G.map(g=>{const[x,y,w,h]=g.box;return`<rect class="z" x="${x}" y="${y}" width="${w}" height="${h}" rx="22" fill="${g.col}"/>`}).join('')+'<g id="ls"></g>'+G.map((g,i)=>`<text class="g" data-g="${i}" x="${g.x}" y="${g.y}">${esc(g.name)}</text>`).join('')
  +T.map(t=>`<g class="n" data-k="${t.k}" role="button" transform="translate(${t.x.toFixed(1)} ${t.y.toFixed(1)})"><circle r="1" fill="${t.col}"/><circle class="h" r="1"/><text></text></g>`).join('')};
const curve=(a,b)=>{const dx=b.x-a.x,dy=b.y-a.y;return`M${a.x} ${a.y}Q${(a.x+b.x)/2-dy*.14} ${(a.y+b.y)/2+dx*.14} ${b.x} ${b.y}`};
const draw=()=>{if(!W)return;const o=now(),hot=S.hov??S.sel;
 $('ls').innerHTML=[...o.l].map(([k,v])=>{const[a,b]=k.slice(1).split('-').map(Number);return`<path class="l ${k[0]}${a===hot||b===hot?' on':''}" d="${curve(T[a],T[b])}" stroke-width="${Math.min(8,1.5+v)}"/>`}).join('');
 const near=new Set([hot]);for(const k of o.l.keys()){const[a,b]=k.slice(1).split('-').map(Number);if(a===hot)near.add(b);if(b===hot)near.add(a)}
 net.classList.toggle('pick',hot>=0);
 for(const e of net.querySelectorAll('.n')){const t=T[e.dataset.k],v=o.c[t.k],r=size(S.par&&!S.all?enGen(v,t.k):v,S.all),inn=r*2>t.tw+10,x=e.lastChild;
  e.setAttribute('class',`n${v?'':' off'}${inn?' in':''}${near.has(t.k)?' on':''}${S.sel===t.k?' sel':''}`);v?e.setAttribute('tabindex',0):e.removeAttribute('tabindex');e.setAttribute('aria-label',`${t.name}, ${pl(v,'ancêtre')}`);
  for(const c of e.querySelectorAll('circle'))c.style.transform=`scale(${r})`;
  if(v)x.innerHTML=inn?`<tspan x="0" y="${r>24?-2:4}">${esc(t.name)}</tspan>${r>24?`<tspan class="c" x="0" dy="16">${v}</tspan>`:''}`:`<tspan x="0" y="${r+13}">${esc(t.name)}${v>1?` <tspan class="c">${v}</tspan>`:''}</tspan>`}
 for(const e of net.querySelectorAll('.g'))e.style.opacity=G[e.dataset.g].m.some(t=>o.c[t.k])?1:.35};

// ---------- Panneau
const row=p=>`<button class="row" data-sosa="${p.n}" title="Voir dans l'arbre"><i style="background:${T[S.sel].col}"></i><span><b>${esc(p.name)}</b><small>${esc([p.raw,p.years].filter(Boolean).join(', '))}</small></span></button>`;
const panel=()=>{const o=now(),n=o.L.length,t=T[S.sel],when=S.all?'Toutes les époques':S.par?'Génération '+rom(S.g):'En '+S.y,pc=o.tot?n/o.tot*100:0,qui=S.par&&!S.all;
 $('yr').textContent=S.all?'Tout':S.par?rom(S.g):S.y;
 $('cnt').textContent=qui?`Génération ${rom(S.g)}${S.g<=5?` (${lignee(S.g)})`:''}. Métier connu pour ${n} des ${o.tot.toLocaleString('fr-FR')} ancêtres retrouvés.`:o.tot?`Métier connu pour ${n} ${S.all?`ancêtre${n>1?'s':''} sur ${o.tot.toLocaleString('fr-FR')}`:`des ${o.tot.toLocaleString('fr-FR')} ancêtres adultes en vie`}.`:'Aucun ancêtre adulte en vie cette année-là.';
 if(!t){$('side').innerHTML=`<h3>${when}</h3><div class="m" aria-hidden="true"><i style="width:${pc}%"></i></div><p>${n?`Le métier est connu pour ${pc<1?'moins de 1':Math.round(pc)} % des ancêtres${S.all?'':S.par?' de cette génération':' adultes en vie'}. Le réseau ne montre que ceux-là.`:'Aucun métier connu.'}</p>`
  +T.filter(x=>o.c[x.k]).sort((a,b)=>o.c[b.k]-o.c[a.k]).map(x=>`<button class="row" data-m="${x.k}"><i style="background:${x.col}"></i><span><b>${esc(x.name)}</b><small>${esc(x.group)}</small></span><em>${o.c[x.k]}</em></button>`).join('')
  +`<h4>Comment lire</h4><p>Un ancêtre compte de ses 18 ans à son décès, une fois par métier exercé. Si une date manque, elle est estimée. Par génération, chacun compte une fois, à sa génération la plus proche ${D.de}. Les métiers proches sont côte à côte, les hommes et les femmes ensemble.</p>`;return}
 const own=PE.filter(p=>p.m.includes(t.k)).sort((a,b)=>a.a-b.a),here=own.filter(p=>S.all||live(p,temps())),rest=own.filter(p=>!here.includes(p)),pass=own.filter(p=>BY.get(p.kid)?.m.includes(t.k)).length;
 $('side').innerHTML=`<button id="bk">Tous les métiers</button><h3 style="margin-top:16px">${esc(t.name)}</h3><p>${esc(t.group)}. ${pl(own.length,'ancêtre')} en tout${pass?`, dont ${pass} avec un enfant du même métier dans l'ascendance`:''}.</p>${t.note?`<p>${esc(t.note)}</p>`:''}`
  +(here.length?`<h4>${when}</h4>${here.map(row).join('')}`:`<p>Personne ${S.par?'à la génération '+rom(S.g):'en '+S.y}.</p>`)+(rest.length?`<h4>À d'autres époques</h4>${rest.map(row).join('')}`:'')};
const up=()=>{ctx.an=S.y;$('y').value=S.par?-S.g:S.y;$('al').setAttribute('aria-pressed',S.all);panel();draw()};
// La frise : une barre par tranche de cinq ans ou par génération, de la plus ancienne à la plus récente.
const frise=()=>{const N=S.par?NG-1:(Y1-Y0)/5,i=$('y'),ax=$('ax');let s='';
 $('an').setAttribute('aria-pressed',!S.par);$('gn').setAttribute('aria-pressed',S.par);
 for(let k=0;k<(S.par?NG:N);k++){const o=count(S.par?k-G1:Y0+k*5+2);if(!o.tot)continue;const h=o.L.length/o.tot*100,x=S.par?k-.43:k;s+=`<rect x="${x}" y="0" width=".86" height="${100-h}" fill="#333d43"/><rect x="${x}" y="${100-h}" width=".86" height="${h}" fill="#a7b0b5"/>`}
 $('h').setAttribute('viewBox',`0 0 ${N} 100`);$('h').innerHTML=s;$('hs').style.marginInline=S.par?50/NG+'%':'';
 i.min=S.par?-G1:Y0;i.max=S.par?-G0:Y1;i.value=S.par?-S.g:S.y;i.setAttribute('aria-label',S.par?'Génération':'Année');i.setAttribute('aria-valuetext',S.par?'Génération '+rom(S.g):S.y);
 ax.classList.toggle('gn',S.par);ax.innerHTML=S.par?Array.from({length:NG},(_,k)=>`<span>${rom(G1-k)}</span>`).join(''):`<span>${Y0}</span><span>En clair, la part des ancêtres au métier connu</span><span>${Y1}</span>`};
// En changeant de chronologie, on reste à peu près à la même époque.
const milieu=g=>{const a=PE.filter(p=>gen(p.n)===g).map(p=>(p.a+p.b)/2).sort((a,b)=>a-b);return a.length?Math.round(a[a.length>>1]):0};
const changer=par=>{if(par===S.par)return;stop();
 if(par){let best=S.g;for(let g=G0,d=1e9;g<=G1;g++){const m=milieu(g);if(m&&Math.abs(m-S.y)<d){d=Math.abs(m-S.y);best=g}}S.g=best}else S.y=Math.max(Y0,Math.min(Y1,milieu(S.g)||S.y));
 S.par=par;frise();up()};
const stop=()=>{clearInterval(play);play=0;$('pl').textContent='Lecture'};
const pick=k=>{S.hov=undefined;S.sel=k===S.sel?-1:k;$('side').scrollTop=0;up()};

R.addEventListener('click',e=>{const b=e.target.closest('button,.n');if(!b){if(e.target.closest('#net')&&S.sel>=0)pick(-1);return}
 if(b.dataset.sosa)ctx.go(+b.dataset.sosa);else if(b.dataset.m)pick(+b.dataset.m);else if(b.dataset.k){if(!b.classList.contains('off'))pick(+b.dataset.k)}else if(b.id==='bk')pick(-1);else if(b.id==='al'){stop();S.all=!S.all;up()}else if(b.id==='an'||b.id==='gn')changer(b.id==='gn');
 else if(b.id==='pl'){if(play)return stop();S.all=false;if(S.par){if(S.g<=G0)S.g=G1}else if(S.y>=Y1-1)S.y=1640;$('pl').textContent='Pause';
  play=setInterval(()=>{if(S.par){S.g--;if(S.g<=G0)stop()}else{S.y++;if(S.y>=Y1)stop()}up()},S.par?900:100);up()}});
net.addEventListener('keydown',e=>{const b=e.target.closest('.n');if(b&&(e.key==='Enter'||e.key===' ')){e.preventDefault();pick(+b.dataset.k)}});
const over=k=>{if(k!==S.hov){S.hov=k;draw()}};
R.addEventListener('pointerover',e=>{if(e.pointerType==='touch')return;const b=e.target.closest('.n:not(.off),[data-m]');over(b?+(b.dataset.k??b.dataset.m):undefined)});
$('stage').addEventListener('pointerleave',()=>over(undefined));
Vues.frise($('hs'),$('y'));
$('y').addEventListener('input',e=>{stop();S.all=false;if(S.par){S.g=-e.target.value;e.target.setAttribute('aria-valuetext','Génération '+rom(S.g))}else S.y=+e.target.value;up()});
const fit=()=>{const w=net.clientWidth,h=net.clientHeight;if(!w||w===W&&h===H)return;W=w;H=h;place();draw()};
if(d)Object.assign(S,d);else if(ctx.an)S.y=ctx.an;
frise();up();fit();const ro=new ResizeObserver(fit);ro.observe($('stage'));document.fonts?.ready.then(()=>{if(W){place();draw()}});
return{etat:()=>({y:S.y,g:S.g,par:S.par,all:S.all,sel:S.sel}),montrer:()=>{if(ctx.an&&ctx.an!==S.y){S.y=ctx.an;up()}fit()},cacher:stop};
};
