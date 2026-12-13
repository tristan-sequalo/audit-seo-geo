// gsc_extract.js
// À exécuter tel quel avec l'outil javascript_tool sur un rapport « Performances » de la
// Google Search Console (onglet Requêtes, Pages, Pays, Appareils, Jours ou Apparence),
// après avoir réglé « Lignes par page » sur 500 et fait défiler le tableau à l'écran.
// Fonctionne en mode simple et en mode « Comparer » (les colonnes Différence sont ignorées).
//
// Sortie normalisée, séparateur point virgule, décimales avec un point :
//   dim;clics;clics_prec;impr;impr_prec;ctr;ctr_prec;pos;pos_prec   (mode Comparer)
//   dim;clics;impr;ctr;pos                                         (mode simple)
// La sortie de l'outil est tronquée vers 1 000 caractères (plus tôt en lot) : lire ensuite
// window.__gsc.part(0), part(1)… (chaque partie se termine sur une fin de ligne) et
// concaténer les parties sans leur en-tête « PART i/n » dans un fichier .csv local.
(() => {
  const vis = [...document.querySelectorAll('table')].filter(t => t.offsetParent !== null && t.querySelector('tbody tr'));
  if (!vis.length) return "ERREUR : aucun tableau visible. Ouvrir un onglet du tableau (Requêtes, Pages…) et le faire défiler à l'écran.";
  const t = vis[vis.length - 1];
  const head = [...t.querySelectorAll('thead th')].map(th => th.innerText.replace(/\s+/g, ' ').trim());
  const metric = h => /^(clics|clicks)/i.test(h) ? 'clics' : /^impressions/i.test(h) ? 'impr' : /^ctr/i.test(h) ? 'ctr' : /^position/i.test(h) ? 'pos' : null;
  const period = h => /(diff[ée]rence|difference)/i.test(h) ? 'diff' : /(pr[ée]c[ée]dent|previous|avant)/i.test(h) ? 'prec' : 'cur';
  const cols = head.map((h, i) => {
    if (i === 0) return 'dim';
    const m = metric(h); if (!m) return null;
    const p = period(h);
    return p === 'diff' ? null : (p === 'prec' ? m + '_prec' : m);
  });
  const num = s => {
    s = (s || '').replace(/[\s  %]/g, '');
    if (!s || s === '—' || s === '-') return '';
    let k = 1;
    if (/k$/i.test(s)) { k = 1000; s = s.slice(0, -1); }
    if (/,/.test(s) && !/\./.test(s)) s = s.replace(',', '.'); else s = s.replace(/,/g, '');
    const v = parseFloat(s);
    return isNaN(v) ? '' : String(Math.round(v * k * 100) / 100);
  };
  const dimClean = s => {
    s = (s || '').replace(/\s+/g, ' ').trim();
    const u = s.match(/https?:\/\/\S+/);
    return u ? u[0] : (s.length > 160 ? s.slice(0, 157) + '…' : s).replace(/;/g, ',');
  };
  const header = cols.filter(c => c !== null).join(';');
  const rows = [...t.querySelectorAll('tbody tr')].map(tr => {
    const td = [...tr.querySelectorAll('td')].map(x => x.innerText);
    return cols.map((c, i) => c === null ? null : (c === 'dim' ? dimClean(td[i]) : num(td[i]))).filter(v => v !== null).join(';');
  });
  const lines = [header, ...rows];
  const chunks = []; let cur = '';
  for (const l of lines) {
    if (cur.length + l.length + 1 > 850 && cur) { chunks.push(cur); cur = ''; }
    cur += (cur ? '\n' : '') + l;
  }
  if (cur) chunks.push(cur);
  window.__gsc = { header, n: rows.length, chunks, part: i => `PART ${i + 1}/${chunks.length}\n` + chunks[i] };
  const sel = [...document.querySelectorAll('[role="tab"][aria-selected="true"]')].map(x => x.innerText.trim()).filter(Boolean).pop() || '';
  return `Onglet « ${sel} » · ${rows.length} lignes · colonnes ${header} · ${chunks.length} partie(s) : lire window.__gsc.part(0) à window.__gsc.part(${chunks.length - 1})`;
})();
