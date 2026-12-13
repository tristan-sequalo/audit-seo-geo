#!/usr/bin/env python3
"""Notifier les moteurs des pages nouvelles ou modifiées.

Systèmes couverts :
  IndexNow  : Bing, Yandex, Seznam, Naver, Yep (un envoi est partagé entre moteurs participants)
  Bing Webmaster, API d'envoi d'URL (SubmitUrlBatch), avec clé API personnelle

Choix des URL (au moins une option) :
  --diff ANCIEN NOUVEAU   pages HTML ajoutées ou modifiées entre deux versions du site (dossiers ou zip) ;
                          l'URL est lue dans la balise canonique ; les pages noindex sont écartées
  --sitemap CHEMIN|URL [--since AAAA-MM-JJ]   URL du sitemap dont lastmod est postérieur ou égal à la date
  --urls FICHIER          une URL par ligne
  --urls-list "u1,u2"

Clé IndexNow : --key, ou détectée dans --site (fichier <clé>.txt à la racine qui contient la clé).
Envoi :
  par défaut (--dry-run) : affiche la liste, la charge utile JSON, la commande curl et les adresses GET
                           à ouvrir une par une dans le navigateur si le réseau local bloque l'API
  --send                 : POST vers https://api.indexnow.org/indexnow (et https://www.bing.com/indexnow avec --also-bing)
  --bing-api-key CLE     : ou variable BING_WEBMASTER_API_KEY, envoie aussi via l'API Bing Webmaster (quota affiché)
N'envoyer qu'après accord explicite de l'utilisateur.
"""
import argparse, hashlib, json, os, re, sys, tempfile, urllib.parse, urllib.request, zipfile

CODES = {200: "OK, URL reçues", 202: "Acceptées, validation de la clé en cours (normal au premier envoi)",
         400: "Requête invalide (format)", 403: "Clé refusée : fichier de clé absent du site ou contenu différent",
         422: "URL hors du domaine de la clé ou clé mal formée", 429: "Trop de requêtes : réessayer plus tard"}


def site_root(p):
    if os.path.isfile(p) and p.endswith(".zip"):
        t = tempfile.mkdtemp(prefix="idxn_"); zipfile.ZipFile(p).extractall(t)
        e = [x for x in os.listdir(t) if not x.startswith((".", "__MACOSX"))]
        return os.path.join(t, e[0]) if len(e) == 1 and os.path.isdir(os.path.join(t, e[0])) else t
    return p


def find_key(root):
    for f in os.listdir(root):
        if re.fullmatch(r"[A-Za-z0-9-]{8,128}\.txt", f) and f not in ("robots.txt", "llms.txt"):
            c = open(os.path.join(root, f), encoding="utf-8", errors="ignore").read().strip()
            if c == f[:-4]: return c
    return None


def html_files(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".html"):
                p = os.path.join(d, f); out[os.path.relpath(p, root)] = p
    return out


def page_url(path, base):
    s = open(path, encoding="utf-8", errors="ignore").read()
    if re.search(r'<meta[^>]+name="robots"[^>]+noindex', s, re.I): return None
    m = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', s) or re.search(r'<link[^>]+href="([^"]+)"[^>]+rel="canonical"', s)
    return m.group(1) if m else None


def from_diff(old, new):
    o, n = site_root(old), site_root(new)
    of, nf = html_files(o), html_files(n)
    h = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
    urls, added, changed = [], 0, 0
    for rel, p in sorted(nf.items()):
        if rel.endswith("404.html"): continue
        if rel not in of: kind = "nouvelle"
        elif h(of[rel]) != h(p): kind = "modifiée"
        else: continue
        u = page_url(p, None)
        if u:
            urls.append((u, kind)); added += kind == "nouvelle"; changed += kind == "modifiée"
    return urls, n


def read_sitemap(src):
    if src.startswith("http"):
        raw = urllib.request.urlopen(src, timeout=20).read()
    else:
        raw = open(src, "rb").read()
    if raw[:2] == b"\x1f\x8b":
        import gzip
        raw = gzip.decompress(raw)
    return raw.decode("utf-8", errors="ignore")


def from_sitemap(src, since, depth=0):
    """URL d'un sitemap (fichier ou adresse), index de sitemaps suivis sur deux niveaux.
    Pour un fichier local, les sous sitemaps sont cherchés dans le même dossier racine."""
    txt = read_sitemap(src)
    out = []
    if "<sitemapindex" in txt:
        for loc in re.findall(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\s\]]+)", txt):
            if depth >= 2: break
            sub = loc if src.startswith("http") else os.path.join(os.path.dirname(src), urllib.parse.urlparse(loc).path.lstrip("/"))
            try: out += from_sitemap(sub, since, depth + 1)
            except Exception as ex: print(f"Sous sitemap illisible : {loc} ({ex})", file=sys.stderr)
        return out
    for block in re.findall(r"<url>(.*?)</url>", txt, re.S):
        loc = re.search(r"<loc>\s*(?:<!\[CDATA\[)?\s*([^<\s\]]+)", block); lm = re.search(r"<lastmod>\s*([^<\s]+)", block)
        if loc and (not since or (lm and lm.group(1)[:10] >= since)): out.append((loc.group(1).replace("&amp;", "&"), "sitemap"))
    return out


def post(url, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return r.status, r.read().decode()[:300]
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:300]
    except Exception as e: return None, str(e)[:200]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diff", nargs=2); ap.add_argument("--sitemap"); ap.add_argument("--since")
    ap.add_argument("--urls"); ap.add_argument("--urls-list"); ap.add_argument("--site"); ap.add_argument("--key")
    ap.add_argument("--send", action="store_true"); ap.add_argument("--also-bing", action="store_true")
    ap.add_argument("--bing-api-key", default=os.environ.get("BING_WEBMASTER_API_KEY"))
    a = ap.parse_args()
    items, root = [], a.site and site_root(a.site)
    if a.diff:
        d, root2 = from_diff(*a.diff); items += d; root = root or root2
    if a.sitemap: items += from_sitemap(a.sitemap, a.since)
    if a.urls: items += [(l.strip(), "liste") for l in open(a.urls, encoding="utf-8") if l.strip().startswith("http")]
    if a.urls_list: items += [(u.strip(), "liste") for u in a.urls_list.split(",") if u.strip()]
    seen, urls = set(), []
    for u, k in items:
        if u not in seen: seen.add(u); urls.append((u, k))
    if not urls: sys.exit("Aucune URL à notifier.")
    key = a.key or (find_key(root) if root else None)
    host = urllib.parse.urlparse(urls[0][0]).netloc
    print(f"{len(urls)} URL à notifier pour {host} :")
    for u, k in urls: print(f"  [{k}] {u}")
    if not key:
        print("\nPas de clé IndexNow trouvée. Créer une clé (8 à 128 caractères hexadécimaux), déposer à la racine du site un fichier "
              "<clé>.txt qui contient la clé, mettre en ligne, puis relancer avec --key <clé>.")
        return
    payload = {"host": host, "key": key, "keyLocation": f"https://{host}/{key}.txt", "urlList": [u for u, _ in urls]}
    if not a.send:
        print("\nMode simulation (ajouter --send pour envoyer, après accord de l'utilisateur).")
        print("\nCharge utile IndexNow :\n" + json.dumps(payload, ensure_ascii=False, indent=2))
        print("\nCommande équivalente :\ncurl -s -o /dev/null -w '%{http_code}\\n' -X POST https://api.indexnow.org/indexnow "
              "-H 'Content-Type: application/json; charset=utf-8' -d '" + json.dumps(payload) + "'")
        print("\nSi le réseau bloque l'API, ouvrir ces adresses une par une dans le navigateur (réponse 200 ou 202 attendue) :")
        for u, _ in urls: print("  https://api.indexnow.org/indexnow?url=" + urllib.parse.quote(u, safe="") + "&key=" + key)
    else:
        ends = ["https://api.indexnow.org/indexnow"] + (["https://www.bing.com/indexnow"] if a.also_bing else [])
        for ep in ends:
            st, body = post(ep, payload)
            print(f"\n{ep} → {st} : {CODES.get(st, body)}")
            if st is None: print("Réseau bloqué : utiliser les adresses GET dans le navigateur (relancer sans --send pour les afficher).")
    if a.bing_api_key:
        site = f"https://{host}/"
        q = f"https://ssl.bing.com/webmaster/api.svc/json/GetUrlSubmissionQuota?siteUrl={urllib.parse.quote(site, safe='')}&apikey={a.bing_api_key}"
        if a.send:
            try: print("\nQuota Bing :", urllib.request.urlopen(q, timeout=20).read().decode()[:200])
            except Exception as e: print("\nQuota Bing illisible :", str(e)[:120])
            st, body = post(f"https://ssl.bing.com/webmaster/api.svc/json/SubmitUrlBatch?apikey={a.bing_api_key}", {"siteUrl": site, "urlList": [u for u, _ in urls]})
            print(f"Bing SubmitUrlBatch → {st} {body}")
        else:
            print("\nAPI Bing prête (SubmitUrlBatch) : relancer avec --send pour envoyer.")


if __name__ == "__main__":
    main()
