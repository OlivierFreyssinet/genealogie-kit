// Arbre avec cousins : une ligne par génération, ce que la mise en page « relatives » de Topola ne garantit pas.
// Les ancêtres montent au-dessus de la racine ; les frères et sœurs d'un père vont à sa gauche, ceux d'une mère à sa droite,
// et leurs enfants sur les lignes du dessous.
const H = 112, V = 44, ECART = 16, COUPLE = 2;
const TEINTES = ['#ffffdd', '#ffeedd', '#ffdddd', '#ffddee', '#ffddff', '#eeddff', '#ddddff', '#ddeeff', '#ddffff', '#ddffee', '#ddffdd', '#eeffdd'];
const depth = n => 31 - Math.clz32(n);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const court = s => s ? s.replace(/^vers /, 'v. ').replace(/^avant /, 'av. ').replace(/^après /, 'ap. ') : '';
const crayon = document.createElement('canvas').getContext('2d');
const large = (t, gras) => { crayon.font = `${gras ? 700 : 400} 12px Arial,sans-serif`; return crayon.measureText(t).width; };
const fiches = new Map;
const fiche = p => {
  let f = fiches.get(p);
  if (!f) {
    const prenom = p.usage || p.given, lignes = [];
    if (p.b || p.bp) lignes.push('* ' + (court(p.b) || p.bp)); if (p.b && p.bp) lignes.push('   ' + p.bp);
    if (p.d || p.dp) lignes.push('+ ' + (court(p.d) || p.dp)); if (p.d && p.dp) lignes.push('   ' + p.dp);
    if (p.st === 'h') lignes.push('Hypothèse');
    const nom = [prenom, p.sur].filter(Boolean);
    fiches.set(p, f = { nom, lignes, w: Math.max(60, ...nom.map(t => large(t, 1)), ...lignes.map(t => large(t))) + 14 });
  }
  return f;
};

// Une forme : des cases, et pour chaque étage l'intervalle qu'elle occupe. Une ligne de génération `l` a deux étages :
// 2l pour ses cases, 2l + 1 pour les traits qui la relient à la ligne du dessus. Deux formes placées côte à côte
// n'ayant aucun étage en commun qui se chevauche, leurs traits ne peuvent pas se croiser.
const forme = () => ({ cases: [], etages: new Map, liens: [] });
const occuper = (f, e, x0, x1) => { const l = f.etages.get(e); if (l) { l[0] = Math.min(l[0], x0); l[1] = Math.max(l[1], x1); } else f.etages.set(e, [x0, x1]); };
const poser = c => { const f = forme(); f.cases.push(c); occuper(f, 2 * c.ligne, c.x, c.x + c.w); return f; };
const pousser = (f, dx) => { for (const c of f.cases) c.x += dx; for (const l of f.etages.values()) { l[0] += dx; l[1] += dx; } };
const unir = (a, b) => { a.cases.push(...b.cases); a.liens.push(...b.liens); for (const [e, [x0, x1]] of b.etages) occuper(a, e, x0, x1); return a; };
// Le plus petit décalage qui met `b` à droite de `a` sur tous les étages qu'ils partagent.
const apres = (a, b) => { let dx = -Infinity; for (const [e, [x0]] of b.etages) { const o = a.etages.get(e); if (o) dx = Math.max(dx, o[1] + ECART - x0); } return dx; };
const accoler = (a, b) => {
  if (!a.cases.length) return unir(a, b);
  let dx = apres(a, b);
  if (dx === -Infinity) dx = Math.max(...[...a.etages.values()].map(l => l[1])) + ECART - Math.min(...[...b.etages.values()].map(l => l[0]));
  pousser(b, dx);
  return unir(a, b);
};
const mil = c => c.x + c.w / 2;
// Un lien de famille : les parents, les enfants, et la place que prend son trait horizontal.
const relier = (f, parents, enfants, haut) => {
  f.liens.push({ parents, enfants, haut });
  const xs = [...parents, ...enfants].map(mil);
  occuper(f, 2 * enfants[0].ligne + 1, Math.min(...xs), Math.max(...xs));
};

// Les familles dont les traits se toucheraient ou se croiseraient, deux à deux.
const conflits = liens => {
  const L = liens.map(l => {
    const rang = l.enfants[0].ligne, barre = (l.haut ? 10 : 0), xs = [...l.parents, ...l.enfants].map(mil);
    // Hauteur dans l'intervalle entre deux lignes : 0 au niveau des parents, V au niveau des enfants.
    const y = V / 2 - barre;
    return { l, rang, y, x0: Math.min(...xs), x1: Math.max(...xs), v: [...l.parents.map(p => [mil(p), 0, y]), ...l.enfants.map(e => [mil(e), y, V])] };
  }).sort((a, b) => a.rang - b.rang || a.x0 - b.x0);
  const out = [];
  const coupe = (a, b) => b.v.some(([x, haut, bas]) => x > a.x0 + .5 && x < a.x1 - .5 && a.y > haut + .5 && a.y < bas - .5);
  for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length && L[j].rang === L[i].rang && L[j].x0 < L[i].x1 + .5; j++) {
    const a = L[i], b = L[j];
    if ((a.y === b.y && b.x0 < a.x1 - .5) || coupe(a, b) || coupe(b, a)) out.push([a.l, b.l]);
  }
  return out;
};

const cleDemi = c => 'demi:' + c.id;

// Aucun trait ne doit en croiser un autre. Un arbre avec tous ses cousins ne peut pas toujours être dessiné ainsi sur
// des lignes de génération : les branches de cousins qui gênent sont alors repliées, et un [+] les ouvre.
export const dessinerCousins = (g, options) => {
  const { voie, deplies = new Set } = options;
  const replies = new Set, garde = new Set;
  // Ce qu'on a ouvert à la main reste visible, avec la branche qui y mène.
  const garder = id => { if (!garde.has(id)) { garde.add(id); for (const x of options.C.get(id)?.par || []) if (typeof x === 'string') garder(x); } };
  deplies.forEach(garder);
  let tout;
  for (;;) {
    tout = placer({ ...options, replies });
    const avant = replies.size;
    for (const paire of conflits(tout.liens)) {
      // On replie de préférence une famille de cousins, la plus éloignée de la lignée choisie.
      const x = paire.map(l => l.parents[0]).find(p => !p.sosa && !voie.has(p.id) && !garde.has(p.id) && !replies.has(p.id));
      if (x) { replies.add(x.id); break; }
      // Sinon, les traits sont ceux d'ancêtres : c'est la branche de cousins la plus proche qui leur prend la place.
      const ou = mil(paire[1].parents[0]);
      const gene = tout.liens.flatMap(l => l.parents).filter(p => !p.sosa && !voie.has(p.id) && !garde.has(p.id) && !replies.has(p.id))
        .sort((a, b) => Math.abs(mil(a) - ou) - Math.abs(mil(b) - ou))[0];
      if (gene) { replies.add(gene.id); break; }
      // En dernier recours, les demi-frères et demi-sœurs, qu'un [+] sous le parent commun montre.
      const demi = paire.find(l => l.haut && !l.enfants.some(e => voie.has(e.id)) && !deplies.has(cleDemi(l.parents[0])) && !replies.has(cleDemi(l.parents[0])));
      if (demi) { replies.add(cleDemi(demi.parents[0])); break; }
    }
    if (replies.size === avant) break;
  }
  return rendre(g, tout, options);
};

const placer = ({ M, C, ouverte, replies }) => {
  const enfants = new Map;                                          // collatéral → ses enfants
  const fratrie = new Map;                                          // Sosa d'un parent → collatéraux
  const ne = p => +(/\d{4}/.exec(p.b || '')?.[0] || 0);
  for (const p of [...C.values()].sort((a, b) => ne(a) - ne(b)))
    for (const x of p.par || []) { const m = typeof x === 'number' ? fratrie : enfants; if (!m.has(x)) m.set(x, []); m.get(x).push(p); }
  const boite = (id, p, ligne, sosa) => ({ id, p, ligne, sosa, x: 0, w: fiche(p).w });

  // Un collatéral et toute sa descendance.
  const branche = (p, ligne, vus) => {
    const moi = boite(p.id, p, ligne), bas = forme(), petits = [];
    moi.enfants = (enfants.get(p.id) || []).length;
    moi.replie = replies.has(p.id);
    for (const e of moi.replie ? [] : enfants.get(p.id) || []) {
      if (vus.has(e.id)) continue;
      const b = branche(e, ligne - 1, new Set([...vus, e.id]));
      petits.push(b.moi);
      accoler(bas, b.f);
    }
    if (petits.length) moi.x = (mil(petits[0]) + mil(petits.at(-1)) - moi.w) / 2;
    const f = poser(moi);
    unir(f, bas);
    if (petits.length) relier(f, [moi], petits);
    return { moi, f };
  };

  // L'ancêtre `n` : ses frères et sœurs du côté extérieur (à gauche d'un père, à droite d'une mère), et au-dessus
  // tout ce qui vient de ses parents, ceux du père entièrement à gauche de ceux de la mère.
  // La ligne la plus basse qu'atteignent les collatéraux au-dessus de `n` (ses frères et sœurs compris).
  const fond = (n, vus = new Set) => {
    let bas = Infinity;
    if (!ouverte(n)) return bas;
    const suite = p => Math.max(0, ...(replies.has(p.id) ? [] : enfants.get(p.id) || []).filter(e => !vus.has(e.id)).map(e => { vus.add(e.id); return 1 + suite(e); }));
    for (const x of [2 * n, 2 * n + 1]) if (M.has(x)) {
      for (const p of fratrie.get(x) || []) bas = Math.min(bas, depth(n) - suite(p));
      bas = Math.min(bas, fond(x));
    }
    return bas;
  };
  // `droite` : de quel côté de son couple `n` est dessiné, donc de quel côté vont ses frères et sœurs.
  const ascendance = (n, droite) => {
    const moi = boite('S' + n, M.get(n), depth(n), n);
    const groupe = forme(), fratrieIci = [], vus = new Set;
    const parents = [2 * n, 2 * n + 1].filter(x => M.has(x));
    if (ouverte(n)) for (const x of parents) for (const p of fratrie.get(x) || []) if (!vus.has(p.id)) { vus.add(p.id); fratrieIci.push(p); }
    // Les frères et sœurs sont du côté extérieur ; un demi-frère ou une demi-sœur, du côté du parent commun.
    const demi = p => parents.length > 1 && !parents.every(x => p.par.includes(x));
    // Le parent qui a aussi des enfants d'une autre union se place à l'extérieur, pour qu'ils n'aient rien à traverser.
    const [p0, p1] = parents, autreUnion = x => fratrieIci.some(p => demi(p) && p.par.includes(x));
    // De même celui dont les neveux et cousins descendent jusqu'à la ligne de `n` : sinon ils passeraient entre `n` et ses parents.
    if (parents.length > 1) {
      const [interieur, exterieur] = droite ? [p0, p1] : [p1, p0];
      const fi = n > 1 ? fond(interieur) : 0, fe = n > 1 ? fond(exterieur) : 0;
      // Celui qui descend le plus bas va à l'extérieur ; à égalité, celui qui a une autre union.
      if (fi !== fe && Math.min(fi, fe) <= depth(n) ? fi < fe : autreUnion(interieur) && !autreUnion(exterieur)) parents.reverse();
    }
    const coteDroit = p => demi(p) ? p.par.includes(parents[1]) : droite;
    // Demi-frères repliés : on compte sur le parent commun ceux qu'on ne montre pas.
    const caches = new Map;
    const montres = fratrieIci.filter(p => {
      const x = demi(p) && parents.find(x => p.par.includes(x));
      if (!x || !replies.has('demi:S' + x)) return true;
      caches.set(x, (caches.get(x) || 0) + 1);
      return false;
    });
    const g = montres.filter(p => !coteDroit(p)), d = montres.filter(coteDroit);
    const rangee = [...g.filter(demi), ...g.filter(p => !demi(p)), null, ...d.filter(p => !demi(p)), ...d.filter(demi)];
    const tous = [], dessous = 2 * moi.ligne - 1;
    let reserve = false;
    for (const p of rangee) {
      if (!p) {
        // Le trait de l'ancêtre vers son enfant doit rester libre : aucune famille de ses frères ne passe dessous.
        const avant = groupe.etages.get(dessous), bord = avant?.[1];
        accoler(groupe, poser(moi));
        if (droite && !avant) reserve = true;
        if (droite) occuper(groupe, dessous, mil(moi), mil(moi));
        else if (bord !== undefined && mil(moi) < bord + ECART) { moi.x += bord + ECART - mil(moi); occuper(groupe, 2 * moi.ligne, moi.x, moi.x + moi.w); }
        tous.push(moi);
        continue;
      }
      const b = branche(p, depth(n), new Set([p.id]));
      tous.push(b.moi);
      if (b.f.etages.has(dessous)) reserve = false;
      accoler(groupe, b.f);
    }
    if (reserve) groupe.etages.delete(dessous);
    if (!ouverte(n) || !parents.length) return { moi, f: groupe };

    const seul = parents.length === 1, cotes = seul ? [parents[0] % 2 === 1] : [false, true];
    const hauts = parents.map((x, i) => ascendance(x, cotes[i]));
    for (const u of hauts) if (caches.has(u.moi.sosa)) u.moi.caches = caches.get(u.moi.sosa);
    const [a, b] = hauts;
    if (b) { const e = apres(a.f, b.f); pousser(b.f, e === -Infinity ? mil(a.moi) + (a.moi.w + b.moi.w) / 2 + ECART - mil(b.moi) : e); }
    // Le trait des frères et sœurs compte dans la place du groupe.
    const rang = 2 * depth(n) + 1;
    if (tous.length > 1) occuper(groupe, rang, Math.min(...tous.map(mil)), Math.max(...tous.map(mil)));
    // Le groupe se glisse entre ce qui descend du parent de gauche et de celui de droite, le plus près possible sous eux.
    const gauche = b || !cotes[0] ? a : null, droit = b || (cotes[0] ? a : null);
    let bas = gauche ? apres(gauche.f, groupe) : -Infinity;
    let haut = droit ? -apres(groupe, droit.f) : Infinity;
    if (bas > haut) { pousser(droit.f, bas - haut); haut = bas; }
    // Un parent se trouve entre les enfants de son autre union et ceux du couple, sinon leurs traits se croisent.
    const demis = e => !e.sosa && demi(e.p), ici = tous.indexOf(moi);
    const avant = tous.slice(0, ici), ensuite = tous.slice(ici + 1);
    let min = bas, max = haut;
    if (droit && ensuite.some(demis)) {
      const dernier = mil(tous.filter(e => !demis(e)).at(-1)), premier = mil(ensuite.find(demis));
      const recul = Math.max(0, bas - (mil(droit.moi) - dernier - ECART));
      pousser(droit.f, recul);
      min = Math.max(min, mil(droit.moi) - premier + ECART);
      max = Math.min(haut + recul, mil(droit.moi) - dernier - ECART);
    }
    if (gauche && avant.some(demis)) {
      const premier = mil(tous.find(e => !demis(e))), dernier = mil(avant.filter(demis).at(-1));
      const recul = Math.max(0, mil(gauche.moi) - premier + ECART - max);
      pousser(gauche.f, -recul);
      min = Math.max(bas - recul, mil(gauche.moi) - premier + ECART);
      max = Math.min(max, mil(gauche.moi) - dernier - ECART);
    }
    const voulu = hauts.reduce((t, u) => t + mil(u.moi), 0) / hauts.length - mil(moi);
    // Si la place manque, on écarte encore les parents plutôt que de laisser des cases se recouvrir.
    const dx = Math.max(min, Math.min(max, voulu)), libreG = gauche ? apres(gauche.f, groupe) : -Infinity, libreD = droit ? -apres(groupe, droit.f) : Infinity;
    if (dx < libreG) pousser(gauche.f, dx - libreG);
    if (dx > libreD) pousser(droit.f, dx - libreD);
    pousser(groupe, dx);

    const f = forme();
    for (const u of hauts) unir(f, u.f);
    unir(f, groupe);
    // Demi-frères et demi-sœurs : reliés au seul parent commun.
    const familles = new Map;
    for (const e of tous) {
      const par = e.sosa ? hauts.map(u => u.moi) : hauts.map(u => u.moi).filter(x => e.p.par.includes(x.sosa));
      const cle = par.map(x => x.sosa).join();
      if (!familles.has(cle)) familles.set(cle, { par, enfants: [] });
      familles.get(cle).enfants.push(e);
    }
    // La barre des demi-frères passe un peu plus haut, pour ne pas se confondre avec celle des frères.
    for (const x of familles.values()) if (x.par.length) relier(f, x.par, x.enfants, x.par.length < hauts.length);
    return { moi, f };
  };

  const tout = ascendance(1, false).f;
  // Les parents de la racine reviennent au-dessus de lui quand rien ne s'y oppose, pour que la souche reste lisible.
  const moi = tout.cases.find(c => c.id === 'S1');
  for (const [id, x] of [['S2', w => mil(moi) - ECART / 2 - w], ['S3', () => mil(moi) + ECART / 2]]) {
    const c = tout.cases.find(e => e.id === id), lien = tout.liens.find(l => l.enfants.includes(c));
    if (!c) continue;
    const ancien = c.x, voulu = x(c.w), a = Math.min(ancien, voulu), b = Math.max(ancien, voulu) + c.w;
    if (tout.cases.some(e => e !== c && e.ligne === c.ligne && e.x < b && a < e.x + e.w && !(e.id === 'S2' || e.id === 'S3'))) continue;
    c.x = voulu;
    const etendue = l => { const xs = [...l.parents, ...l.enfants].map(mil); return [Math.min(...xs), Math.max(...xs)]; };
    const [g0, d0] = lien ? etendue(lien) : [0, 0];
    if (lien && tout.liens.some(l => l !== lien && l.enfants[0].ligne === c.ligne && etendue(l)[0] < d0 + ECART && g0 - ECART < etendue(l)[1])) c.x = ancien;
  }
  return tout;
};

const bouton = (cle, m, y, texte) => `<g class="plier" data-c="${cle}" style="cursor:pointer"><rect x="${m - 17}" y="${y + H + 1}" width="34" height="16" rx="8" fill="#fff" stroke="#000"/><text x="${m}" y="${y + H + 13}" text-anchor="middle" font-weight="700">${texte}</text></g>`;

const rendre = (g, tout, { M, ouverte, choisi, voie, deplies = new Set }) => {
  const x0 = Math.min(...tout.cases.map(c => c.x)), x1 = Math.max(...tout.cases.map(c => c.x + c.w));
  const max = Math.max(...tout.cases.map(c => c.ligne)), min = Math.min(...tout.cases.map(c => c.ligne));
  const Y = l => (max - l) * (H + V) + 10, X = c => c.x - x0 + 10, cx = c => X(c) + c.w / 2;
  const suivi = choisi !== 'S1';
  let traits = '', forts = '', cases = '';
  // Un seul tracé par famille : chaque parent descend jusqu'à la barre, chaque enfant y monte.
  for (const { parents, enfants: petits, haut } of tout.liens) {
    const barre = Y(petits[0].ligne) - V / 2 - (haut ? 10 : 0), xs = [...parents, ...petits].map(cx);
    traits += `<path class="famille" d="M${Math.min(...xs)} ${barre}H${Math.max(...xs)}${parents.map(p => `M${cx(p)} ${Y(p.ligne) + H}V${barre}`).join('')}${petits.map(e => `M${cx(e)} ${barre}V${Y(e.ligne)}`).join('')}" fill="none" stroke="#8b969c"/>`;
    if (!suivi) continue;
    for (const e of petits) if (voie.has(e.id)) for (const p of parents) if (voie.has(p.id))
      forts += `<path d="M${cx(p)} ${Y(p.ligne) + H}V${barre}H${cx(e)}V${Y(e.ligne)}" fill="none" stroke="#54e08a" stroke-width="4"/>`;
  }
  for (const c of tout.cases) {
    const f = fiche(c.p), x = X(c), y = Y(c.ligne), m = cx(c);
    const [bord, ep] = suivi && c.id === choisi ? ['#54e08a', 6] : suivi && voie.has(c.id) ? ['#1d9d55', 3] : ['#000', 1];
    cases += `<g class="person-region" data-p="${c.id}" style="cursor:pointer"><rect x="${x}" y="${y}" width="${c.w}" height="${H}" rx="5" fill="${TEINTES[((c.ligne % 12) + 12) % 12]}" stroke="${bord}" stroke-width="${ep}"/>`
      + f.nom.map((t, i) => `<text x="${m}" y="${y + 16 + 14 * i}" text-anchor="middle" font-weight="700">${esc(t)}</text>`).join('')
      + f.lignes.map((t, i) => `<text x="${x + 7}" y="${y + 20 + 14 * (f.nom.length + i)}" xml:space="preserve">${esc(t)}</text>`).join('') + '</g>';
    if (c.sosa > 1 && (M.has(2 * c.sosa) || M.has(2 * c.sosa + 1)))
      cases += `<g class="plier" data-f="${c.sosa}" style="cursor:pointer"><rect x="${m - 8}" y="${y - 17}" width="16" height="16" rx="3" fill="#fff" stroke="#000"/><path d="M${m - 4} ${y - 9}h8${ouverte(c.sosa) ? '' : `M${m} ${y - 13}v8`}" stroke="#000" stroke-width="2"/></g>`;
    // Les enfants d'un cousin : [+] les montre, [−] les replie.
    if (c.replie || (c.enfants && deplies.has(c.id)))
      cases += bouton(c.id, m, y, c.replie ? '+' + c.enfants : '−');
    if (c.caches || (c.sosa && deplies.has(cleDemi(c)))) cases += bouton(cleDemi(c), m, y, c.caches ? '+' + c.caches : '−');
  }
  g.innerHTML = `<g font-family="Arial,sans-serif" font-size="12" fill="#000">${traits}${forts}${cases}</g>`;
  return {
    size: [x1 - x0 + 20, (max - min + 1) * (H + V) - V + 20], origin: [0, 0],
    nodes: tout.cases.map(c => ({ id: c.id, sosa: c.sosa, indiId: c.id, x: X(c), y: Y(c.ligne), bounds: { x: 0, y: 0, width: c.w, height: H } })),
  };
};
