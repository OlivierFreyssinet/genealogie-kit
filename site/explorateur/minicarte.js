// Petite carte à côté de la roue (mode de couleur « Carte »). Elle ne connaît que des communes : la page
// lui dit combien d'ancêtres allumer à chacune, elle lui dit quelles communes sont sous le curseur.
// Données : fonds.json (contours) et carte.json (communes), les mêmes que l'onglet Carte.
self.Vues??={};
Vues.mini=(box,D,surZone)=>{
box.innerHTML=`<canvas aria-label="Carte des communes. Survole ou touche pour allumer les ancêtres du coin dans la roue."></canvas><nav aria-label="Aller à"></nav><p></p>`;
const cv=box.querySelector('canvas'),cx=cv.getContext('2d'),nav=box.querySelector('nav'),tip=box.querySelector('p'),K=Math.PI/180,mx=l=>l*K*1e3,my=l=>-Math.log(Math.tan(Math.PI/4+l*K/2))*1e3;
const FOND=Vues.fonds(D),pP=FOND.pays,pD=FOND.dep,PL=D.places.map(p=>({name:p[0],x:mx(p[2]),y:my(p[3]),lon:p[2],lat:p[3]}));
const VW={'La vue':null,...D.views};
const MONDE=(()=>{if(!PL.length)return[-5,36,20,55];const x=PL.map(p=>p.lon),y=PL.map(p=>p.lat);return[Math.min(...x)-.5,Math.min(...y)-.3,Math.max(...x)+.5,Math.max(...y)+.3]})();
let V={k:1,x:0,y:0},W=0,H=0,raf=0,dots=new Map,hi=null,probe=null,lock=false,fitted='',voulu='';
const R=()=>Math.max(17,Math.min(34,W*.0525));                      // rayon autour du curseur, en pixels
const fit=b=>{const x0=mx(b[0]),x1=mx(b[2]),y0=my(b[3]),y1=my(b[1]),k=Math.min((W-50)/(x1-x0),(H-90)/(y1-y0));return{k,x:W/2-k*(x0+x1)/2,y:(H+20)/2-k*(y0+y1)/2}};
const around=()=>{const A=[...dots.keys()].map(i=>PL[i]);if(!A.length)return MONDE;
 let a=Math.min(...A.map(p=>p.lon)),b=Math.min(...A.map(p=>p.lat)),c=Math.max(...A.map(p=>p.lon)),d=Math.max(...A.map(p=>p.lat));
 const w=Math.max(c-a,.5),h=Math.max(d-b,.3),X=(a+c)/2,Y=(b+d)/2;return[X-w/2,Y-h/2,X+w/2,Y+h/2]};
const draw=()=>{raf=0;const d=cv.width/W||1,{k,x,y}=V;cx.setTransform(d,0,0,d,0,0);cx.fillStyle='#0f2b2c';cx.fillRect(0,0,W,H);
 cx.setTransform(d*k,0,0,d*k,d*x,d*y);cx.fillStyle='#17393a';cx.fill(pP);cx.strokeStyle='#0f2b2c';cx.lineWidth=1/k;cx.stroke(pP);cx.fillStyle='#1c4443';cx.fill(pD);cx.fill(FOND.terre);cx.strokeStyle='#2e5a58';cx.lineWidth=.8/k;cx.stroke(pD);if(k>28){cx.strokeStyle='#2b5553';cx.lineWidth=.7/k;FOND.communes(cx,V,W,H)}
 // Les frontières de pays par-dessus départements et communes, à peine plus claires et plus épaisses qu'eux.
 cx.strokeStyle='#417672';cx.lineWidth=1.25/k;cx.lineJoin='round';cx.stroke(pP);
 cx.setTransform(d,0,0,d,0,0);
 cx.font='10px Archivo,Arial,sans-serif';cx.textAlign='right';cx.fillStyle='#ffffff66';cx.fillText('© EuroGeographics',W-6,H-5);
 const pts=[...dots].map(([i,o])=>({i,o,X:PL[i].x*k+x,Y:PL[i].y*k+y,r:Math.min(13,3+1.3*Math.sqrt(o.c)),on:!hi||hi.all.has(i),top:hi?.main===i})).sort((a,b)=>a.on-b.on||a.top-b.top||b.o.c-a.o.c);
 for(const p of pts){cx.globalAlpha=p.on?.95:.22;cx.beginPath();cx.arc(p.X,p.Y,p.r,0,7);cx.fillStyle=p.o.col;cx.fill();cx.lineWidth=1;cx.strokeStyle='#0a1f20';cx.stroke()}
 cx.globalAlpha=1;
 if(probe){cx.beginPath();cx.arc(probe[0],probe[1],R(),0,7);cx.fillStyle='#ffffff14';cx.fill();cx.lineWidth=lock?2.5:1.5;cx.strokeStyle='#f6f2e9';if(!lock)cx.setLineDash([5,4]);cx.stroke();cx.setLineDash([])}
 const m=pts.find(p=>p.top);if(m){cx.beginPath();cx.arc(m.X,m.Y,m.r+6,0,7);cx.lineWidth=2.5;cx.strokeStyle='#fff';cx.stroke()}
 cx.font='600 13px Archivo,Arial,sans-serif';cx.textAlign='center';cx.lineJoin='round';const pris=[[0,0,W,44]];
 const noms=[...(m?[m]:[]),...pts.filter(p=>p.on&&p!==m).sort((a,b)=>b.o.c-a.o.c)];
 for(const p of noms){const t=PL[p.i].name,w=cx.measureText(t).width/2+4,X=Math.max(w,Math.min(W-w,p.X)),b=[X-w,p.Y-p.r-20,X+w,p.Y-p.r-3];
  if(p.X<0||p.Y<0||p.X>W||p.Y>H||p!==m&&pris.some(q=>b[0]<q[2]&&b[2]>q[0]&&b[1]<q[3]&&b[3]>q[1]))continue;pris.push(b);cx.strokeStyle='#0a1f20';cx.lineWidth=4;cx.strokeText(t,X,p.Y-p.r-7);cx.fillStyle='#f6f2e9';cx.fillText(t,X,p.Y-p.r-7)}};
const go=()=>{raf||=requestAnimationFrame(draw)};
const send=()=>{if(!probe)return surZone(null,false);const s=[];for(const i of dots.keys())if(Math.hypot(PL[i].x*V.k+V.x-probe[0],PL[i].y*V.k+V.y-probe[1])<=R()+3)s.push(i);surZone(s,lock)};
const release=()=>{if(!probe)return;probe=null;lock=false;send();go()};
const zoom=(f,X,Y)=>{const k=Math.max(Math.min(V.k,fit(MONDE).k*.4),Math.min(20000,V.k*f));f=k/V.k;V={k,x:X-(X-V.x)*f,y:Y-(Y-V.y)*f};go()},at=e=>{const r=cv.getBoundingClientRect();return[e.clientX-r.left,e.clientY-r.top]};
const P=new Map;let moved=0;
cv.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*(e.deltaMode?30:1)*(e.ctrlKey?.012:.002)),...at(e));if(probe&&!lock)send()},{passive:false});
cv.addEventListener('pointerdown',e=>{if(e.button>0)return;cv.setPointerCapture(e.pointerId);P.set(e.pointerId,at(e));moved=0});
cv.addEventListener('pointermove',e=>{const a=at(e),o=P.get(e.pointerId);
 if(!o){if(e.pointerType!=='touch'&&!lock){probe=a;send();go()}return}
 if(P.size===1){moved+=Math.hypot(a[0]-o[0],a[1]-o[1]);if(moved>5){V.x+=a[0]-o[0];V.y+=a[1]-o[1];if(probe){probe=[probe[0]+a[0]-o[0],probe[1]+a[1]-o[1]]}}}
 else{const q=[...P].find(z=>z[0]!==e.pointerId)[1];moved=99;zoom(Math.hypot(a[0]-q[0],a[1]-q[1])/(Math.hypot(o[0]-q[0],o[1]-q[1])||1),q[0],q[1])}P.set(e.pointerId,a);go()});
// Un clic ou un toucher verrouille le cercle ; un second dedans le libère.
const end=e=>{if(!P.delete(e.pointerId)||e.type!=='pointerup'||moved>5)return;const a=at(e),touch=e.pointerType==='touch';
 if(lock&&Math.hypot(a[0]-probe[0],a[1]-probe[1])<R()){lock=false;probe=touch?null:a}else{probe=a;lock=true}send();go()};
cv.addEventListener('pointerup',end);cv.addEventListener('pointercancel',end);
cv.addEventListener('pointerleave',e=>{if(e.pointerType!=='touch'&&!lock&&!P.size)release()});
nav.innerHTML=`<button data-f="1.6" aria-label="Zoomer">+</button><button data-f="0.625" aria-label="Dézoomer">−</button>`+Object.keys(VW).map(n=>`<button data-z="${n}">${n}</button>`).join('');
nav.onclick=e=>{const{z:n,f}=e.target.dataset;if(f){release();return zoom(+f,W/2,H/2)}if(!n)return;release();V=fit(VW[n]||around());go()};
const size=()=>{const r=cv.getBoundingClientRect(),w=W,h=H;if(!r.width||!r.height)return;W=r.width;H=r.height;const d=Math.min(2,devicePixelRatio||1);cv.width=W*d;cv.height=H*d;if(!w||!fitted){V=fit(around());fitted=voulu}else{V.x+=(W-w)/2;V.y+=(H-h)/2}go()};
new ResizeObserver(size).observe(cv);
return{
 // cle : ce qui décide du cadrage (la personne au centre). points : commune → {c: nombre, col}. allume : {main, all} ou null.
 montrer(cle,points,allume){dots=points;hi=allume;voulu=cle;if(W&&cle!==fitted){fitted=cle;probe=null;lock=false;V=fit(around())}go()},
 dire(html){tip.innerHTML=html;tip.hidden=!html},
 liberer:release,
};
};
