#!/usr/bin/env python3
"""Audit SEO et GEO statique d'un site livré en fichiers (dossier ou zip).

Contrôle chaque page HTML (balises, titres, canonique, robots, Hn, images,
Open Graph, JSON-LD, FAQ visible, volume de texte, liens) puis le site entier
(liens cassés, pages orphelines, doublons, sitemap, robots.txt et robots IA,
llms.txt, redirections Netlify, clé IndexNow, flux RSS, page 404).

Usage :
  python3 site_audit.py <dossier|site.zip> [--base-url https://exemple.com]
         [--md audit.md] [--json audit.json] [--forbid-dashes]

Sans dépendance externe (Pillow optionnel pour la taille des images OG).
"""
import argparse, html, json, os, re, sys, tempfile, zipfile
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse, unquote

AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
           "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot", "Googlebot"]
SEV_W = {"critique": 15, "alerte": 5, "opportunite": 1}
CATS = ["Indexation", "Balises", "Contenu", "Maillage", "Données structurées", "Médias", "GEO"]
UTILITY = re.compile(r"(^|/)(404|mentions-legales|politique-de-confidentialite|cgu|cgv|legal|privacy|merci|thank-you)(\.html)?/?$", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = None; self._in_title = False
        self.meta = {}; self.links = []; self.lang = None
        self.headings = []; self._h = None
        self.imgs = []; self.anchors = []; self._a = None
        self.ld = []; self._ld = None
        self.text = []; self._skip = 0; self._main = 0; self.main_text = []
        self.summaries = 0; self.ids = set(); self.scripts = []; self.styles = []
        self._pre = 0; self.prose = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if "id" in a: self.ids.add(a["id"])
        if tag == "html": self.lang = a.get("lang")
        elif tag == "title": self._in_title = True; self.title = ""
        elif tag == "meta":
            k = (a.get("name") or a.get("property") or a.get("http-equiv") or "").lower()
            if k: self.meta[k] = a.get("content", "")
            if "charset" in a: self.meta["charset"] = a["charset"]
        elif tag == "link": self.links.append(a)
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"): self._h = [tag, ""]
        elif tag == "img": self.imgs.append(a)
        elif tag == "a": self._a = [a, ""]
        elif tag == "script":
            if a.get("type", "").lower() == "application/ld+json": self._ld = ""
            else:
                self._skip += 1
                if a.get("src"): self.scripts.append(a["src"])
        elif tag in ("style", "noscript", "svg", "template"): self._skip += 1
        elif tag in ("main", "article"): self._main += 1
        elif tag == "summary": self.summaries += 1
        elif tag in ("pre", "code"): self._pre += 1

    def handle_endtag(self, tag):
        if tag == "title": self._in_title = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._h:
            self.headings.append((self._h[0], re.sub(r"\s+", " ", self._h[1]).strip())); self._h = None
        elif tag == "a" and self._a:
            self.anchors.append((self._a[0], re.sub(r"\s+", " ", self._a[1]).strip())); self._a = None
        elif tag == "script":
            if self._ld is not None: self.ld.append(self._ld); self._ld = None
            elif self._skip: self._skip -= 1
        elif tag in ("style", "noscript", "svg", "template") and self._skip: self._skip -= 1
        elif tag in ("main", "article") and self._main: self._main -= 1
        elif tag in ("pre", "code") and self._pre: self._pre -= 1

    def handle_data(self, d):
        if self._ld is not None: self._ld += d; return
        if self._in_title: self.title += d
        if self._skip: return
        if self._h is not None: self._h[1] += d
        if self._a is not None: self._a[1] += d
        self.text.append(d)
        if not self._pre: self.prose.append(d)
        if self._main: self.main_text.append(d)


def words(chunks):
    return len(re.findall(r"\w+", " ".join(chunks)))


def load_site(src):
    if os.path.isfile(src) and src.lower().endswith(".zip"):
        tmp = tempfile.mkdtemp(prefix="site_audit_")
        with zipfile.ZipFile(src) as z:
            z.extractall(tmp)
        entries = [e for e in os.listdir(tmp) if not e.startswith(("__MACOSX", "."))]
        root = os.path.join(tmp, entries[0]) if len(entries) == 1 and os.path.isdir(os.path.join(tmp, entries[0])) else tmp
        return root
    return src


def parse_redirects(root):
    rules = {}
    p = os.path.join(root, "_redirects")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8", errors="ignore"):
            line = line.split("#")[0].strip()
            parts = line.split()
            if len(parts) >= 2:
                rules[parts[0].rstrip("/") or "/"] = (parts[1], parts[2] if len(parts) > 2 else "301")
    return rules


def file_to_path(rel, clean):
    rel = rel.replace(os.sep, "/")
    if rel == "index.html": return "/"
    if rel.endswith("/index.html"): return "/" + rel[:-len("index.html")]
    if rel.endswith(".html"): return "/" + (rel[:-5] if clean else rel)
    return "/" + rel


def resolve(root, path):
    """Retourne le fichier local servi pour un chemin d'URL, ou None."""
    path = unquote(path.split("#")[0].split("?")[0])
    if path in ("", "/"): return "index.html" if os.path.exists(os.path.join(root, "index.html")) else None
    p = path.lstrip("/")
    cands = [p, p + ".html", p.rstrip("/") + "/index.html", p.rstrip("/") + ".html"]
    for c in cands:
        if c and os.path.isfile(os.path.join(root, c)): return c
    return None


def read_text(path):
    try:
        if path.endswith(".gz"):
            import gzip
            return gzip.open(path, "rt", encoding="utf-8", errors="ignore").read()
        return open(path, encoding="utf-8", errors="ignore").read()
    except OSError:
        return ""


SITEMAP_NAMES = ["/sitemap.xml", "/sitemap_index.xml", "/wp-sitemap.xml", "/sitemap-index.xml"]


def load_sitemaps(root, robots_txt):
    """Trouve les sitemaps (lignes Sitemap du robots.txt, sinon noms courants) et suit les index
    de sitemaps sur deux niveaux. Renvoie (fichier de départ, URL des pages, fichiers lus,
    sitemaps déclarés mais introuvables, présence de lastmod)."""
    declared = [urlparse(l.split(":", 1)[1].strip()).path for l in robots_txt.splitlines()
                if l.strip().lower().startswith("sitemap:") and ":" in l]
    exists = lambda p: bool(p) and os.path.isfile(os.path.join(root, p.lstrip("/")))
    starts = [p for p in dict.fromkeys(declared) if exists(p)]
    missing = [p for p in dict.fromkeys(declared) if not exists(p)]
    if not starts:
        fb = next((p for p in SITEMAP_NAMES if exists(p)), None)
        starts = [fb] if fb else []
    urls, files, seen, flags = [], [], set(), {"lastmod": False}

    def walk(path, depth):
        if path in seen: return
        seen.add(path)
        if not exists(path):
            missing.append(path); return
        t = read_text(os.path.join(root, path.lstrip("/"))); files.append(path)
        flags["lastmod"] = flags["lastmod"] or "<lastmod>" in t
        locs = [html.unescape(x) for x in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\s\]]+)", t)]
        if "<sitemapindex" in t:
            for l in locs:
                if depth < 2: walk(urlparse(l).path, depth + 1)
        else:
            urls.extend(locs)

    for s in starts: walk(s, 0)
    return (starts[0].lstrip("/") if starts else None), urls, files, missing, flags["lastmod"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--base-url")
    ap.add_argument("--md")
    ap.add_argument("--json")
    ap.add_argument("--forbid-dashes", action="store_true", help="signale les tirets de ponctuation dans le texte visible")
    a = ap.parse_args()
    root = load_site(a.src)
    issues = []

    def add(sev, cat, msg, where=""):
        issues.append({"severite": sev, "categorie": cat, "message": msg, "ou": where})

    html_files = []
    for d, _, fs in os.walk(root):
        if "/." in d.replace(root, "") or "node_modules" in d: continue
        for f in fs:
            if f.endswith(".html"): html_files.append(os.path.relpath(os.path.join(d, f), root))
    html_files.sort()
    redirects = parse_redirects(root)

    pages = {}
    for rel in html_files:
        p = Page()
        try:
            p.feed(open(os.path.join(root, rel), encoding="utf-8", errors="ignore").read())
        except Exception as ex:
            add("critique", "Balises", f"HTML illisible : {ex}", rel); continue
        pages[rel] = p

    # base url
    base = a.base_url
    if not base:
        home = pages.get("index.html")
        can = next((l.get("href") for l in (home.links if home else []) if "canonical" in l.get("rel", "")), None)
        if can: base = "{0.scheme}://{0.netloc}".format(urlparse(can))
    rb_txt = read_text(os.path.join(root, "robots.txt"))
    sm_rel, sm_urls, sm_files, sm_missing, sm_lastmod = load_sitemaps(root, rb_txt)
    if not base and sm_urls:
        m = re.match(r"https?://[^/]+", sm_urls[0])
        if m: base = m.group(0)
    base = (base or "https://exemple.com").rstrip("/")
    host = urlparse(base).netloc
    canon_all = [l.get("href", "") for p in pages.values() for l in p.links if "canonical" in l.get("rel", "")]
    clean = sum(1 for c in canon_all if c.endswith(".html")) < max(1, len(canon_all)) / 2

    info = {}
    for rel, p in pages.items():
        expected = base + file_to_path(rel, clean)
        can = next((l.get("href") for l in p.links if "canonical" in l.get("rel", "")), None)
        robots = p.meta.get("robots", "").lower()
        noindex = "noindex" in robots or rel == "404.html"
        url = can if (can and can.startswith("http")) else expected
        utility = bool(UTILITY.search(rel))
        mw = words(p.main_text) if p.main_text else words(p.text)
        ld_types, ld_ok, faq_q, art = [], True, 0, {}
        for blk in p.ld:
            try:
                j = json.loads(blk)
            except Exception as ex:
                ld_ok = False; add("critique", "Données structurées", f"JSON-LD invalide ({str(ex)[:60]})", rel); continue
            nodes = j.get("@graph", [j]) if isinstance(j, dict) else j
            for n in nodes if isinstance(nodes, list) else [nodes]:
                if not isinstance(n, dict): continue
                t = n.get("@type"); t = t if isinstance(t, list) else [t]
                ld_types += [x for x in t if x]
                if "FAQPage" in t: faq_q += len(n.get("mainEntity", []) or [])
                if any(x in ("Article", "BlogPosting", "NewsArticle", "TechArticle") for x in t): art = n
        info[rel] = dict(url=url, expected=expected, canonical=can, noindex=noindex, utility=utility, title=(p.title or "").strip(),
                         desc=p.meta.get("description", "").strip(), h1=[h for t, h in p.headings if t == "h1"], words=mw,
                         ld=sorted(set(ld_types)), inlinks=set(), out_int=0, out_ext=0)
        I = info[rel]
        where = rel
        # Indexation
        if noindex:
            if "viewport" not in p.meta: add("critique", "Balises", "Meta viewport absente (mobile)", where)
            continue
        if not can: add("alerte", "Indexation", "Balise canonique absente", where)
        elif not can.startswith("http"): add("alerte", "Indexation", f"Canonique relative : {can}", where)
        elif can.rstrip("/") != expected.rstrip("/") and not noindex:
            add("alerte", "Indexation", f"Canonique vers une autre URL : {can}", where)
        if "nofollow" in robots and not noindex: add("alerte", "Indexation", "Meta robots nofollow", where)
        if not p.lang: add("alerte", "Balises", "Attribut lang absent sur <html>", where)
        if "viewport" not in p.meta: add("critique", "Balises", "Meta viewport absente (mobile)", where)
        if noindex: continue
        # Balises
        t = I["title"]
        if not t: add("critique", "Balises", "Balise title absente ou vide", where)
        elif len(t) > 65: add("alerte", "Balises", f"Title trop long ({len(t)} car.) : {t}", where)
        elif len(t) < 30 and not utility: add("opportunite", "Balises", f"Title court ({len(t)} car.) : {t}", where)
        d = I["desc"]
        if not d: add("alerte", "Balises", "Meta description absente", where)
        elif len(d) > 165: add("opportunite", "Balises", f"Meta description longue ({len(d)} car.)", where)
        elif len(d) < 70 and not utility: add("opportunite", "Balises", f"Meta description courte ({len(d)} car.)", where)
        for k in ("og:title", "og:description", "og:image", "og:url"):
            if k not in p.meta: add("opportunite", "Balises", f"{k} absent", where)
        if "twitter:card" not in p.meta: add("opportunite", "Balises", "twitter:card absent", where)
        ogi = p.meta.get("og:image", "")
        if ogi and urlparse(ogi).netloc in ("", host) and not resolve(root, urlparse(ogi).path):
            add("alerte", "Médias", f"Image og:image introuvable : {ogi}", where)
        # Hn
        if len(I["h1"]) == 0: add("alerte", "Contenu", "Aucun H1", where)
        elif len(I["h1"]) > 1: add("alerte", "Contenu", f"{len(I['h1'])} balises H1", where)
        lv = [int(h[0][1]) for h in p.headings]
        for x, y in zip(lv, lv[1:]):
            if y > x + 1: add("opportunite", "Contenu", f"Saut de niveau de titre (h{x} vers h{y})", where); break
        if any(not h for _, h in p.headings): add("opportunite", "Contenu", "Balise de titre vide", where)
        if not utility and mw < 300: add("alerte", "Contenu", f"Contenu mince ({mw} mots)", where)
        # Images
        noalt = [i.get("src", "")[:60] for i in p.imgs if "alt" not in i]
        if noalt: add("alerte", "Médias", f"{len(noalt)} image(s) sans attribut alt : {', '.join(noalt[:3])}", where)
        nodim = [i for i in p.imgs if not (i.get("width") and i.get("height"))]
        if nodim: add("opportunite", "Médias", f"{len(nodim)} image(s) sans width/height (CLS)", where)
        for i in p.imgs:
            s = i.get("src", "")
            if s and not s.startswith(("http", "data:")) and not resolve(root, urljoin("/" + rel, s)):
                add("critique", "Médias", f"Image introuvable : {s}", where)
        # Données structurées
        if not p.ld and not utility: add("alerte", "Données structurées", "Aucune donnée structurée JSON-LD", where)
        if art:
            if not art.get("dateModified"): add("opportunite", "Données structurées", "Article sans dateModified", where)
            au = art.get("author")
            if not au: add("alerte", "Données structurées", "Article sans author", where)
            elif isinstance(au, dict) and au.get("@type") == "Person" and not au.get("sameAs"):
                add("opportunite", "GEO", "Auteur Person sans sameAs (profil public)", where)
            elif isinstance(au, dict) and au.get("@type") == "Organization":
                add("opportunite", "GEO", "Article signé par l'organisation, pas par une personne", where)
        if faq_q and p.summaries and abs(faq_q - p.summaries) > 0:
            add("alerte", "Données structurées", f"FAQPage : {faq_q} questions balisées pour {p.summaries} visibles", where)
        if faq_q and not p.summaries and "?" not in " ".join(h for _, h in p.headings):
            add("alerte", "Données structurées", "FAQPage balisée sans FAQ visible", where)
        # Assets
        for s in p.scripts + [l.get("href", "") for l in p.links if "stylesheet" in l.get("rel", "")]:
            if s and not s.startswith(("http", "//", "data:")) and not resolve(root, urljoin("/" + rel, s)):
                add("critique", "Balises", f"Ressource introuvable : {s}", where)
        # Tirets
        if a.forbid_dashes:
            txt = html.unescape(" ".join(p.prose))
            hits = re.findall(r".{0,25}(?:\s-\s|–|—).{0,25}", txt)
            hits = [h for h in hits if not re.search(r"\d\s-\s\d", h)]
            if hits: add("alerte", "Contenu", f"{len(hits)} tiret(s) de ponctuation, ex. « {hits[0].strip()} »", where)

    # Liens
    path_to_rel = {}
    for rel in pages: path_to_rel[file_to_path(rel, clean).rstrip("/") or "/"] = rel
    broken, to_redirect = [], []
    for rel, p in pages.items():
        seen = set()
        for att, txt in p.anchors:
            h = att.get("href", "")
            if not h or h.startswith(("mailto:", "tel:", "javascript:", "data:")): continue
            if h.startswith("#"):
                if h[1:] and h[1:] not in p.ids: add("alerte", "Maillage", f"Ancre interne introuvable : {h}", rel)
                continue
            u = urlparse(urljoin(base + file_to_path(rel, clean), h))
            if u.netloc and u.netloc != host:
                info[rel]["out_ext"] += 1
                if att.get("target") == "_blank" and "noopener" not in att.get("rel", "") and "noreferrer" not in att.get("rel", ""):
                    add("opportunite", "Maillage", f"Lien externe target=_blank sans rel=noopener : {h[:60]}", rel)
                continue
            path = u.path or "/"
            tgt = resolve(root, path)
            if tgt:
                info[rel]["out_int"] += 1
                if tgt in info and tgt != rel and tgt not in seen:
                    info[tgt]["inlinks"].add(rel); seen.add(tgt)
                continue
            key = path.rstrip("/") or "/"
            if key in redirects: to_redirect.append((rel, h)); continue
            broken.append((rel, h))
    for rel, h in broken: add("critique", "Maillage", f"Lien interne cassé : {h}", rel)
    for rel, h in to_redirect[:30]: add("opportunite", "Maillage", f"Lien vers une URL redirigée : {h}", rel)

    idx = {r: i for r, i in info.items() if not i["noindex"]}
    for rel, I in idx.items():
        if rel == "index.html": continue
        if not I["inlinks"]: add("alerte", "Maillage", "Page orpheline (aucun lien interne entrant)", rel)
        elif len(I["inlinks"]) == 1 and not I["utility"]: add("opportunite", "Maillage", "Un seul lien interne entrant", rel)
        if I["out_int"] < 3 and not I["utility"]: add("opportunite", "Maillage", f"Peu de liens internes sortants ({I['out_int']})", rel)
    for field, lab in (("title", "Title"), ("desc", "Meta description")):
        seen = {}
        for rel, I in idx.items():
            if I[field]: seen.setdefault(I[field], []).append(rel)
        for v, rs in seen.items():
            if len(rs) > 1: add("alerte", "Balises", f"{lab} en double : « {v[:70]} »", ", ".join(rs))

    # Sitemap : lignes Sitemap du robots.txt, sinon sitemap.xml, sitemap_index.xml, wp-sitemap.xml ; index suivis
    if not sm_files:
        add("critique", "Indexation", "Aucun sitemap trouvé (lignes Sitemap du robots.txt, sitemap.xml, sitemap_index.xml, wp-sitemap.xml)", "/")
    else:
        for m in sm_missing: add("critique", "Indexation", f"Sitemap déclaré mais absent des fichiers : {m}", sm_rel)
        if not sm_lastmod: add("opportunite", "Indexation", "Sitemap sans lastmod", sm_rel)
        from collections import Counter
        for u, n in Counter(sm_urls).items():
            if n > 1: add("alerte", "Indexation", f"URL en double dans le sitemap : {u}", sm_rel)
        url_to_rel = {I["url"].rstrip("/"): r for r, I in info.items()}
        for u in dict.fromkeys(sm_urls):
            r = url_to_rel.get(u.rstrip("/")) or resolve(root, urlparse(u).path)
            if not r: add("critique", "Indexation", f"URL du sitemap sans page : {u}", sm_rel)
            elif r in info and info[r]["noindex"]: add("critique", "Indexation", f"Page noindex dans le sitemap : {u}", sm_rel)
            elif r in info and info[r]["url"].rstrip("/") != u.rstrip("/"):
                add("alerte", "Indexation", f"URL du sitemap différente de la canonique : {u} vs {info[r]['url']}", sm_rel)
        smset = {u.rstrip("/") for u in sm_urls}
        for rel, I in idx.items():
            if I["url"].rstrip("/") not in smset: add("alerte", "Indexation", f"Page indexable absente du sitemap : {I['url']}", rel)

    # robots.txt
    rb = os.path.join(root, "robots.txt")
    bots = {}
    if not os.path.exists(rb):
        add("alerte", "Indexation", "robots.txt absent", "/")
    else:
        txt = rb_txt
        groups, cur_agents, in_rules = {}, [], False
        for line in txt.splitlines():
            line = line.split("#")[0].strip()
            if not line or ":" not in line: continue
            k, v = [x.strip() for x in line.split(":", 1)]
            k = k.lower()
            if k == "user-agent":
                if in_rules: cur_agents, in_rules = [], False
                cur_agents.append(v.lower()); groups.setdefault(v.lower(), [])
            elif k in ("disallow", "allow"):
                in_rules = True
                for ag in cur_agents: groups[ag].append((k, v))
        star = groups.get("*", [])
        if ("disallow", "/") in star: add("critique", "Indexation", "robots.txt bloque tout le site (Disallow: /)", "robots.txt")
        if "sitemap:" not in txt.lower(): add("opportunite", "Indexation", "robots.txt sans ligne Sitemap", "robots.txt")
        for b in AI_BOTS:
            rules = groups.get(b.lower())
            if rules is None: bots[b] = "autorisé (règle générale)" if ("disallow", "/") not in star else "bloqué (règle générale)"
            else: bots[b] = "bloqué" if ("disallow", "/") in rules else "autorisé"
        blocked = [b for b, s in bots.items() if s.startswith("bloqué")]
        if blocked: add("alerte", "GEO", f"Robots IA ou moteurs bloqués : {', '.join(blocked)} (vérifier que c'est voulu)", "robots.txt")

    # llms.txt
    llms_cov = None
    lp = os.path.join(root, "llms.txt")
    if not os.path.exists(lp):
        add("opportunite", "GEO", "llms.txt absent", "/")
    else:
        lt = open(lp, encoding="utf-8", errors="ignore").read()
        miss = [I["url"] for r, I in idx.items() if not I["utility"] and I["url"].rstrip("/") not in lt and I["url"] not in lt]
        llms_cov = round(100 * (1 - len(miss) / max(1, len([1 for I in idx.values() if not I["utility"]]))))
        for u in miss[:15]: add("opportunite", "GEO", f"Page absente de llms.txt : {u}", "llms.txt")

    # Home : entités
    home = pages.get("index.html")
    if home:
        ht = info["index.html"]["ld"]
        if not any(t in ht for t in ("Organization", "ProfessionalService", "LocalBusiness", "Corporation")):
            add("alerte", "GEO", "Pas de schéma Organization sur l'accueil", "index.html")
        if "WebSite" not in ht: add("opportunite", "Données structurées", "Pas de schéma WebSite sur l'accueil", "index.html")
        blob = " ".join(home.ld)
        if '"sameAs"' not in blob: add("opportunite", "GEO", "Organisation sans sameAs (LinkedIn, annuaires)", "index.html")
        if not any("alternate" in l.get("rel", "") and re.search("rss|atom", l.get("type", "")) for l in home.links):
            add("opportunite", "Indexation", "Pas de flux RSS ou Atom déclaré (aide la découverte des nouvelles pages)", "index.html")

    # Redirections .html et 404
    if clean:
        nored = [r for r, I in idx.items() if r.endswith(".html") and r != "index.html" and not r.endswith("/index.html")
                 and ("/" + r) not in redirects]
        if nored and os.path.exists(os.path.join(root, "_redirects")):
            add("opportunite", "Indexation", f"{len(nored)} page(s) sans redirection .html vers l'URL propre : {', '.join(nored[:5])}", "_redirects")
    if not os.path.exists(os.path.join(root, "404.html")): add("opportunite", "Indexation", "Pas de page 404 personnalisée", "/")

    # Clé IndexNow
    indexnow = None
    for f in os.listdir(root):
        if re.fullmatch(r"[A-Za-z0-9-]{8,128}\.txt", f) and f not in ("robots.txt", "llms.txt"):
            c = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read().strip()
            if c == f[:-4]: indexnow = c
    if not indexnow: add("opportunite", "Indexation", "Pas de fichier de clé IndexNow à la racine (notification Bing, Yandex, Seznam, Naver)", "/")

    # Images lourdes
    big = []
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith((".jpg", ".jpeg", ".png", ".webp", ".gif")):
                fp = os.path.join(d, f); sz = os.path.getsize(fp)
                if sz > 300_000: big.append((os.path.relpath(fp, root), sz))
    for f, sz in sorted(big, key=lambda x: -x[1])[:10]:
        add("opportunite", "Médias", f"Image lourde ({sz // 1024} Ko) : {f}", f)

    # Scores
    scores = {}
    for c in CATS:
        pen = sum(SEV_W[i["severite"]] for i in issues if i["categorie"] == c)
        scores[c] = max(0, 100 - pen)
    overall = round(sum(scores.values()) / len(scores))
    cnt = {s: sum(1 for i in issues if i["severite"] == s) for s in SEV_W}

    pages_out = []
    for rel, I in sorted(info.items(), key=lambda x: x[1]["url"]):
        pages_out.append({"fichier": rel, "url": I["url"], "indexable": not I["noindex"], "title": I["title"], "title_len": len(I["title"]),
                          "desc_len": len(I["desc"]), "h1": len(I["h1"]), "mots": I["words"], "liens_entrants": len(I["inlinks"]),
                          "liens_internes_sortants": I["out_int"], "liens_externes": I["out_ext"], "schemas": I["ld"]})
    out = {"site": base, "racine": root, "pages_html": len(pages), "pages_indexables": len(idx), "urls_sitemap": len(sm_urls), "sitemaps_lus": sm_files,
           "score_global": overall, "scores": scores, "compteurs": cnt, "robots_ia": bots, "llms_couverture_pct": llms_cov,
           "cle_indexnow": indexnow, "url_propres": clean, "problemes": issues, "pages": pages_out}
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    md = [f"# Audit technique de {base}", "",
          f"Pages HTML : {len(pages)} · indexables : {len(idx)} · URL du sitemap : {len(sm_urls)} · clé IndexNow : {'oui' if indexnow else 'non'}",
          f"Score global : **{overall}/100** · critiques : {cnt['critique']} · alertes : {cnt['alerte']} · opportunités : {cnt['opportunite']}", "",
          "| Catégorie | Score |", "|---|---|"] + [f"| {c} | {s}/100 |" for c, s in scores.items()]
    if bots:
        md += ["", "Robots : " + " · ".join(f"{b} {s}" for b, s in bots.items())]
    if llms_cov is not None: md += [f"Couverture llms.txt : {llms_cov} % des pages indexables"]
    for sev, lab in (("critique", "Critiques (à corriger)"), ("alerte", "Alertes"), ("opportunite", "Opportunités")):
        rows = [i for i in issues if i["severite"] == sev]
        md += ["", f"## {lab} ({len(rows)})"] + [f"- [{i['categorie']}] {i['message']} ({i['ou']})" for i in rows[:200]]
    md += ["", "## Pages", "", "| URL | title | desc | H1 | mots | entrants | sortants | schémas |", "|---|---|---|---|---|---|---|---|"]
    for p in pages_out:
        if p["indexable"]:
            md.append(f"| {p['url'].replace(base, '') or '/'} | {p['title_len']} | {p['desc_len']} | {p['h1']} | {p['mots']} | {p['liens_entrants']} | {p['liens_internes_sortants']} | {', '.join(p['schemas'])} |")
    text = "\n".join(md) + "\n"
    if a.md: open(a.md, "w", encoding="utf-8").write(text)
    print(f"Score {overall}/100 | critiques {cnt['critique']} | alertes {cnt['alerte']} | opportunités {cnt['opportunite']} | pages {len(pages)} | indexables {len(idx)}")
    if not a.md and not a.json: print(text)


if __name__ == "__main__":
    main()
