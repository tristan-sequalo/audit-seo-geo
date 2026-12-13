#!/usr/bin/env python3
"""Statistiques Search Console pour un compte rendu SEO de type agence.

Entrées (au moins une) :
  --export DOSSIER|ZIP   export « Exporter > CSV » de la Search Console (Requêtes, Pages, Graphique/Dates,
                         Appareils, Pays, Apparence), en mode simple ou « Comparer »
  --queries, --pages, --dates, --devices, --countries, --appearance  fichiers CSV séparés
                         (format de gsc_extract.js « dim;clics;… » ou format d'export GSC)
Options :
  --brand REGEX          requêtes de marque, ex. "mamarque|ma marque"
  --clusters FICHIER     JSON ordonné {"Nom du cluster": "regex", …} ; sans fichier, regroupement automatique
  --totals "c,i,ctr,pos|c,i,ctr,pos"  totaux des cartes GSC (période en cours | précédente) si pas de fichier Dates
  --period-days 28       longueur de période pour découper la série quotidienne
  --deploys "AAAA-MM-JJ:libellé,…"   mises en ligne à annoter et à mesurer (7 jours avant/après)
  --min-impr 10          seuil d'impressions pour les listes d'opportunités
  --ctr-curve "9,4,3,2.2,1.7,1.3,1.1,0.9,0.8,0.7"  CTR repère (%) des positions 1 à 10
  --out DOSSIER          écrit stats.json et stats.md
"""
import argparse, csv, io, json, math, os, re, statistics, sys, tempfile, unicodedata, zipfile
import datetime as dt
from collections import defaultdict

# Repères 2026 : médianes hors marque SE Ranking (positions 1 à 3), positions 4 à 10 extrapolées.
DEFAULT_CURVE = [9.0, 4.0, 3.0, 2.2, 1.7, 1.3, 1.1, 0.9, 0.8, 0.7]
CURVE = list(DEFAULT_CURVE)
BUCKETS = [("1 à 3", 1, 3.49), ("4 à 10", 3.5, 10.49), ("11 à 20", 10.5, 20.49), ("21 à 50", 20.5, 50.49), ("51 et plus", 50.5, 1e9)]
MONTHS = {"janv": 1, "jan": 1, "janvier": 1, "févr": 2, "fevr": 2, "fév": 2, "feb": 2, "février": 2, "mars": 3, "mar": 3,
          "avr": 4, "apr": 4, "avril": 4, "mai": 5, "may": 5, "juin": 6, "jun": 6, "juil": 7, "jul": 7, "juillet": 7,
          "août": 8, "aout": 8, "aug": 8, "sept": 9, "sep": 9, "septembre": 9, "oct": 10, "octobre": 10, "nov": 11,
          "novembre": 11, "déc": 12, "dec": 12, "décembre": 12, "decembre": 12}
STOP = set("""a à au aux avec ce ces cet cette comment d de des du dans en est et faire il je l la le les leur leurs ma mes mon
ne nos notre ou où par pas pour qu que quel quelle quels quelles qui quoi sa se ses son sur ta tes ton un une vos votre
the of for to in and or with how what is are best vs your my on""".split())
QUESTION = re.compile(r"^(comment|pourquoi|quel|quelle|quels|quelles|combien|est[- ]ce|qu.est|que |où|ou |peut[- ]on|faut[- ]il|existe|quand|qui |how|what|why|which|can|is |are |does )|\?", re.I)


def bench(pos):
    if pos is None or pos <= 0: return None
    p = int(round(pos))
    if p <= 10: return CURVE[max(1, p) - 1]
    if p <= 20: return 0.4
    if p <= 50: return 0.1
    return 0.02


def fnum(s):
    if s is None: return None
    s = str(s).strip().replace(" ", "").replace(" ", "").replace(" ", "").replace("%", "")
    if s in ("", "—", "-", "–"): return None
    k = 1
    if s[-1:].lower() == "k": k, s = 1000, s[:-1]
    if "," in s and "." not in s: s = s.replace(",", ".")
    else: s = s.replace(",", "")
    try: return float(s) * k
    except ValueError: return None


def parse_date(s):
    s = s.strip().lower().replace(".", "")
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%Y/%m/%d", "%m/%d/%Y"):
        try: return dt.datetime.strptime(s, f).date()
        except ValueError: pass
    m = re.match(r"(\d{1,2})\s+([a-zéûô]+)\s+(\d{4})", s)
    if m and m.group(2) in MONTHS: return dt.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    m = re.match(r"([a-z]+)\s+(\d{1,2}),?\s+(\d{4})", s)
    if m and m.group(1)[:3] in MONTHS: return dt.date(int(m.group(3)), MONTHS[m.group(1)[:3]], int(m.group(2)))
    return None


def col_key(h, i):
    if i == 0: return "dim"
    x = h.strip().lower()
    m = "clics" if re.match(r"(clic|click)", x) else "impr" if x.startswith("impr") else "ctr" if x.startswith("ctr") else "pos" if x.startswith("pos") else None
    if not m: return None
    if re.search(r"diff", x): return None
    if re.search(r"_prec|pr[ée]c[ée]dent|previous|avant", x): return m + "_prec"
    return m


def read_table(path):
    raw = open(path, encoding="utf-8-sig", errors="ignore").read()
    first = raw.splitlines()[0] if raw else ""
    delim = max([";", ",", "\t"], key=lambda d: first.count(d))
    rows = list(csv.reader(io.StringIO(raw), delimiter=delim))
    if not rows: return []
    keys = [col_key(h, i) for i, h in enumerate(rows[0])]
    out = []
    for r in rows[1:]:
        if not r or not r[0].strip(): continue
        d = {}
        for k, v in zip(keys, r):
            if k == "dim": d["dim"] = v.strip()
            elif k: d[k] = fnum(v)
        for k in ("clics", "impr", "clics_prec", "impr_prec"):
            if k in d and d[k] is None: d[k] = 0.0
        out.append(d)
    return out


def find_export(path):
    """Repère les fichiers d'un export Search Console d'après l'en-tête de leur première colonne
    (les noms accentués peuvent être déformés à l'extraction du zip), puis d'après le nom."""
    root = path
    if os.path.isfile(path) and path.lower().endswith(".zip"):
        root = tempfile.mkdtemp(prefix="gsc_"); zipfile.ZipFile(path).extractall(root)
    found = {}
    rules = [("queries", r"requ|quer"), ("pages", r"page"), ("appearance", r"apparence|appearance"),
             ("devices", r"appareil|device"), ("countries", r"pays|countr"), ("dates", r"^date|jour|day")]
    for d, _, fs in os.walk(root):
        for f in fs:
            if not f.lower().endswith(".csv"): continue
            p = os.path.join(d, f)
            first = open(p, encoding="utf-8-sig", errors="ignore").readline()
            h0 = re.split(r"[;,\t]", first)[0].strip().strip('"').lower()
            n = unicodedata.normalize("NFKD", f.lower()).encode("ascii", "ignore").decode()
            kind = next((k for k, rx in rules if re.search(rx, h0)), None) or next((k for k, rx in rules if re.search(rx, n)), None)
            if kind and kind not in found: found[kind] = p
    return found


def wpos(rows, ik="impr", pk="pos"):
    s = sum((r.get(ik) or 0) for r in rows if r.get(pk))
    return round(sum((r.get(ik) or 0) * r[pk] for r in rows if r.get(pk)) / s, 1) if s else None


def agg(rows, sfx=""):
    c = sum(r.get("clics" + sfx) or 0 for r in rows); i = sum(r.get("impr" + sfx) or 0 for r in rows)
    return {"clics": int(c), "impr": int(i), "ctr": round(100 * c / i, 2) if i else 0.0, "pos": wpos(rows, "impr" + sfx, "pos" + sfx)}


def pct(a, b):
    return None if not b else round(100 * (a - b) / b, 1)


def ols(ys):
    n = len(ys)
    if n < 3: return None, None
    xs = list(range(n)); mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs); sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx if sxx else 0
    ss_tot = sum((y - my) ** 2 for y in ys); ss_res = sum((y - (my + b * (x - mx))) ** 2 for x, y in zip(xs, ys))
    return round(b, 2), round(1 - ss_res / ss_tot, 2) if ss_tot else None


def gini(vals):
    v = sorted(x for x in vals if x >= 0); n = len(v); s = sum(v)
    if n < 2 or s == 0: return None
    return round(sum((2 * (i + 1) - n - 1) * x for i, x in enumerate(v)) / (n * s), 2)


def norm_tok(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode()
    return t[:-1] if len(t) > 3 and t.endswith("s") else t


def auto_clusters(rows):
    toks = {}
    for r in rows:
        toks[r["dim"]] = [norm_tok(t) for t in re.findall(r"[a-zA-ZÀ-ÿ0-9]+", r["dim"].lower()) if t not in STOP and len(t) > 1]
    df = defaultdict(int); w = defaultdict(float)
    for r in rows:
        for t in set(toks[r["dim"]]): df[t] += 1; w[t] += r.get("impr", 0) + r.get("impr_prec", 0)
    n = max(1, len(rows)); generic = {t for t, c in df.items() if c / n > 0.25}
    out = {}
    for r in rows:
        ks = [t for t in toks[r["dim"]] if t not in generic and df[t] >= 2]
        key = max(ks, key=lambda t: w[t]) if ks else (max(toks[r["dim"]], key=lambda t: w[t]) if toks[r["dim"]] else "autres")
        out[r["dim"]] = key
    return out


def main():
    global CURVE
    ap = argparse.ArgumentParser()
    for k in ("export", "queries", "pages", "dates", "devices", "countries", "appearance", "brand", "clusters", "totals", "deploys", "out"):
        ap.add_argument("--" + k)
    ap.add_argument("--period-days", type=int, default=28)
    ap.add_argument("--min-impr", type=int, default=10)
    ap.add_argument("--ctr-curve")
    a = ap.parse_args()
    if a.ctr_curve: CURVE = [float(x) for x in a.ctr_curve.split(",")][:10]
    files = find_export(a.export) if a.export else {}
    for k in ("queries", "pages", "dates", "devices", "countries", "appearance"):
        if getattr(a, k): files[k] = getattr(a, k)
    T = {k: read_table(p) for k, p in files.items()}
    Q, P = T.get("queries", []), T.get("pages", [])
    compare = any("impr_prec" in r for r in Q + P)
    S = {"genere_le": dt.date.today().isoformat(), "fichiers": files, "mode_comparaison": compare,
         "repere_ctr": {"positions_1_10": CURVE, "source": "Médianes hors marque SE Ranking 2026 (positions 1 à 3), positions 4 à 10 extrapolées"}}
    brand = re.compile(a.brand, re.I) if a.brand else None

    # ---- Série quotidienne et totaux
    days = []
    for r in T.get("dates", []):
        d = parse_date(r["dim"])
        if d: days.append({"date": d, "clics": r.get("clics") or 0, "impr": r.get("impr") or 0, "ctr": r.get("ctr"), "pos": r.get("pos")})
    days.sort(key=lambda x: x["date"])
    n = a.period_days
    if days:
        cur, prev = days[-n:], days[-2 * n:-n]
        def tot(ds):
            c = sum(x["clics"] for x in ds); i = sum(x["impr"] for x in ds)
            sw = sum(x["impr"] for x in ds if x["pos"]); p = sum(x["impr"] * x["pos"] for x in ds if x["pos"])
            return {"clics": int(c), "impr": int(i), "ctr": round(100 * c / i, 2) if i else 0, "pos": round(p / sw, 1) if sw else None,
                    "du": ds[0]["date"].isoformat() if ds else None, "au": ds[-1]["date"].isoformat() if ds else None}
        S["totaux"] = {"periode": tot(cur), "precedente": tot(prev) if len(prev) == n else None}
        imp = [x["impr"] for x in cur]
        ma = [round(sum(z["impr"] for z in days[max(0, i - 6):i + 1]) / len(days[max(0, i - 6):i + 1]), 1) for i in range(len(days))]
        mac = [round(sum(z["clics"] for z in days[max(0, i - 6):i + 1]) / len(days[max(0, i - 6):i + 1]), 2) for i in range(len(days))]
        slope, r2 = ols(imp)
        wk = defaultdict(list)
        for x in days:
            if x["impr"] > 0: wk[x["date"].weekday()].append(x["impr"])
        allmean = statistics.mean([v for l in wk.values() for v in l]) if wk else 0
        jours = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
        jumps = sorted(((ma[i] - ma[i - 7], days[i]["date"].isoformat()) for i in range(7, len(days))), reverse=True)[:3]
        best = max(cur, key=lambda x: x["impr"]) if cur else None
        S["quotidien"] = {
            "serie": [{"date": x["date"].isoformat(), "clics": x["clics"], "impr": x["impr"], "pos": x["pos"], "mm7_impr": ma[i], "mm7_clics": mac[i]} for i, x in enumerate(days)],
            "periode": {"moyenne_impr": round(statistics.mean(imp), 1) if imp else 0, "mediane_impr": statistics.median(imp) if imp else 0,
                        "ecart_type_impr": round(statistics.pstdev(imp), 1) if len(imp) > 1 else 0,
                        "coef_variation_pct": round(100 * statistics.pstdev(imp) / statistics.mean(imp)) if imp and statistics.mean(imp) else None,
                        "pente_impr_par_jour": slope, "r2": r2,
                        "evolution_7_premiers_vs_7_derniers_pct": pct(sum(imp[-7:]), sum(imp[:7])) if len(imp) >= 14 else None,
                        "meilleur_jour": {"date": best["date"].isoformat(), "impr": best["impr"]} if best else None,
                        "jours_sans_clic": sum(1 for x in cur if x["clics"] == 0)},
            "indice_jour_semaine": {jours[k]: round(statistics.mean(v) / allmean, 2) for k, v in sorted(wk.items())} if allmean else {},
            "plus_fortes_hausses_mm7": [{"date": d, "hausse_impr_par_jour": round(v, 1)} for v, d in jumps]}
        if a.deploys:
            dep = []
            for item in a.deploys.split(","):
                ds, _, lab = item.strip().partition(":")
                lab = lab.strip() or "Mise en ligne"; d0 = parse_date(ds.strip())
                if not d0: continue
                before = [x["impr"] for x in days if 0 < (d0 - x["date"]).days <= 7]
                after = [x["impr"] for x in days if 0 <= (x["date"] - d0).days < 7]
                dep.append({"date": d0.isoformat(), "libelle": lab, "moy_impr_7j_avant": round(statistics.mean(before), 1) if before else None,
                            "moy_impr_7j_apres": round(statistics.mean(after), 1) if len(after) == 7 else None,
                            "evolution_pct": pct(statistics.mean(after), statistics.mean(before)) if before and len(after) == 7 and statistics.mean(before) else None})
            S["mises_en_ligne"] = dep
    elif a.totals:
        parts = a.totals.split("|")
        def pt(s):
            c, i, ctr, p = [fnum(x) for x in s.split(",")]
            return {"clics": int(c or 0), "impr": int(i or 0), "ctr": ctr, "pos": p}
        S["totaux"] = {"periode": pt(parts[0]), "precedente": pt(parts[1]) if len(parts) > 1 else None}
    elif P:
        S["totaux"] = {"periode": agg(P), "precedente": agg(P, "_prec") if compare else None, "note": "approximation : somme des pages"}
    if S.get("totaux") and S["totaux"].get("precedente"):
        c, p = S["totaux"]["periode"], S["totaux"]["precedente"]
        S["totaux"]["evolution"] = {"clics_pct": pct(c["clics"], p["clics"]), "impr_pct": pct(c["impr"], p["impr"]),
                                     "ctr_pts": round((c["ctr"] or 0) - (p["ctr"] or 0), 2) if c["ctr"] is not None and p["ctr"] is not None else None,
                                     "pos_ecart": round((c["pos"] or 0) - (p["pos"] or 0), 1) if c["pos"] and p["pos"] else None}

    # ---- Requêtes
    if Q:
        S["requetes"] = {"nombre": sum(1 for r in Q if r.get("impr", 0) > 0), "nombre_prec": sum(1 for r in Q if r.get("impr_prec", 0) > 0) if compare else None}
        tq = sum(r.get("impr", 0) for r in Q)
        if S.get("totaux"):
            ti = S["totaux"]["periode"]["impr"]
            S["requetes"]["part_impr_requetes_anonymisees_pct"] = round(100 * (1 - tq / ti), 1) if ti and tq <= ti else None
        if brand:
            b = [r for r in Q if brand.search(r["dim"])]; nb = [r for r in Q if not brand.search(r["dim"])]
            S["marque"] = {"marque": agg(b), "hors_marque": agg(nb), "marque_prec": agg(b, "_prec") if compare else None,
                           "hors_marque_prec": agg(nb, "_prec") if compare else None}
            hm = S["marque"]["hors_marque"]; tot_c = hm["clics"] + S["marque"]["marque"]["clics"]
            S["marque"]["part_clics_hors_marque_pct"] = round(100 * hm["clics"] / tot_c, 1) if tot_c else None
        def buckets(sfx):
            res = []
            for lab, lo, hi in BUCKETS:
                rs = [r for r in Q if r.get("pos" + sfx) and lo <= r["pos" + sfx] <= hi and r.get("impr" + sfx, 0) > 0]
                i = sum(r["impr" + sfx] for r in rs); c = sum(r.get("clics" + sfx, 0) for r in rs)
                exp = sum(r["impr" + sfx] * bench(r["pos" + sfx]) / 100 for r in rs)
                res.append({"tranche": lab, "requetes": len(rs), "impr": int(i), "clics": int(c), "ctr": round(100 * c / i, 2) if i else 0,
                            "ctr_repere": round(100 * exp / i, 2) if i else None})
            ti = sum(x["impr"] for x in res)
            for x in res: x["part_impr_pct"] = round(100 * x["impr"] / ti, 1) if ti else 0
            return res
        S["positions"] = {"periode": buckets(""), "precedente": buckets("_prec") if compare else None}
        mi = a.min_impr
        sd = []
        for r in Q:
            p, i = r.get("pos"), r.get("impr", 0)
            if p and 3.5 <= p <= 20.49 and i >= mi and not (brand and brand.search(r["dim"])):
                g = i * bench(3) / 100 - r.get("clics", 0)
                sd.append({"requete": r["dim"], "impr": int(i), "pos": p, "clics": int(r.get("clics", 0)), "clics_potentiels_pos3": round(max(0, g), 1)})
        S["position_d_attaque"] = sorted(sd, key=lambda x: -x["clics_potentiels_pos3"])[:25]
        S["gisement_clics_pos3"] = round(sum(x["clics_potentiels_pos3"] for x in sd), 1)
        low = []
        for r in Q:
            p, i = r.get("pos"), r.get("impr", 0)
            if p and p <= 10.49 and i >= mi and (r.get("ctr") or 0) < 0.5 * bench(p) and not (brand and brand.search(r["dim"])):
                low.append({"requete": r["dim"], "impr": int(i), "pos": p, "ctr": r.get("ctr") or 0, "ctr_repere": bench(p),
                            "clics_manquants": round(i * bench(p) / 100 - r.get("clics", 0), 1)})
        S["ctr_faible"] = sorted(low, key=lambda x: -x["clics_manquants"])[:20]
        if compare:
            mv = []
            for r in Q:
                d = r.get("impr", 0) - r.get("impr_prec", 0)
                dp = round(r["pos_prec"] - r["pos"], 1) if r.get("pos") and r.get("pos_prec") else None
                mv.append({"requete": r["dim"], "impr": int(r.get("impr", 0)), "impr_prec": int(r.get("impr_prec", 0)), "delta_impr": int(d),
                           "gain_position": dp, "faible_volume": max(r.get("impr", 0), r.get("impr_prec", 0)) < 20})
            S["requetes_hausses"] = sorted([m for m in mv if m["delta_impr"] > 0], key=lambda x: -x["delta_impr"])[:15]
            S["requetes_baisses"] = sorted([m for m in mv if m["delta_impr"] < 0], key=lambda x: x["delta_impr"])[:15]
            new = [m for m in mv if m["impr_prec"] == 0 and m["impr"] > 0]; lost = [m for m in mv if m["impr"] == 0 and m["impr_prec"] > 0]
            S["requetes_nouvelles"] = {"nombre": len(new), "impr": sum(m["impr"] for m in new), "top": sorted(new, key=lambda x: -x["impr"])[:10]}
            S["requetes_perdues"] = {"nombre": len(lost), "impr_prec": sum(m["impr_prec"] for m in lost), "top": sorted(lost, key=lambda x: -x["impr_prec"])[:10]}
        qs = [r for r in Q if QUESTION.search(r["dim"])]
        pr = [r for r in Q if len(r["dim"].split()) >= 9 or re.search(r"about me|question:", r["dim"], re.I)]
        S["questions"] = {"nombre": len(qs), "impr": int(sum(r.get("impr", 0) for r in qs)), "pos_moy": wpos(qs),
                          "top": [{"requete": r["dim"], "impr": int(r.get("impr", 0)), "pos": r.get("pos")} for r in sorted(qs, key=lambda x: -x.get("impr", 0))[:12]]}
        S["requetes_type_prompt"] = {"nombre": len(pr), "impr": int(sum(r.get("impr", 0) for r in pr)),
                                     "top": [{"requete": r["dim"][:140], "impr": int(r.get("impr", 0)), "pos": r.get("pos")} for r in sorted(pr, key=lambda x: -x.get("impr", 0))[:8]]}
        # Clusters
        assign = {}
        if a.clusters:
            rules = json.load(open(a.clusters, encoding="utf-8"))
            for r in Q:
                assign[r["dim"]] = next((name for name, rx in rules.items() if re.search(rx, r["dim"], re.I)), "Autres")
        else:
            assign = auto_clusters(Q)
        cl = defaultdict(list)
        for r in Q: cl[assign[r["dim"]]].append(r)
        rows = []
        for name, rs in cl.items():
            g = agg(rs); gp = agg(rs, "_prec") if compare else None
            top = max(rs, key=lambda x: x.get("impr", 0))
            rows.append({"cluster": name, "requetes": len(rs), "impr": g["impr"], "clics": g["clics"], "ctr": g["ctr"], "pos": g["pos"],
                         "impr_prec": gp["impr"] if gp else None, "requete_principale": top["dim"][:80],
                         "clics_potentiels_pos3": round(sum(max(0, x.get("impr", 0) * bench(3) / 100 - x.get("clics", 0)) for x in rs if x.get("pos") and x["pos"] > 3.5), 1)})
        ti = sum(x["impr"] for x in rows)
        for x in rows: x["part_impr_pct"] = round(100 * x["impr"] / ti, 1) if ti else 0
        S["clusters"] = {"methode": "règles fournies" if a.clusters else "automatique (terme distinctif le plus fort)",
                         "liste": sorted(rows, key=lambda x: -x["impr"])[:20]}

    # ---- Pages
    if P:
        tp = sum(r.get("impr", 0) for r in P)
        ranked = sorted(P, key=lambda r: -r.get("impr", 0))
        S["pages"] = {"nombre": sum(1 for r in P if r.get("impr", 0) > 0),
                      "concentration": {"top1_pct": round(100 * ranked[0].get("impr", 0) / tp, 1) if tp else None,
                                        "top3_pct": round(100 * sum(r.get("impr", 0) for r in ranked[:3]) / tp, 1) if tp else None,
                                        "top10_pct": round(100 * sum(r.get("impr", 0) for r in ranked[:10]) / tp, 1) if tp else None,
                                        "gini": gini([r.get("impr", 0) for r in P])},
                      "top": [{"page": r["dim"], "impr": int(r.get("impr", 0)), "clics": int(r.get("clics", 0)), "ctr": r.get("ctr"), "pos": r.get("pos"),
                               "impr_prec": int(r.get("impr_prec", 0)) if compare else None, "pos_prec": r.get("pos_prec") if compare else None}
                              for r in ranked[:20]]}
        if compare:
            newp = [r for r in P if r.get("impr_prec", 0) == 0 and r.get("impr", 0) > 0]
            old = [r for r in P if r.get("impr_prec", 0) > 0]
            S["pages"]["decomposition"] = {"impr_nouvelles_pages": int(sum(r["impr"] for r in newp)), "nombre_nouvelles_pages": len(newp),
                                           "delta_pages_existantes": int(sum(r.get("impr", 0) - r["impr_prec"] for r in old)),
                                           "note": "une page sans impression à la période précédente peut aussi être une URL qui a changé"}
            S["pages"]["en_baisse"] = [{"page": r["dim"], "impr": int(r.get("impr", 0)), "impr_prec": int(r["impr_prec"]), "pos": r.get("pos"), "pos_prec": r.get("pos_prec")}
                                       for r in sorted(old, key=lambda r: (r.get("impr", 0) - r["impr_prec"]))[:8] if (r.get("impr", 0) < r["impr_prec"] or (r.get("pos") and r.get("pos_prec") and r["pos"] > r["pos_prec"] + 3))]
        sdp = [r for r in P if r.get("pos") and 3.5 <= r["pos"] <= 20.49 and r.get("impr", 0) >= a.min_impr]
        S["pages"]["position_d_attaque"] = [{"page": r["dim"], "impr": int(r["impr"]), "pos": r["pos"], "clics": int(r.get("clics", 0)),
                                             "clics_potentiels_pos3": round(max(0, r["impr"] * bench(3) / 100 - r.get("clics", 0)), 1)}
                                            for r in sorted(sdp, key=lambda r: -r["impr"])][:15]
    for k in ("devices", "countries", "appearance"):
        rs = T.get(k)
        if rs:
            ti = sum(r.get("impr", 0) for r in rs)
            S[k] = [{"segment": r["dim"], "impr": int(r.get("impr", 0)), "clics": int(r.get("clics", 0)), "ctr": r.get("ctr"), "pos": r.get("pos"),
                     "part_impr_pct": round(100 * r.get("impr", 0) / ti, 1) if ti else 0} for r in sorted(rs, key=lambda r: -r.get("impr", 0))[:10]]

    out = a.out or "."
    os.makedirs(out, exist_ok=True)
    json.dump(S, open(os.path.join(out, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2, default=str)
    open(os.path.join(out, "stats.md"), "w", encoding="utf-8").write(to_md(S))
    t = S.get("totaux", {}).get("periode", {})
    print(f"OK · impressions {t.get('impr')} · clics {t.get('clics')} · requêtes {S.get('requetes', {}).get('nombre')} · pages {S.get('pages', {}).get('nombre')} → {out}/stats.json, stats.md")


def fmt(v, suf=""):
    if v is None: return "n.d."
    if isinstance(v, float): v = f"{v:,.1f}".replace(",", " ").replace(".", ",")
    elif isinstance(v, int): v = f"{v:,}".replace(",", " ")
    return f"{v}{suf}"


def to_md(S):
    L = ["# Statistiques Search Console", ""]
    T = S.get("totaux")
    if T:
        c, p, e = T["periode"], T.get("precedente"), T.get("evolution", {})
        L += [f"Période : {c.get('du', '')} au {c.get('au', '')}", "", "| Indicateur | Période | Précédente | Évolution |", "|---|---|---|---|",
              f"| Clics | {fmt(c['clics'])} | {fmt(p['clics']) if p else 'n.d.'} | {fmt(e.get('clics_pct'), ' %')} |",
              f"| Impressions | {fmt(c['impr'])} | {fmt(p['impr']) if p else 'n.d.'} | {fmt(e.get('impr_pct'), ' %')} |",
              f"| CTR | {fmt(c['ctr'], ' %')} | {fmt(p['ctr'], ' %') if p else 'n.d.'} | {fmt(e.get('ctr_pts'), ' pt')} |",
              f"| Position moyenne | {fmt(c['pos'])} | {fmt(p['pos']) if p else 'n.d.'} | {fmt(e.get('pos_ecart'))} |"]
    Dq = S.get("quotidien", {}).get("periode")
    if Dq:
        L += ["", f"Impressions par jour : moyenne {fmt(Dq['moyenne_impr'])}, médiane {fmt(Dq['mediane_impr'])}, écart type {fmt(Dq['ecart_type_impr'])}, "
                  f"pente {fmt(Dq['pente_impr_par_jour'])} par jour (R² {fmt(Dq['r2'])}), 7 derniers jours vs 7 premiers {fmt(Dq['evolution_7_premiers_vs_7_derniers_pct'], ' %')}."]
    M = S.get("marque")
    if M:
        L += ["", f"Marque : {M['marque']['clics']} clics, {M['marque']['impr']} impressions · hors marque : {M['hors_marque']['clics']} clics, "
                  f"{M['hors_marque']['impr']} impressions, position {fmt(M['hors_marque']['pos'])} · part des clics hors marque : {fmt(M.get('part_clics_hors_marque_pct'), ' %')}"]
    R = S.get("requetes")
    if R: L += [f"Requêtes visibles : {R['nombre']} (précédente : {R.get('nombre_prec')}) · part des impressions en requêtes anonymisées : {fmt(R.get('part_impr_requetes_anonymisees_pct'), ' %')}"]
    if S.get("positions"):
        L += ["", "## Répartition des positions (pondérée par les impressions)", "", "| Tranche | Requêtes | Impressions | Part | CTR | CTR repère |", "|---|---|---|---|---|---|"]
        for x in S["positions"]["periode"]:
            L.append(f"| {x['tranche']} | {x['requetes']} | {fmt(x['impr'])} | {fmt(x['part_impr_pct'], ' %')} | {fmt(x['ctr'], ' %')} | {fmt(x['ctr_repere'], ' %')} |")
    for key, title, cols in (("position_d_attaque", "Requêtes en position d'attaque (4 à 20)", ("requete", "impr", "pos", "clics_potentiels_pos3")),
                             ("ctr_faible", "CTR anormalement bas (top 10)", ("requete", "impr", "pos", "ctr", "clics_manquants"))):
        if S.get(key):
            L += ["", f"## {title}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
            L += ["| " + " | ".join(fmt(x[c]) if not isinstance(x[c], str) else x[c] for c in cols) + " |" for x in S[key]]
    if S.get("gisement_clics_pos3") is not None: L += ["", f"Gisement estimé si ces requêtes passaient en position 3 : {fmt(S['gisement_clics_pos3'])} clics par période."]
    if S.get("clusters"):
        L += ["", f"## Clusters ({S['clusters']['methode']})", "", "| Cluster | Requêtes | Impressions | Part | Position | Potentiel pos. 3 | Requête principale |", "|---|---|---|---|---|---|---|"]
        L += [f"| {x['cluster']} | {x['requetes']} | {fmt(x['impr'])} | {fmt(x['part_impr_pct'], ' %')} | {fmt(x['pos'])} | {fmt(x['clics_potentiels_pos3'])} | {x['requete_principale']} |" for x in S["clusters"]["liste"]]
    if S.get("pages"):
        C = S["pages"]["concentration"]
        L += ["", "## Pages", "", f"Concentration : top 1 {fmt(C['top1_pct'], ' %')}, top 3 {fmt(C['top3_pct'], ' %')}, top 10 {fmt(C['top10_pct'], ' %')}, Gini {fmt(C['gini'])}"]
        if S["pages"].get("decomposition"):
            dd = S["pages"]["decomposition"]
            L += [f"Nouvelles pages : {dd['nombre_nouvelles_pages']} pour {fmt(dd['impr_nouvelles_pages'])} impressions · variation des pages existantes : {fmt(dd['delta_pages_existantes'])}"]
        L += ["", "| Page | Impressions | Clics | Position | Impr. préc. |", "|---|---|---|---|---|"]
        L += [f"| {x['page']} | {fmt(x['impr'])} | {fmt(x['clics'])} | {fmt(x['pos'])} | {fmt(x['impr_prec'])} |" for x in S["pages"]["top"]]
    for k in ("requetes_hausses", "requetes_baisses"):
        if S.get(k):
            L += ["", "## " + ("Plus fortes hausses" if k.endswith("hausses") else "Plus fortes baisses"), "", "| Requête | Impr. | Préc. | Δ | Gain de position | Volume |", "|---|---|---|---|---|---|"]
            L += [f"| {x['requete'][:70]} | {x['impr']} | {x['impr_prec']} | {x['delta_impr']} | {fmt(x['gain_position'])} | {'faible' if x['faible_volume'] else 'ok'} |" for x in S[k]]
    if S.get("questions"):
        L += ["", f"## Requêtes formulées en question : {S['questions']['nombre']} ({fmt(S['questions']['impr'])} impressions, position {fmt(S['questions']['pos_moy'])})"]
        L += [f"- {x['requete']} · {x['impr']} impr. · pos. {fmt(x['pos'])}" for x in S["questions"]["top"]]
    if S.get("mises_en_ligne"):
        L += ["", "## Mises en ligne", ""] + [f"- {x['date']} {x['libelle']} : {fmt(x['moy_impr_7j_avant'])} → {fmt(x['moy_impr_7j_apres'])} impressions par jour ({fmt(x['evolution_pct'], ' %')})" for x in S["mises_en_ligne"]]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
