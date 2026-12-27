// Images des actes : vignettes dans la fiche, et visionneuse plein écran (molette, pincement, glisser).
const Actes = (() => {
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
  const css = document.createElement('style');
  css.textContent = `.actes{margin:0;padding:0;list-style:none;display:grid;gap:14px;counter-reset:src}
.actes li{display:grid;grid-template-columns:auto minmax(0,1fr);column-gap:8px;align-content:start;font-size:15px}
.actes li>b{grid-row:1/span 4;min-width:2.2em;color:var(--mute);font-weight:600}
.actes li>:not(b){grid-column:2;min-width:0;overflow-wrap:anywhere}
.actes .vues{display:flex;gap:6px;margin:6px 0 2px}
.actes .vues button{flex:1;min-width:0;padding:0;height:96px;border:1px solid #59646a;border-radius:8px;overflow:hidden;background:#15191c}
.actes img{width:100%;height:100%;object-fit:cover;display:block}
#side .actes p{margin:4px 0 0;font-size:13px;opacity:.8;cursor:pointer;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}
#side .actes p.tout{display:block}
.ref{display:inline-block;min-width:26px;padding:3px 4px;margin:0;font-size:13px;line-height:1.3;color:var(--mute);text-decoration:none;text-align:center;border-radius:5px}
#side a.ref{color:var(--mute)}
.ref:hover,.ref:focus-visible{background:#46525a;color:var(--ink)}
@media(pointer:coarse){.ref{min-width:32px;padding:7px 5px}}
#bulle{position:fixed;z-index:20;margin:0;max-width:260px;padding:6px 10px;border-radius:8px;background:#f1f3f2;color:#15191c;font-size:13px;line-height:1.35;box-shadow:0 6px 20px #0008;pointer-events:none}
#acte{position:fixed;inset:0;width:100%;height:100%;max-width:none;max-height:none;margin:0;padding:0;border:0;background:#0d1012;color:#f1f3f2;overflow:hidden}
#acte[open]{display:grid;grid-template-rows:auto minmax(0,1fr)}
#acte header{display:flex;gap:6px;align-items:center;padding:6px 10px;padding-top:max(6px,env(safe-area-inset-top));font-size:14px}
#acte header{flex-wrap:wrap;justify-content:flex-end}
#acte header p{flex:1;margin:0;max-height:26vh;overflow:auto;line-height:1.35}
#acte header p strong{display:block;font-size:16px}
#acte header p span{display:block;opacity:.75;font-size:13px}
#acte header p span+span{opacity:1;margin-top:3px;max-width:100ch;cursor:pointer;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:2;overflow:hidden}
#acte header p span.tout{display:block}
@media(max-width:600px){#acte header p{flex-basis:100%}}
#acte header button,#acte header a{flex:none;min-width:44px;height:44px;padding:0 10px;display:grid;place-items:center;border:1px solid #59646a;border-radius:8px;color:inherit;text-decoration:none}
#acte header button:disabled{opacity:.3}
#acte div{position:relative;overflow:hidden;touch-action:none;cursor:grab}
#acte div img{position:absolute;left:0;top:0;transform-origin:0 0;max-width:none;user-select:none;-webkit-user-drag:none}`;
  document.head.append(css);
  let extraits = {}, vignettes = null, demandees = false;
  const vignette = f => vignettes?.[f] ? `src="data:image/webp;base64,${vignettes[f]}"` : '';
  // Un seul fichier pour toutes les vignettes, demandé à la première fiche qui montre un acte.
  const charger = () => {
    if (demandees) return;
    demandees = true;
    fetch('vignettes.json').then(r => r.json()).then(x => {
      vignettes = x;
      for (const i of document.querySelectorAll('img[data-t]')) if (x[i.dataset.t]) i.src = 'data:image/webp;base64,' + x[i.dataset.t];
    }).catch(() => { demandees = false; });
  };
  fetch('extraits.json').then(r => r.json()).then(x => { extraits = x; }).catch(() => {});
  const d = document.createElement('dialog');
  d.id = 'acte';
  d.setAttribute('aria-label', 'Acte');
  d.innerHTML = `<header><p></p><button data-a="prec" aria-label="Acte précédent">‹</button><button data-a="suiv" aria-label="Acte suivant">›</button><button data-a="moins" aria-label="Réduire">−</button><button data-a="plus" aria-label="Agrandir">+</button><a target="_blank" rel="noopener">Source</a><button data-a="fermer" aria-label="Fermer">×</button></header><div><img alt=""></div>`;
  document.body.append(d);
  const txt = d.querySelector('p'), lien = d.querySelector('a'), zone = d.querySelector('div'), img = zone.querySelector('img');
  let liste = [], i = 0, z = 1, x = 0, y = 0, min = 1, courante = [];
  const pose = () => { img.style.transform = `translate(${x}px,${y}px) scale(${z})`; };
  const cadrer = () => {
    const W = zone.clientWidth, H = zone.clientHeight;
    min = Math.min(W / img.naturalWidth, H / img.naturalHeight) || 1;
    z = min; x = (W - img.naturalWidth * z) / 2; y = (H - img.naturalHeight * z) / 2; pose();
  };
  const borner = () => {
    const W = zone.clientWidth, H = zone.clientHeight, w = img.naturalWidth * z, h = img.naturalHeight * z;
    x = w <= W ? (W - w) / 2 : Math.min(0, Math.max(W - w, x));
    y = h <= H ? (H - h) / 2 : Math.min(0, Math.max(H - h, y));
  };
  const zoom = (f, X = zone.clientWidth / 2, Y = zone.clientHeight / 2) => {
    const n = Math.min(4, Math.max(min, z * f));
    x = X - (X - x) * n / z; y = Y - (Y - y) * n / z; z = n; borner(); pose();
  };
  const voir = k => {
    i = k; const a = liste[i];
    const texte = [...new Set(a.titres.map(t => extraits[a.f]?.[t] || extraits[a.premiere]?.[t]).filter(Boolean))].join(' ');
    txt.innerHTML = `<strong>${esc([a.qui, ...a.noms].join(' · '))}${a.pages > 1 ? `, page ${a.page} sur ${a.pages}` : ''}</strong><span>${esc(a.titres.join(' ; '))}</span>${texte ? `<span>${esc(texte)}</span>` : ''}`;
    lien.href = /^https:/.test(a.url) ? a.url : '#';
    img.style.visibility = 'hidden'; img.src = `actes/${a.f}.webp`;
    d.querySelector('[data-a=prec]').disabled = !i;
    d.querySelector('[data-a=suiv]').disabled = i === liste.length - 1;
  };
  img.onload = () => { img.style.visibility = ''; cadrer(); };
  img.onerror = () => { txt.textContent = "Image indisponible ici. Le lien « Source » mène à l'acte."; };
  addEventListener('resize', () => d.open && img.complete && cadrer());
  d.addEventListener('click', e => {
    // L'extrait se déplie d'un toucher, et l'image se recadre dans la place qui reste.
    const s = e.target.closest('header p span + span');
    if (s) { s.classList.toggle('tout'); cadrer(); return; }
    const a = e.target.closest('[data-a]')?.dataset.a;
    if (a === 'fermer') d.close();
    else if (a === 'prec') voir(i - 1);
    else if (a === 'suiv') voir(i + 1);
    else if (a) zoom(a === 'plus' ? 1.5 : 1 / 1.5);
  });
  // Les raccourcis de la roue ne doivent pas agir derrière la visionneuse.
  d.addEventListener('keydown', e => {
    e.stopPropagation();
    if (e.key === 'ArrowLeft' && i) voir(i - 1);
    else if (e.key === 'ArrowRight' && i < liste.length - 1) voir(i + 1);
    else if (e.key === '+' || e.key === '=') zoom(1.5);
    else if (e.key === '-') zoom(1 / 1.5);
    else if (e.key === '0') cadrer();
  });
  zone.addEventListener('wheel', e => {
    e.preventDefault();
    const b = zone.getBoundingClientRect();
    zoom(Math.exp(-e.deltaY * (e.deltaMode ? 30 : 1) * (e.ctrlKey ? .012 : .002)), e.clientX - b.left, e.clientY - b.top);
  }, { passive: false });
  const doigts = new Map;
  const ou = e => { const b = zone.getBoundingClientRect(); return [e.clientX - b.left, e.clientY - b.top]; };
  zone.addEventListener('pointerdown', e => { e.preventDefault(); zone.setPointerCapture(e.pointerId); doigts.set(e.pointerId, ou(e)); });
  zone.addEventListener('pointermove', e => {
    const o = doigts.get(e.pointerId); if (!o) return;
    const n = ou(e), autre = [...doigts].find(v => v[0] !== e.pointerId)?.[1];
    doigts.set(e.pointerId, n);
    if (autre) {
      x += (n[0] - o[0]) / 2; y += (n[1] - o[1]) / 2;
      zoom(Math.hypot(n[0] - autre[0], n[1] - autre[1]) / (Math.hypot(o[0] - autre[0], o[1] - autre[1]) || 1), (n[0] + autre[0]) / 2, (n[1] + autre[1]) / 2);
    } else { x += n[0] - o[0]; y += n[1] - o[1]; borner(); pose(); }
  });
  for (const t of ['pointerup', 'pointercancel']) zone.addEventListener(t, e => doigts.delete(e.pointerId));
  zone.addEventListener('dblclick', e => { z > min * 1.05 ? cadrer() : zoom(Math.max(2.5, 1 / min * .8), ...ou(e)); });
  // La bulle d'un renvoi : le libellé de l'acte, au survol et au clavier.
  const bulle = document.createElement('p');
  bulle.id = 'bulle'; bulle.setAttribute('role', 'tooltip'); bulle.hidden = true;
  document.body.append(bulle);
  const montrer = e => {
    const r = e.target.closest?.('.ref');
    bulle.hidden = !r || e.pointerType === 'touch';
    if (bulle.hidden) return;
    bulle.textContent = r.getAttribute('aria-label');
    const b = r.getBoundingClientRect();
    bulle.style.left = Math.max(8, Math.min(innerWidth - bulle.offsetWidth - 8, b.left + b.width / 2 - bulle.offsetWidth / 2)) + 'px';
    bulle.style.top = (b.top > bulle.offsetHeight + 8 ? b.top - bulle.offsetHeight - 6 : b.bottom + 6) + 'px';
  };
  addEventListener('pointerover', montrer);
  addEventListener('focusin', montrer);
  for (const t of ['focusout', 'scroll', 'pointerdown']) addEventListener(t, () => { bulle.hidden = true; }, true);
  addEventListener('click', e => {
    e.target.closest('.actes p')?.classList.toggle('tout');
    const b = e.target.closest('[data-vue]'); if (!b) return;
    bulle.hidden = true;
    liste = courante; d.showModal(); voir(Math.max(0, liste.findIndex(a => a.f === b.dataset.vue)));
  });
  return {
    // Les sources d'une fiche, numérotées dans l'ordre où la fiche les cite : ref() d'abord, liste() à la fin.
    fiche(p) {
      const num = new Map;
      const rang = k => { if (!num.has(k)) num.set(k, num.size + 1); return num.get(k); };
      const nom = k => p.src[k][3] || p.src[k][0];
      const ref = ks => (ks || []).map(k => [rang(k), k]).sort((a, b) => a[0] - b[0]).map(([n, k]) => {
        const [, url, fs] = p.src[k], dit = `aria-label="${esc(nom(k))}"`;
        return fs ? `<button class="ref" data-vue="${fs[0]}" ${dit}>[${n}]</button>`
          : `<a class="ref" href="${esc(url)}" target="_blank" rel="noopener" ${dit}>[${n}]</a>`;
      }).join('');
      const liste = () => {
        const an = s => +((s[3] || s[0]).match(/\b1[5-9]\d\d\b|\b20\d\d\b/)?.[0] || 9999);
        p.src.map((s, k) => k).filter(k => !num.has(k)).sort((a, b) => an(p.src[a]) - an(p.src[b])).forEach(rang);
        const vus = new Map; courante = [];
        const items = [...num].map(([k, n]) => {
          const [titre, url, fs, court] = p.src[k];
          (fs || []).forEach((f, page) => {
            let a = vus.get(f);
            if (!a) courante.push(a = vus.set(f, { qui: [p.given, p.sur].filter(Boolean).join(' '), premiere: fs[0], titres: [], noms: [], url, f, page: page + 1, pages: fs.length }).get(f));
            a.titres.push(titre);
            if (court && !a.noms.includes(court)) a.noms.push(court);
          });
          const texte = fs && extraits[fs[0]]?.[titre];
          return `<li><b>[${n}]</b>${court ? `<strong>${esc(court)}</strong>` : ''}<a href="${esc(url)}" target="_blank" rel="noopener">${esc(titre)}</a>${fs ? `<div class="vues">${fs.map(f => `<button data-vue="${f}"><img ${vignette(f)} data-t="${f}" alt="${esc(court || titre)}"></button>`).join('')}</div>` : ''}${texte ? `<p>${esc(texte)}</p>` : ''}</li>`;
        });
        if (vus.size) charger();
        return items.length ? `<h3>Sources et actes</h3><ol class="actes">${items.join('')}</ol>` : '';
      };
      return { ref, liste };
    }
  };
})();
