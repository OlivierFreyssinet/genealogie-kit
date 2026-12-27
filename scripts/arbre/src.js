// Onglet « Arbre » : ascendance dessinée par Topola (https://github.com/PeWu/topola, licence Apache 2.0).
// Ce fichier est la source ; site/explorateur/arbre.js en est le paquet (npm install && npm run build).
import { createChart, expanderKey } from 'topola/core';
import { createModelGraph } from 'topola/model';
import { createDetailedNodePlugin, generationScheme } from 'topola/presets';
import { select } from 'd3-selection';
import { zoom, zoomIdentity } from 'd3-zoom';
import { dessinerCousins } from './cousins.js';

const depth = n => 31 - Math.clz32(n);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const CSS = `:host{display:flex;flex-direction:column;position:relative;min-height:0}
[hidden]{display:none!important}
.barre{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid var(--line)}
.chemin{flex:1 1 240px;display:flex;overflow-x:auto;scrollbar-width:none;white-space:nowrap;align-items:center}
.chemin button{border:0;background:none;padding:0 6px;color:var(--mute);flex:none}.chemin button:last-child{color:var(--ink);font-weight:700}
.chemin button+button::before{content:"›";margin-right:10px;color:var(--mute);font-weight:400}
button[aria-pressed=true]{background:var(--ink);color:#15191c;font-weight:700}
.choix{display:flex}.choix button:first-child{border-radius:8px 0 0 8px}.choix button:last-child{border-radius:0 8px 8px 0;border-left:0}
button,select{font:inherit;color:inherit;background:var(--bg);border:1px solid #59646a;border-radius:8px;height:40px;padding:0 12px;cursor:pointer}
svg{display:block;width:100%;height:100%;cursor:grab;touch-action:none}
.cadre{flex:1;min-height:0;overflow:hidden;position:relative}
svg{-webkit-touch-callout:none;-webkit-user-select:none;user-select:none}
.fige rect,.fige .background{stroke:#fff!important;stroke-width:5px!important;stroke-dasharray:9 5}
.pin{position:absolute;left:10px;bottom:10px;display:flex;max-width:calc(100% - 20px);background:#f1f3f2;color:#15191c;border-radius:8px;box-shadow:0 6px 20px #0007}
.pin button{background:none;border:0;color:inherit;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(max-width:820px){.barre{gap:6px;padding:6px 8px}.chemin{flex-basis:100%}button,select{height:36px;padding:0 9px;font-size:14px}}
@media(pointer:coarse){[data-a=plus],[data-a=moins]{display:none}}`;

// « vers 7 août 1927 » : la date reste écrite telle qu'on l'a, en plus court.
const date = s => s ? { date: { text: s.replace(/^vers /, 'v. ').replace(/^avant /, 'av. ').replace(/^après /, 'ap. ') } } : {};
const evt = (d, lieu) => d || lieu ? { ...date(d), place: lieu } : undefined;

// Les données de Topola : une personne par numéro Sosa (« S5 ») et, avec les cousins, les collatéraux (« I3062 »).
// La famille « F5 » réunit les parents du Sosa 5 ; « G… » celle d'un parent commun avec d'autres enfants (demi-frères, cousins).
const modele = (M, cousins) => {
  const gens = new Map, fams = new Map;
  const personne = (id, p, femme, titres) => gens.set(id, { id, firstName: p.usage || p.given, lastName: p.sur, sex: femme ? 'F' : 'M', hideId: true, hideSex: true,
    birth: evt(p.b, p.bp), death: evt(p.d, p.dp), occupations: p.job ? [p.job] : undefined, titles: titres, fams: [] });
  const famille = (id, peres) => {
    let f = fams.get(id);
    if (!f) {
      f = { id, children: [] };
      for (const x of peres) { const k = gens.get(x).sex === 'F' ? 'wife' : 'husb'; f[f[k] ? (k === 'wife' ? 'husb' : 'wife') : k] = x; gens.get(x).fams.push(id); }
      fams.set(id, f);
    }
    return f;
  };
  const enfant = (f, id) => { f.children.push(id); gens.get(id).famc = f.id; };
  for (const [n, p] of M) personne('S' + n, p, n > 1 && n % 2 === 1, p.st === 'h' ? ['Hypothèse'] : undefined);
  for (const [n] of M) {
    const par = [2 * n, 2 * n + 1].filter(x => M.has(x)).map(x => 'S' + x);
    if (par.length) enfant(famille('F' + n, par), 'S' + n);
  }
  if (cousins) {
    for (const p of cousins) personne(p.id, p, p.f);
    for (const p of cousins) {
      const par = (p.par || []).map(x => typeof x === 'number' ? 'S' + x : x).filter(x => gens.has(x));
      if (!par.length) continue;
      // Mêmes deux parents qu'un ancêtre : c'est son frère ou sa sœur.
      const s = p.par.find(x => typeof x === 'number'), c = s >> 1, f = s && fams.get('F' + c);
      enfant(f && par.length === 2 && par.every(x => x === f.husb || x === f.wife) ? f : famille('G' + [...par].sort().join('-'), par), p.id);
    }
  }
  for (const p of gens.values()) if (!p.fams.length) delete p.fams;
  return { indis: [...gens.values()], fams: [...fams.values()] };
};

self.Vues.arbre = async (R, ctx, etat) => {
  const { M, nom } = await ctx.pret;
  const coll = await fetch('collateraux.json').then(r => r.ok ? r.json() : null).catch(() => null);
  const C = new Map((coll?.gens || []).map(p => [p.id, p]));
  R.innerHTML = `<style>${CSS}</style><div class="barre"><nav class="chemin" aria-label="Lignée jusqu'à la personne choisie"></nav>
<button data-a="cousins" aria-pressed="false">Cousins</button><span class="choix" hidden><button data-a="aligne">Aligné</button><button data-a="compact">Compact</button></span><button data-a="roue">Voir sur l'éventail</button><select aria-label="Nombre de générations affichées">${[3, 4, 5, 6, 7, 8].map(g => `<option value="${g}">${g} générations</option>`).join('')}</select>
<button data-a="moins" aria-label="Dézoomer">−</button><button data-a="plus" aria-label="Zoomer">+</button><button data-a="cadrer">Recadrer</button></div><div class="cadre"><svg class="fond" aria-label="Arbre des ancêtres"><g></g></svg><div class="pin" hidden></div></div>`;
  const $ = s => R.querySelector(s), svg = $('svg'), g = svg.querySelector('g'), sel = $('select');
  const existe = id => id && (id[0] === 'S' ? M.has(+id.slice(1)) : C.has(id));
  let choisi = existe(etat?.choisi) ? etat.choisi : 'S1', gens = etat?.gens || (innerWidth <= 820 ? 4 : 5), cousins = !!etat?.cousins, compact = !!etat?.compact;
  // Avec cousins, « aligné » a son propre dessin ; sinon c'est Topola.
  const aligne = () => cousins && !compact;
  let chart = null, layout = null, chemin = [], voie = new Set, inverses = new Set, deplies = new Set, plie = new Set, graph = null, data = null;
  sel.value = gens;
  const z = zoom().scaleExtent([.04, 2.5]).on('zoom', e => g.setAttribute('transform', e.transform));
  const s = select(svg).call(z).on('dblclick.zoom', null);

  // La lignée de la racine jusqu'à la personne choisie ; pour un cousin, elle monte à l'ancêtre commun puis redescend.
  const lignee = id => {
    const bas = [];
    let x = id;
    while (C.has(x)) { bas.unshift(x); const par = C.get(x).par || []; x = typeof par[0] === 'number' ? 'S' + par[0] : par[0]; }
    const n = x && x[0] === 'S' ? +x.slice(1) : 1, haut = [];
    for (let k = n; k; k >>= 1) haut.unshift('S' + k);
    return { n, ids: [...haut, ...bas] };
  };

  // Ouverte : les parents des personnes de la lignée, deux générations au-dessus de l'ancêtre choisi, ou,
  // quand c'est la racine qui est choisie, le nombre de générations demandé. Les [+] et [−] inversent.
  const auto = (c, n) => n === 1 ? depth(c) < gens - 1
    : depth(c) <= depth(n) ? n >> (depth(n) - depth(c)) === c : depth(c) - depth(n) < 2 && c >> (depth(c) - depth(n)) === n;
  const ouvertes = () => { const n = lignee(choisi).n; return c => auto(c, n) !== inverses.has('F' + c); };
  const replis = () => {
    const ouverte = ouvertes(), out = new Set;
    for (const f of data.fams) {
      if (f.id[0] !== 'F') continue;
      const c = +f.id.slice(1);
      if (ouverte(c)) continue;
      const noeud = c === 1 ? 'S1' : 'F' + (c >> 1), conjoint = c > 1 && c % 2 === 1 && M.has(c - 1);
      out.add(expanderKey(noeud, conjoint ? 'spouseParents' : 'indiParents'));
    }
    return out;
  };

  const boite = x => [x.x + layout.origin[0] + x.bounds.x, x.y + layout.origin[1] + x.bounds.y, x.bounds.width, x.bounds.height];
  // Racine choisie : tout l'arbre s'il reste lisible, sinon la racine en bas. Sinon : toute la lignée à l'écran, souche comprise.
  const cadrer = () => {
    const W = svg.clientWidth, H = svg.clientHeight;
    if (!W || !layout) return;
    if (choisi === 'S1') {
      const [w, h] = layout.size, tout = Math.min(1, W / w, H / h), k = Math.max(tout, innerWidth <= 820 ? .45 : .6);
      const moi = layout.nodes.find(x => x.indiId === 'S1' || x.spouseId === 'S1'), [bx, by, bw, bh] = moi ? boite(moi) : [w / 2, h, 0, 0];
      const x = k === tout ? (W - w * k) / 2 : W / 2 - (bx + bw / 2) * k, y = h * k <= H ? (H - h * k) / 2 : H - (by + bh) * k - 12;
      return s.call(z.transform, zoomIdentity.translate(x, y).scale(k));
    }
    // Les parents de la personne choisie sont dans le cadre aussi.
    const n = +choisi.slice(1), vus = new Set([...voie, ...(choisi[0] === 'S' ? ['S' + 2 * n, 'S' + (2 * n + 1)] : [])]);
    const b = layout.nodes.filter(x => vus.has(x.indiId) || vus.has(x.spouseId)).map(boite);
    const x0 = Math.min(...b.map(a => a[0])), y0 = Math.min(...b.map(a => a[1])), x1 = Math.max(...b.map(a => a[0] + a[2])), y1 = Math.max(...b.map(a => a[1] + a[3]));
    const k = Math.min(1, (W - 24) / (x1 - x0), (H - 24) / (y1 - y0));
    s.call(z.transform, zoomIdentity.translate((W - (x0 + x1) * k) / 2, (H - (y0 + y1) * k) / 2).scale(k));
  };

  const marques = {
    id: 'lignee',
    classifyPerson: ({ personId }) => personId === choisi && choisi !== 'S1' ? 'choisi' : voie.has(personId) && choisi !== 'S1' ? 'lignee' : undefined,
    classifyLink: ({ link }) => choisi !== 'S1' && voie.has(link.childIndiId) ? 'lignee' : undefined,
  };

  const construire = () => {
    if (chart) chart.dispose();
    chart = null;
    g.innerHTML = '';
    if (aligne()) return;
    data = modele(M, cousins && coll ? coll.gens : null);
    graph = createModelGraph(data);
    chart = createChart({
      svg: g,
      scopeId: 'ancetres',
      config: {
        graph, chart: cousins ? 'relatives' : 'hourglass', ...(cousins ? {} : { maxDescendantGenerations: 0 }), expanders: true, animate: false,
        nodePlugin: createDetailedNodePlugin({ model: graph }), schemes: [generationScheme(), marques],
        overrideCss: '{scope} .link{stroke:#8b969c}{scope} .link.lignee{stroke:#54e08a;stroke-width:4px}{scope} .lignee .frame{stroke:#1d9d55;stroke-width:3px}{scope} .choisi .frame{stroke:#54e08a;stroke-width:6px}',
        onPersonClick: ({ id }) => { if (sonde) trouve = id; else if (!tenu) choisir(id); },
        // La branche ouverte ou fermée reste sous le doigt : on compense le déplacement du reste de l'arbre.
        onExpanderClick: ({ nodeId, slot }) => {
          const key = expanderKey(nodeId, slot), ou = () => boite(layout.nodes.find(x => x.id === nodeId));
          const a = ou(), fid = familleDe(nodeId, slot);
          if (fid) inverses.has(fid) ? inverses.delete(fid) : inverses.add(fid);
          if (fid) plie = replis(); else if (!plie.delete(key)) plie.add(key);
          dessiner();
          const b = ou();
          s.call(z.transform, svg.__zoom.translate(a[0] - b[0], a[1] - b[1]));
        },
      },
    });
  };
  // La famille « F… » que replie l'expandeur d'un nœud, s'il s'agit de parents.
  const familleDe = (nodeId, slot) => {
    if (slot === 'children') return null;
    const x = layout.nodes.find(y => y.id === nodeId), id = slot === 'indiParents' ? x?.indiId : x?.spouseId;
    return id && id[0] === 'S' ? 'F' + id.slice(1) : null;
  };
  const dessiner = () => {
    layout = aligne() ? dessinerCousins(g, { M, C, ouverte: ouvertes(), choisi, voie, deplies }) : chart.update({ startIndi: 'S1', collapsed: plie }).layout;
    marquer();
  };

  // ---------- Le panneau de droite (celui de l'éventail), le survol et le verrouillage.
  let fige = null, survol = null, sonde = false, trouve = null, tenu = false, doigt = false, long = 0, depart = null;
  const personne = id => id[0] === 'S' ? M.get(+id.slice(1)) : C.get(id);
  // L'identifiant d'une case. Topola ne l'écrit pas dans la page : on lui demande par un clic « à blanc ».
  const idDe = el => {
    if (!el) return null;
    if (el.dataset.p) return el.dataset.p;
    sonde = true; trouve = null; el.dispatchEvent(new MouseEvent('click', { bubbles: true })); sonde = false;
    return trouve;
  };
  const sous = cible => cible.closest?.('g.person-region');
  const marquer = () => {
    g.querySelectorAll('.fige').forEach(e => e.classList.remove('fige'));
    if (fige) for (const e of g.querySelectorAll('g.person-region')) if (idDe(e) === fige) e.classList.add('fige');
  };

  // La fiche d'un cousin : collateraux.json n'a que son état civil et ses parents.
  const lien = x => typeof x === 'number' ? 'S' + x : x;
  const parente = p => {
    const par = p.par || [], sosa = par.filter(x => typeof x === 'number'), enfant = sosa.length && M.get(sosa[0] >> 1);
    if (enfant) return (sosa.length > 1 ? (p.f ? 'Sœur' : 'Frère') : (p.f ? 'Demi-sœur' : 'Demi-frère')) + ' de ' + nom(enfant);
    const q = par.length && personne(lien(par[0]));
    return q ? (p.f ? 'Fille' : 'Fils') + ' de ' + nom(q) : '';
  };
  const ficheCousin = id => {
    const p = C.get(id), par = p.par || [], f = p.f, prenom = p.usage || p.given;
    const ligne = x => { const q = personne(lien(x)); return `<button class="row" ${typeof x === 'number' ? `data-go="${x}"` : `data-col="${esc(x)}"`}><i style="background:#87939a"></i><span>${esc(q.usage || q.given)} <b>${esc(q.sur)}</b></span></button>`; };
    const info = [['Naissance', [p.b, p.bp].filter(Boolean).join(', ')], ['Décès', [p.d, p.dp].filter(Boolean).join(', ')]].filter(x => x[1]);
    return `<h2><span>${esc(prenom)}</span>${esc(p.sur)}</h2><p class="k">${esc(parente(p))}</p>`
      + (par.length ? `<h3>Parents</h3>${par.filter(x => personne(lien(x))).map(ligne).join('')}` : '')
      + (info.length ? `<dl>${info.map(x => `<dt>${x[0]}</dt><dd>${esc(x[1])}</dd>`).join('')}</dl>` : '');
  };
  // Comme sur l'éventail : la personne verrouillée l'emporte sur la survolée, qui l'emporte sur la choisie.
  const montrerFiche = () => {
    const id = fige || survol || choisi;
    ctx.fiche(id[0] === 'S' ? { n: +id.slice(1) } : { id, html: ficheCousin(id) });
  };
  const etiquette = () => {
    const e = $('.pin');
    e.hidden = !fige;
    e.innerHTML = fige ? `<button data-go-arbre="${fige}">Verrouillé : ${esc(nom(personne(fige)))}</button><button data-unpin aria-label="Déverrouiller">×</button>` : '';
  };
  const figer = id => {
    fige = id === fige ? null : id;
    // Le verrou d'un ancêtre est le même que sur l'éventail.
    const sosa = fige && fige[0] === 'S' ? +fige.slice(1) : 0;
    if (sosa !== ctx.verrou()) ctx.verrou(sosa);
    etiquette(); marquer(); montrerFiche();
  };

  const afficher = () => {
    const l = lignee(choisi);
    chemin = l.ids; voie = new Set(chemin);
    plie = aligne() ? new Set : replis();
    dessiner();
    $('.chemin').innerHTML = chemin.map(id => `<button data-go-arbre="${id}">${esc(id === 'S1' ? M.get(1).given : nom(id[0] === 'S' ? M.get(+id.slice(1)) : C.get(id)))}</button>`).join('');
    $('.chemin').scrollLeft = 1e5;
    $('[data-a=cousins]').setAttribute('aria-pressed', cousins);
    $('.choix').hidden = !cousins;
    $('[data-a=aligne]').setAttribute('aria-pressed', !compact);
    $('[data-a=compact]').setAttribute('aria-pressed', compact);
    cadrer();
    montrerFiche();
  };
  const choisir = id => { survol = null; choisi = id; inverses = new Set; deplies = new Set; afficher(); };

  // Dessin avec cousins : les clics passent par ici (celui de Topola a les siens).
  svg.addEventListener('click', e => {
    if (sonde || !aligne() || tenu) return;
    const plier = e.target.closest('.plier'), qui = e.target.closest('[data-p]');
    if (qui) return choisir(qui.dataset.p);
    if (!plier) return;
    const c = +plier.dataset.f, id = plier.dataset.c, ou = () => boite(layout.nodes.find(x => id ? x.id === id.replace('demi:', '') : x.sosa === c)), a = ou();
    const liste = id ? deplies : inverses, cle = id || 'F' + c;
    liste.has(cle) ? liste.delete(cle) : liste.add(cle);
    dessiner();
    const b = ou();
    if (a && b) s.call(z.transform, svg.__zoom.translate(a[0] - b[0], a[1] - b[1]));
  });
  const survoler = id => { if (id !== survol) { survol = id; montrerFiche(); } };
  svg.addEventListener('pointerover', e => { if (e.pointerType !== 'touch' && !e.buttons) survoler(idDe(sous(e.target))); });
  svg.addEventListener('pointerleave', () => survoler(null));
  // Clic droit, ou appui long au doigt : verrouille la personne.
  const lache = () => { clearTimeout(long); long = 0; };
  svg.addEventListener('pointerdown', e => {
    lache(); tenu = false; doigt = e.pointerType === 'touch';
    const el = doigt && e.isPrimary && sous(e.target);
    if (!el) return;
    depart = [e.clientX, e.clientY];
    long = setTimeout(() => { tenu = true; navigator.vibrate?.(15); figer(idDe(el)); }, 480);
  }, true);
  svg.addEventListener('pointermove', e => { if (long && Math.hypot(e.clientX - depart[0], e.clientY - depart[1]) > 10) lache(); }, true);
  for (const t of ['pointerup', 'pointercancel', 'pointerleave']) svg.addEventListener(t, lache, true);
  svg.addEventListener('contextmenu', e => {
    e.preventDefault(); e.stopPropagation();
    const id = !doigt && idDe(sous(e.target));
    if (id) figer(id);
  });
  addEventListener('keydown', e => { if (e.key === 'Escape' && fige && !R.host.hidden) figer(fige); });
  R.addEventListener('click', e => {
    const b = e.target.closest('button'), a = b?.dataset.a;
    if (b && b.dataset.unpin !== undefined) figer(fige);
    else if (b?.dataset.goArbre) choisir(b.dataset.goArbre);
    else if (a === 'cousins') { cousins = !cousins; if (!cousins && C.has(choisi)) choisi = 'S' + lignee(choisi).n; inverses = new Set; construire(); afficher(); }
    else if (a === 'aligne' || a === 'compact') { if (compact === (a === 'compact')) return; compact = !compact; inverses = new Set; construire(); afficher(); }
    else if (a === 'roue') ctx.go(lignee(choisi).n);
    else if (a === 'plus') s.call(z.scaleBy, 1.4);
    else if (a === 'moins') s.call(z.scaleBy, 1 / 1.4);
    else if (a === 'cadrer') cadrer();
  });
  sel.onchange = () => { gens = +sel.value; choisir('S1'); };
  if (!coll) $('[data-a=cousins]').hidden = true;
  if (C.has(choisi)) cousins = true;
  ctx.arbre = {
    // Depuis le panneau ou la recherche : un cousin ne se dessine qu'avec « Cousins ».
    choisir: id => { if (!existe(id)) return; if (C.has(id) && !cousins) { cousins = true; choisi = id; construire(); } choisir(id); },
    figer: id => { if (existe(id)) figer(id); },
    // Les lignes de résultat des collatéraux dont le nom convient.
    chercher: colle => [...C.values()].filter(p => colle(`${p.usage || ''} ${p.given} ${p.sur}`)).map(p => {
      const ans = [p.b, p.d].map(x => /\d{4}/.exec(x || '')?.[0]), vie = ans[0] && ans[1] ? `${ans[0]} – ${ans[1]}` : ans[0] ? `${p.f ? 'née' : 'né'} ${ans[0]}` : ans[1] ? `† ${ans[1]}` : '';
      return `<button class="row" data-col="${esc(p.id)}"><i style="background:#87939a"></i><span>${esc(p.usage || p.given)} <b>${esc(p.sur)}</b><small>${esc([parente(p), vie].filter(Boolean).join(', '))}</small></span></button>`;
    }),
  };
  // Le verrou posé sur l'éventail vaut ici aussi.
  const reprendre = () => {
    const n = ctx.verrou();
    if (n) fige = 'S' + n; else if (fige && fige[0] === 'S') fige = null;
    survol = null; etiquette(); marquer(); montrerFiche(); ctx.rechercher();
  };
  construire();
  afficher();
  reprendre();
  return { etat: () => ({ choisi, gens, cousins, compact }), montrer: reprendre, cacher: () => {} };
};
