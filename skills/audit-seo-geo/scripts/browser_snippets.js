// browser_snippets.js
// Extraits à exécuter avec l'outil javascript_tool. Copier UN bloc à la fois (du commentaire
// « BLOC » jusqu'au bloc suivant). Les sorties longues sont rangées dans window.__x et se
// lisent par parties : window.__x.part(0), part(1)…

// ===== BLOC 1 : SERP Google (sur une page google.fr/search?q=…&hl=fr&gl=fr&pws=0) =====
// Renvoie le top organique, les questions « Autres questions posées » et la présence d'un aperçu IA.
(() => {
  const top = [...document.querySelectorAll('#search a h3')].map((h, i) => {
    const a = h.closest('a');
    return (i + 1) + '. ' + h.innerText.trim() + ' | ' + a.href.split('#')[0].slice(0, 110);
  }).slice(0, 12);
  const leaves = [...document.querySelectorAll('span, div')].filter(e => e.childElementCount === 0).map(e => (e.innerText || '').trim());
  const paa = [...new Set(leaves.filter(t => t.endsWith('?') && t.length > 12 && t.length < 140))].slice(0, 8);
  const body = document.body.innerText;
  const ai = /Aperçu IA|AI Overview|Vue d'ensemble de l'IA|Aperçus IA/.test(body);
  const captcha = /trafic inhabituel|unusual traffic|not a robot|pas un robot/i.test(body);
  return (captcha ? 'CAPTCHA : arrêter, ne pas le résoudre, passer par la recherche web\n' : '') +
    'TOP\n' + top.join('\n') + '\nPAA\n' + paa.join('\n') + '\nAPERCU_IA ' + ai;
})();

// ===== BLOC 2 : plan d'une page concurrente (sur la page à analyser) =====
// Titre, volume de texte, types JSON-LD, dates, auteur, plan H1 à H3, tableaux et FAQ.
(() => {
  const root = document.querySelector('main, article') || document.body;
  const words = (root.innerText.match(/\S+/g) || []).length;
  const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => {
    try { const j = JSON.parse(s.textContent); const g = j['@graph'] || (Array.isArray(j) ? j : [j]); return g.map(n => n['@type']).flat().join(','); }
    catch (e) { return 'invalide'; }
  });
  const meta = n => (document.querySelector(`meta[property="${n}"], meta[name="${n}"]`) || {}).content || '';
  const hs = [...document.querySelectorAll('h1, h2, h3')].map(h => h.tagName + ' ' + h.innerText.trim().replace(/\s+/g, ' ').slice(0, 90));
  return JSON.stringify({
    url: location.href, title: document.title, desc: meta('description').slice(0, 160), mots: words, jsonld: ld,
    publie: meta('article:published_time'), modifie: meta('article:modified_time'), auteur: meta('author'),
    tableaux: document.querySelectorAll('table').length, faq: document.querySelectorAll('details, [itemtype*="FAQ"]').length,
    plan: hs.slice(0, 45)
  });
})();

// ===== BLOC 3 : contrôle du site en ligne (à lancer sur une page du site audité) =====
// Trouve le sitemap (lignes Sitemap du robots.txt, sinon /sitemap.xml, /sitemap_index.xml,
// /wp-sitemap.xml), suit les index de sitemaps (WordPress, Yoast, Rank Math, Shopify…), puis
// pour chaque URL : statut HTTP, redirection, title, longueur de la description, canonique,
// meta robots, nombre de H1 et de blocs JSON-LD. Même origine uniquement. Au delà de MAX URL,
// échantillon réparti entre les sous sitemaps. Lire ensuite window.__x.part(0)…
(async () => {
  const MAX = 150, MAX_SM = 40;
  const get = async p => { try { const r = await fetch(p, { cache: 'no-store' }); return r.ok ? await r.text() : ''; } catch (e) { return ''; } };
  const locs = t => [...t.matchAll(/<loc>\s*(?:<!\[CDATA\[)?\s*([^<\s\]]+)/g)].map(m => m[1].replace(/&amp;/g, '&'));
  const same = u => { try { const x = new URL(u, location.origin); return x.origin === location.origin ? x.pathname + x.search : null; } catch (e) { return null; } };
  const rob = await get('/robots.txt');
  const declared = [...rob.matchAll(/^\s*sitemap:\s*(\S+)/gim)].map(m => same(m[1])).filter(Boolean);
  let starts = [];
  for (const p of declared) if (/<(urlset|sitemapindex)/.test(await get(p))) starts.push(p);
  if (!starts.length) for (const p of ['/sitemap.xml', '/sitemap_index.xml', '/wp-sitemap.xml']) if (/<(urlset|sitemapindex)/.test(await get(p))) { starts = [p]; break; }
  if (!starts.length) return 'Aucun sitemap trouvé (robots.txt, /sitemap.xml, /sitemap_index.xml, /wp-sitemap.xml) : le signaler comme problème critique.';
  const groups = [], seen = new Set(); let skipped = 0, capped = 0;
  const walk = async (p, depth) => {
    if (seen.has(p)) return;
    if (groups.length >= MAX_SM) { capped++; return; }
    seen.add(p);
    const t = await get(p);
    if (/<sitemapindex/.test(t)) {
      for (const s of locs(t)) { const q = same(s); if (!q || /\.gz$/i.test(q) || depth >= 2) { skipped++; continue; } await walk(q, depth + 1); }
    } else groups.push([p, locs(t)]);
  };
  for (const s of starts) await walk(s, 0);
  const total = groups.reduce((n, g) => n + g[1].length, 0);
  const per = Math.max(1, Math.floor(MAX / Math.max(1, groups.length)));
  const urls = total <= MAX ? groups.flatMap(g => g[1]) : groups.flatMap(g => g[1].slice(0, per)).slice(0, MAX);
  const out = ['statut;url;finale;title_len;title;desc_len;canonique_ok;robots;h1;jsonld'];
  for (const u of urls) {
    const path = same(u);
    if (!path) { out.push('AUTRE_ORIGINE;' + u + ';;;;;;;;'); continue; }
    try {
      const r = await fetch(path, { cache: 'no-store' });
      const h = await r.text();
      const d = new DOMParser().parseFromString(h, 'text/html');
      const can = (d.querySelector('link[rel="canonical"]') || {}).href || '';
      const t = (d.querySelector('title') || {}).textContent || '';
      const desc = ((d.querySelector('meta[name="description"]') || {}).content || '');
      const rb = ((d.querySelector('meta[name="robots"]') || {}).content || '');
      out.push([r.status, u, r.redirected ? r.url : '', t.length, t.replace(/;/g, ',').trim().slice(0, 70), desc.length,
        can.replace(/\/$/, '') === u.replace(/\/$/, '') ? 'oui' : ('non:' + can), rb, d.querySelectorAll('h1').length,
        d.querySelectorAll('script[type="application/ld+json"]').length].join(';'));
    } catch (e) { out.push('ERR;' + u + ';;;;;;;;'); }
  }
  for (const p of ['/robots.txt', '/llms.txt', '/page-qui-n-existe-pas-' + Date.now()]) {
    try { const r = await fetch(p, { cache: 'no-store' }); out.push(r.status + ';' + location.origin + p + ';;;;;;;;'); } catch (e) { out.push('ERR;' + p + ';;;;;;;;'); }
  }
  const chunks = []; let cur = '';
  for (const l of out) { if (cur.length + l.length > 850 && cur) { chunks.push(cur); cur = ''; } cur += (cur ? '\n' : '') + l; }
  if (cur) chunks.push(cur);
  window.__x = { chunks, part: i => `PART ${i + 1}/${chunks.length}\n` + chunks[i] };
  return `Départ ${starts.join(', ')} · ${groups.length} sitemap(s) lus${skipped ? ', ' + skipped + ' ignoré(s) (autre domaine, .gz ou trop profond)' : ''}${capped ? ', ' + capped + ' non lus (au delà de MAX_SM)' : ''} · ${total} URL dans les sitemaps lus · ${urls.length} contrôlées${total > MAX ? ' (échantillon réparti)' : ''} · ${chunks.length} partie(s) : lire window.__x.part(0)…`;
})();

// ===== BLOC 4 : redirections de domaine (sur n'importe quelle page du site) =====
// Vérifie que http, www et l'URL en .html convergent vers une seule version (fetch en mode manuel :
// statut 0 et type « opaqueredirect » signifient qu'une redirection existe).
(async () => {
  const host = location.hostname.replace(/^www\./, '');
  const tests = [`http://${host}/`, `https://www.${host}/`, `${location.origin}/index.html`];
  const out = [];
  for (const u of tests) {
    try { const r = await fetch(u, { redirect: 'manual', mode: 'no-cors' }); out.push(`${u} -> type ${r.type} statut ${r.status}`); }
    catch (e) { out.push(`${u} -> erreur réseau (souvent : pas de version ${u.startsWith('http:') ? 'http' : 'www'} ou blocage CORS, vérifier à la main)`); }
  }
  return out.join('\n');
})();
