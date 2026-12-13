#!/usr/bin/env python3
"""Compte rendu SEO et GEO au format agence : une page HTML autonome, imprimable en PDF (A4).

Usage :
  python3 report_html.py --stats stats.json [--audit audit.json] [--spec spec.json] --out rapport.html

stats.json  : sortie de gsc_analyze.py (chiffres, séries, tableaux)
audit.json  : sortie de site_audit.py (scores et problèmes techniques), optionnel
spec.json   : le récit rédigé par l'auditeur (synthèse, constats, SERP, GEO, actions, indexation, mesure,
              sources). Voir references/08-livraison-compte-rendu.md pour le format. Optionnel.

Graphiques en SVG intégré (aucune dépendance), info-bulles au survol, tableau de données sous chaque
graphique, mise en page A4 à l'impression.
"""
import argparse, html, json, math, re

E = lambda s: html.escape(str(s if s is not None else ""), quote=True)


def nf(v, d=0, suf=""):
    if v is None or v == "": return "n.d."
    if isinstance(v, (int, float)):
        s = f"{v:,.{d}f}".replace(",", " ").replace(".", ",")
        return s + suf
    return str(v) + suf


def delta(v, unit="%", invert=False, d=0):
    if v is None: return '<span class="dl na">n.d.</span>'
    good = (v < 0) if invert else (v > 0)
    flat = abs(v) < 1e-9
    cls = "flat" if flat else ("up" if good else "down")
    arrow = "=" if flat else ("▲" if v > 0 else "▼")
    sign = "+" if v > 0 else ""
    return f'<span class="dl {cls}">{arrow} {sign}{nf(v, d)}{(" " + unit) if unit else ""}</span>'


def nice_max(m):
    """Plafond d'axe arrondi : 3 à 5 intervalles de pas 1, 2, 2,5 ou 5 × 10^k."""
    if m <= 0: return 1
    raw = m / 4; e = 10 ** math.floor(math.log10(raw)); f = raw / e
    step = (1 if f <= 1 else 2 if f <= 2 else 2.5 if f <= 2.5 else 5 if f <= 5 else 10) * e
    return step * math.ceil(m / step - 1e-9)


def ticks(top):
    raw = top / 4; e = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1; f = raw / e
    step = (1 if f <= 1 else 2 if f <= 2 else 2.5 if f <= 2.5 else 5 if f <= 5 else 10) * e
    n = int(round(top / step)); return [step * k for k in range(n + 1)]


MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def dfr(iso, long=False):
    if not isinstance(iso, str) or len(iso) < 10 or iso[4] != "-": return iso
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {MOIS[int(m) - 1]} {y}" if long else f"{d}/{m}/{y}"


def line_chart(cid, dates, series, annotations=(), height=230, width=760, ylab=""):
    L, R, T, B = 46, 14, 18, 30
    pw, ph = width - L - R, height - T - B
    n = len(dates)
    top = max([v for s in series for v in s["values"] if v is not None] + [1])
    ymax = nice_max(top * (1.18 if annotations else 1))  # marge pour le libellé des mises en ligne
    x = lambda i: L + (pw * i / max(1, n - 1))
    y = lambda v: T + ph - ph * (v / ymax)
    g = []
    for k, v in enumerate(ticks(ymax)):
        yy = y(v)
        g.append(f'<line x1="{L}" x2="{L + pw}" y1="{yy:.1f}" y2="{yy:.1f}" class="grid{" base" if k == 0 else ""}"/>'
                 f'<text x="{L - 6}" y="{yy + 4:.1f}" class="tick" text-anchor="end">{nf(v, 0 if float(v).is_integer() else 1)}</text>')
    step = max(1, n // 8)
    for i in range(0, n, step):
        d = dates[i]
        g.append(f'<text x="{x(i):.1f}" y="{T + ph + 18}" class="tick" text-anchor="middle">{d[8:10]}/{d[5:7]}</text>')
    for a in annotations:
        if a["date"] in dates:
            i = dates.index(a["date"]); xx = x(i)
            g.append(f'<line x1="{xx:.1f}" x2="{xx:.1f}" y1="{T}" y2="{T + ph}" class="annot"/>'
                     f'<text x="{xx + 4:.1f}" y="{T + 10}" class="annot-t">{E(a["libelle"])}</text>')
    for s in series:
        pts = [(x(i), y(v)) for i, v in enumerate(s["values"]) if v is not None]
        if not pts: continue
        dpath = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
        g.append(f'<path d="{dpath}" class="ln {s["cls"]}"><title>{E(s["name"])}</title></path>')
        lx, ly = pts[-1]
        if s.get("end_label"):
            g.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4" class="dot {s["cls"]}"/>')
    data = {"d": dates, "s": [{"n": s["name"], "v": s["values"], "c": s["cls"]} for s in series], "L": L, "pw": pw, "T": T, "ph": ph}
    legend = "".join(f'<span class="lg"><i class="sw {s["cls"]}"></i>{E(s["name"])}</span>' for s in series) if len(series) > 1 else ""
    rows = "".join("<tr><td>" + E(dfr(dates[i])) + "</td>" + "".join(f"<td>{nf(s['values'][i], 1 if isinstance(s['values'][i], float) else 0)}</td>" for s in series) + "</tr>" for i in range(n))
    table = f'<details class="tv"><summary>Voir les données</summary><table><thead><tr><th>Date</th>{"".join("<th>" + E(s["name"]) + "</th>" for s in series)}</tr></thead><tbody>{rows}</tbody></table></details>'
    return (f'<figure class="chart"><div class="legend">{legend}</div><div class="cwrap"><svg id="{cid}" class="lc" viewBox="0 0 {width} {height}" role="img" aria-label="{E(ylab)}" '
            f"data-chart='{E(json.dumps(data))}'>{''.join(g)}<line class=\"xh\" x1=\"0\" x2=\"0\" y1=\"{T}\" y2=\"{T + ph}\" style=\"display:none\"/></svg>"
            f'<div class="tip" style="display:none"></div></div>{table}</figure>')


def grouped_bars(cats, series, unit="%", height=230, width=760, label_first=True):
    L, R, T, B = 46, 14, 18, 34
    pw, ph = width - L - R, height - T - B
    ymax = nice_max(max([v or 0 for s in series for v in s["values"]] + [1]))
    y = lambda v: T + ph - ph * (v / ymax)
    gw = pw / len(cats); bw = min(46, (gw * 0.72 - 2 * (len(series) - 1)) / len(series))
    g = []
    for k, v in enumerate(ticks(ymax)):
        yy = y(v)
        g.append(f'<line x1="{L}" x2="{L + pw}" y1="{yy:.1f}" y2="{yy:.1f}" class="grid{" base" if k == 0 else ""}"/>'
                 f'<text x="{L - 6}" y="{yy + 4:.1f}" class="tick" text-anchor="end">{nf(v, 0 if float(v).is_integer() else 1)}</text>')
    for ci, c in enumerate(cats):
        gx = L + gw * ci + (gw - (bw * len(series) + 2 * (len(series) - 1))) / 2
        for si, s in enumerate(series):
            v = s["values"][ci] or 0
            x0 = gx + si * (bw + 2); y0 = y(v); base = T + ph; r = min(4, bw / 2, max(0, base - y0))
            p = f"M{x0:.1f},{base:.1f} V{y0 + r:.1f} Q{x0:.1f},{y0:.1f} {x0 + r:.1f},{y0:.1f} H{x0 + bw - r:.1f} Q{x0 + bw:.1f},{y0:.1f} {x0 + bw:.1f},{y0 + r:.1f} V{base:.1f} Z"
            g.append(f'<path d="{p}" class="bar {s["cls"]}"><title>{E(c)} · {E(s["name"])} : {nf(v, 1)} {unit}</title></path>')
            if si == 0 and label_first and v:
                g.append(f'<text x="{x0 + bw / 2:.1f}" y="{y0 - 5:.1f}" class="val" text-anchor="middle">{nf(v, 1)}</text>')
        g.append(f'<text x="{L + gw * ci + gw / 2:.1f}" y="{T + ph + 20}" class="tick" text-anchor="middle">{E(c)}</text>')
    legend = "".join(f'<span class="lg"><i class="sw {s["cls"]}"></i>{E(s["name"])}</span>' for s in series)
    rows = "".join("<tr><td>" + E(c) + "</td>" + "".join(f"<td>{nf(s['values'][i], 1)} {unit}</td>" for s in series) + "</tr>" for i, c in enumerate(cats))
    table = f'<details class="tv"><summary>Voir les données</summary><table><thead><tr><th></th>{"".join("<th>" + E(s["name"]) + "</th>" for s in series)}</tr></thead><tbody>{rows}</tbody></table></details>'
    return f'<figure class="chart"><div class="legend">{legend}</div><svg viewBox="0 0 {width} {height}" role="img">{"".join(g)}</svg>{table}</figure>'


def bar_table(rows, cols, bar_key, max_val=None, bar_fmt=None):
    mv = max_val or max([r.get(bar_key) or 0 for r in rows] + [1])
    th = "".join(f"<th>{E(c[1])}</th>" for c in cols)
    body = ""
    for r in rows:
        tds = ""
        for k, lab, *fm in cols:
            v = r.get(k)
            if k == bar_key:
                w = 100 * (v or 0) / mv if mv else 0
                tds += f'<td class="barcell"><span class="ib" style="width:{w:.1f}%"></span><span class="bv">{bar_fmt(v) if bar_fmt else nf(v)}</span></td>'
            else:
                tds += f"<td>{(fm[0](v) if fm else (nf(v, 1) if isinstance(v, float) else nf(v) if isinstance(v, int) else E(v)))}</td>"
        body += f"<tr>{tds}</tr>"
    return f'<table class="dt"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


def simple_table(rows, cols):
    th = "".join(f"<th>{E(lab)}</th>" for _, lab in cols)
    body = "".join("<tr>" + "".join(f"<td>{cell(r.get(k))}</td>" for k, _ in cols) + "</tr>" for r in rows)
    return f'<table class="dt"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>'


def cell(v):
    if v is None or v == "": return '<span class="note">n.d.</span>'
    if isinstance(v, bool): return "oui" if v else "non"
    if isinstance(v, str) and len(v) == 10 and v[4] == "-" and v[7] == "-": return dfr(v)
    if isinstance(v, float): return nf(v, 1)
    if isinstance(v, int): return nf(v)
    if isinstance(v, str) and v.startswith("http"): return f'<a href="{E(v)}">{E(v.split("//", 1)[-1][:70])}</a>'
    return E(v)


def short(u):
    if not isinstance(u, str): return u
    rest = u.split("//", 1)[-1]
    return "/" + rest.split("/", 1)[1] if "/" in rest else "/"


CSS = """
:root{--brand:#2F46EB;--surface:#ffffff;--page:#f6f7f9;--ink:#191919;--ink2:#5f6368;--grid:#e7e7e7;--axis:#c2c2c2;
--s1:#257de0;--s2:#f47230;--ctx:#9aa0a6;--good:#006c10;--bad:#c5221f;--border:rgba(11,11,11,.10)}
@media (prefers-color-scheme:dark){:root:where(:not([data-theme="light"])){--surface:#191919;--page:#0b0b0b;--ink:#efefef;--ink2:#9c9c9c;
--grid:#303030;--axis:#474747;--s1:#338ced;--s2:#e76624;--ctx:#6b6f74;--good:#53c556;--bad:#eb6263;--border:rgba(255,255,255,.10)}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
.wrap{max-width:900px;margin:0 auto;padding:28px 22px 60px}
.cover{background:var(--brand);color:#fff;border-radius:18px;padding:30px 30px 26px;margin-bottom:26px}
.cover .k{opacity:.8;font-size:13px;letter-spacing:.08em;text-transform:uppercase}.cover h1{margin:6px 0 8px;font-size:30px;line-height:1.15}
.cover .m{opacity:.9;font-size:14px}
section{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:22px 24px;margin:18px 0}
h2{font-size:20px;margin:0 0 12px}h3{font-size:16px;margin:18px 0 8px}p{margin:8px 0}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:6px 0 14px}
.kpi{border:1px solid var(--border);border-radius:12px;padding:12px 14px}.kpi .l{color:var(--ink2);font-size:13px}
.kpi .v{font-size:26px;font-weight:700;margin:2px 0}.kpi .p{color:var(--ink2);font-size:12.5px}
.dl{font-weight:600;font-size:13px}.dl.up{color:var(--good)}.dl.down{color:var(--bad)}.dl.flat,.dl.na{color:var(--ink2)}
ul.b{margin:6px 0 6px 18px;padding:0}ul.b li{margin:4px 0}
.chart{margin:10px 0 6px}.legend{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--ink2);margin-bottom:4px}
.lg{display:inline-flex;align-items:center;gap:6px}.sw{display:inline-block;width:14px;height:3px;border-radius:2px}
.sw.s1,.bar.s1{background:var(--s1);fill:var(--s1)}.sw.s2,.bar.s2{background:var(--s2);fill:var(--s2)}.sw.ctx{background:var(--ctx)}
svg{width:100%;height:auto;display:block;overflow:visible}.grid{stroke:var(--grid);stroke-width:1}.grid.base{stroke:var(--axis)}
.tick{fill:var(--ink2);font-size:11px;font-variant-numeric:tabular-nums}.val{fill:var(--ink);font-size:11px;font-weight:600}
.ln{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.ln.s1{stroke:var(--s1)}.ln.s2{stroke:var(--s2)}.ln.ctx{stroke:var(--ctx);stroke-width:1.2}
.dot.s1{fill:var(--s1);stroke:var(--surface);stroke-width:2}.dot.s2{fill:var(--s2);stroke:var(--surface);stroke-width:2}
.annot{stroke:var(--ink2);stroke-width:1;opacity:.55}.annot-t{fill:var(--ink2);font-size:10.5px;paint-order:stroke;stroke:var(--surface);stroke-width:3px;stroke-linejoin:round}
.xh{stroke:var(--ink2);stroke-width:1}.cwrap{position:relative}
.tip{position:absolute;top:0;pointer-events:none;background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:6px 9px;font-size:12px;box-shadow:0 4px 14px rgba(0,0,0,.12);white-space:nowrap}
details.tv{margin-top:6px;font-size:13px}details.tv summary{cursor:pointer;color:var(--ink2)}
table{border-collapse:collapse;width:100%;font-size:13.5px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--grid);vertical-align:top}
th{color:var(--ink2);font-weight:600;font-size:12.5px}td{font-variant-numeric:tabular-nums}
.barcell{position:relative;min-width:140px;white-space:nowrap}.ib{display:inline-block;height:8px;border-radius:0 4px 4px 0;background:var(--s1);vertical-align:middle;max-width:70%}
.bv{margin-left:8px}.pill{display:inline-block;font-size:12px;padding:1px 8px;border-radius:99px;border:1px solid var(--border)}
.crit{color:var(--bad);font-weight:600}.note{color:var(--ink2);font-size:13px}.two{display:grid;grid-template-columns:1fr 1fr;gap:16px}
a{color:var(--s1)}footer{color:var(--ink2);font-size:12.5px;text-align:center;margin-top:30px;line-height:1.7}.credit{font-size:11.5px}
@media (max-width:700px){.kpis{grid-template-columns:repeat(2,1fr)}.two{grid-template-columns:1fr}}
@media print{body{background:#fff;font-size:12.5px}.wrap{max-width:none;padding:0}section{break-inside:avoid-page;border:none;padding:8px 0}
.cover{-webkit-print-color-adjust:exact;print-color-adjust:exact}h2{break-after:avoid}details.tv summary{display:none}@page{size:A4;margin:14mm}}
"""

JS = """
document.querySelectorAll('svg.lc').forEach(function(sv){var D=JSON.parse(sv.getAttribute('data-chart'));var w=sv.parentNode,tip=w.querySelector('.tip'),xh=sv.querySelector('.xh');
var n=D.d.length;function at(e){var r=sv.getBoundingClientRect(),vb=sv.viewBox.baseVal,sx=(e.clientX-r.left)*vb.width/r.width;var i=Math.round((sx-D.L)/D.pw*(n-1));return Math.max(0,Math.min(n-1,i));}
sv.addEventListener('mousemove',function(e){var i=at(e),vb=sv.viewBox.baseVal,x=D.L+D.pw*i/Math.max(1,n-1);xh.setAttribute('x1',x);xh.setAttribute('x2',x);xh.style.display='';
var dd=D.d[i].split('-'),h='<b>'+dd[2]+'/'+dd[1]+'/'+dd[0]+'</b>';D.s.forEach(function(s){var v=s.v[i];h+='<br>'+s.n+' : '+(v==null?'n.d.':(Math.round(v*10)/10).toString().replace('.',','));});tip.innerHTML=h;tip.style.display='';
var r=sv.getBoundingClientRect(),px=x/vb.width*r.width;tip.style.left=Math.min(px+12,r.width-170)+'px';});
sv.addEventListener('mouseleave',function(){xh.style.display='none';tip.style.display='none';});});
window.addEventListener('beforeprint',function(){document.querySelectorAll('details').forEach(function(d){d.open=true;});});
"""


def L(x):
    """Champ texte du spec : accepte une liste ou une simple chaîne."""
    return [] if x is None else ([x] if isinstance(x, str) else list(x))


def build(S, A, P, mention=True):
    T = S.get("totaux") or {}
    c, p, ev = T.get("periode") or {}, T.get("precedente") or {}, T.get("evolution") or {}
    M = S.get("marque") or {}
    out = []
    brand = str(P.get("couleur_marque") or "")
    brand = brand if re.fullmatch(r"#[0-9a-fA-F]{6}", brand) else "#1f2937"
    period = f'{dfr(c.get("du"), True)} au {dfr(c.get("au"), True)}' if c.get("du") else P.get("periode_label", "")
    out.append(f'<div class="cover"><div class="k">{E(P.get("titre", "Compte rendu SEO et GEO"))}</div><h1>{E(P.get("site", S.get("site", "")))}</h1>'
               f'<div class="m">Période analysée : {E(period)} · '
               f'Rapport du {E(P.get("date", S.get("genere_le", "")))}{(" · " + E(P["auteur"])) if P.get("auteur") else ""}</div></div>')

    # 1. Synthèse
    hm, hmp = M.get("hors_marque") or {}, M.get("hors_marque_prec") or {}
    tiles = [("Clics", nf(c.get("clics")), delta(ev.get("clics_pct")), f'précédente : {nf(p.get("clics"))}'),
             ("Impressions", nf(c.get("impr")), delta(ev.get("impr_pct")), f'précédente : {nf(p.get("impr"))}'),
             ("CTR moyen", nf(c.get("ctr"), 1, " %"), delta(ev.get("ctr_pts"), "pt", d=1), f'précédente : {nf(p.get("ctr"), 1, " %")}'),
             ("Position moyenne", nf(c.get("pos"), 1), delta(ev.get("pos_ecart"), "", invert=True, d=1), f'précédente : {nf(p.get("pos"), 1)} (plus bas = mieux)'),
             ("Clics hors marque", nf(hm.get("clics")), delta((hm.get("clics", 0) - hmp.get("clics", 0)) if hmp else None, "", d=0),
              f'part des clics identifiés : {nf(M.get("part_clics_hors_marque_pct"), 0, " %")}'),
             ("Requêtes visibles", nf((S.get("requetes") or {}).get("nombre")),
              delta(((S.get("requetes") or {}).get("nombre") or 0) - ((S.get("requetes") or {}).get("nombre_prec") or 0) if (S.get("requetes") or {}).get("nombre_prec") is not None else None, "", d=0),
              f'précédente : {nf((S.get("requetes") or {}).get("nombre_prec"))}')]
    k = "".join(f'<div class="kpi"><div class="l">{E(a)}</div><div class="v">{b}</div><div>{d}</div><div class="p">{E(pp)}</div></div>' for a, b, d, pp in tiles)
    syn = "".join(f"<li>{x}</li>" for x in L(P.get("synthese")))
    pri = "".join(f"<li>{x}</li>" for x in L(P.get("priorites")))
    out.append(f'<section><h2>1. Synthèse</h2><div class="kpis">{k}</div>{("<ul class=b>" + syn + "</ul>") if syn else ""}'
               f'{("<h3>Priorités des quatre prochaines semaines</h3><ol>" + pri + "</ol>") if pri else ""}</section>')

    # 2. Évolution
    Q = S.get("quotidien")
    if Q and Q.get("serie"):
        ser = Q["serie"]; dates = [x["date"] for x in ser]
        ann = [{"date": m["date"], "libelle": m["libelle"]} for m in S.get("mises_en_ligne", [])]
        ch1 = line_chart("c1", dates, [{"name": "Impressions par jour", "values": [x["impr"] for x in ser], "cls": "ctx"},
                                       {"name": "Moyenne mobile 7 jours", "values": [x["mm7_impr"] for x in ser], "cls": "s1", "end_label": True}], ann, ylab="Impressions par jour")
        ch2 = line_chart("c2", dates, [{"name": "Clics par jour", "values": [x["clics"] for x in ser], "cls": "ctx"},
                                       {"name": "Moyenne mobile 7 jours", "values": [x["mm7_clics"] for x in ser], "cls": "s1", "end_label": True}], ann, height=190, ylab="Clics par jour")
        pq = Q.get("periode", {})
        stat = (f'Sur la période, le site reçoit en moyenne <b>{nf(pq.get("moyenne_impr"), 1)}</b> impressions par jour (médiane {nf(pq.get("mediane_impr"), 1)}, '
                f'écart type {nf(pq.get("ecart_type_impr"), 1)}, coefficient de variation {nf(pq.get("coef_variation_pct"), 0, " %")}). '
                f'La tendance linéaire est de <b>{nf(pq.get("pente_impr_par_jour"), 1)}</b> impressions par jour supplémentaires chaque jour (R² {nf(pq.get("r2"), 2)}). '
                f'Les 7 derniers jours font {delta(pq.get("evolution_7_premiers_vs_7_derniers_pct"))} par rapport aux 7 premiers. '
                f'Meilleur jour : {E(dfr((pq.get("meilleur_jour") or {}).get("date"), True))} ({nf((pq.get("meilleur_jour") or {}).get("impr"))} impressions). '
                f'Jours sans clic : {nf(pq.get("jours_sans_clic"))}.')
        dep = S.get("mises_en_ligne") or []
        dep_t = simple_table([{"d": m["date"], "l": m["libelle"], "a": m["moy_impr_7j_avant"], "b": m["moy_impr_7j_apres"], "e": (("+" if (m["evolution_pct"] or 0) > 0 else "") + nf(m["evolution_pct"], 0, " %")) if m["evolution_pct"] is not None else None} for m in dep],
                             [("d", "Date"), ("l", "Mise en ligne"), ("a", "Impr./jour 7 j avant"), ("b", "Impr./jour 7 j après"), ("e", "Évolution")]) if dep else ""
        wk = Q.get("indice_jour_semaine") or {}
        wk_t = ("<p class=note>Indice jour de semaine (1 = moyenne) : " + " · ".join(f"{j} {nf(v, 2)}" for j, v in wk.items()) + "</p>") if wk else ""
        out.append(f'<section><h2>2. Évolution de la visibilité</h2><h3>Impressions par jour</h3>{ch1}<h3>Clics par jour</h3>{ch2}<p>{stat}</p>'
                   f'{("<h3>Effet des mises en ligne</h3>" + dep_t + "<p class=note>Comparaison des moyennes quotidiennes sur 7 jours. Une corrélation, pas une preuve : vérifier qu’aucun autre événement ne coïncide.</p>") if dep_t else ""}{wk_t}</section>')

    # 3. Positions
    PO = S.get("positions")
    if PO:
        cats = [x["tranche"] for x in PO["periode"]]
        ser = [{"name": "Période", "values": [x["part_impr_pct"] for x in PO["periode"]], "cls": "s1"}]
        if PO.get("precedente"): ser.append({"name": "Période précédente", "values": [x["part_impr_pct"] for x in PO["precedente"]], "cls": "s2"})
        ch3 = grouped_bars(cats, ser, "%")
        ch4 = grouped_bars(cats, [{"name": "CTR du site", "values": [x["ctr"] for x in PO["periode"]], "cls": "s1"},
                                  {"name": "CTR repère", "values": [x["ctr_repere"] or 0 for x in PO["periode"]], "cls": "s2"}], "%")
        rep = S.get("repere_ctr", {})
        out.append(f'<section><h2>3. Positions et taux de clic</h2><h3>Part des impressions par tranche de position</h3>{ch3}'
                   f'<h3>CTR observé et CTR repère par tranche</h3>{ch4}<p class="note">Repère : {E(rep.get("source", ""))}. Les requêtes de marque gonflent la tranche 1 à 3.</p></section>')

    # 4. Requêtes et thématiques
    R = S.get("requetes") or {}
    parts = []
    if M:
        mm = M.get("marque") or {}
        parts.append(f'<div class="two"><div class="kpi"><div class="l">Marque</div><div class="v">{nf(mm.get("clics"))} clics</div><div class="p">{nf(mm.get("impr"))} impressions · position {nf(mm.get("pos"), 1)}</div></div>'
                     f'<div class="kpi"><div class="l">Hors marque</div><div class="v">{nf(hm.get("clics"))} clics</div><div class="p">{nf(hm.get("impr"))} impressions · position {nf(hm.get("pos"), 1)}</div></div></div>')
    if R.get("part_impr_requetes_anonymisees_pct") is not None:
        parts.append(f'<p class="note">{nf(R["part_impr_requetes_anonymisees_pct"], 1, " %")} des impressions viennent de requêtes que Google ne détaille pas (anonymisées) : les tableaux de requêtes n’expliquent donc qu’une partie du trafic.</p>')
    CL = S.get("clusters")
    if CL:
        parts.append(f'<h3>Thématiques ({E(CL["methode"])})</h3>' + bar_table(CL["liste"][:12], [("cluster", "Thématique"), ("requetes", "Requêtes"), ("impr", "Impressions"), ("part_impr_pct", "Part", lambda v: nf(v, 1, " %")),
                                                                                                  ("pos", "Position", lambda v: nf(v, 1)), ("clics_potentiels_pos3", "Clics potentiels", lambda v: nf(v, 1)), ("requete_principale", "Requête principale")], "impr"))
    if S.get("requetes_hausses"):
        parts.append("<div class=two><div><h3>Plus fortes hausses</h3>" + simple_table(S["requetes_hausses"][:10], [("requete", "Requête"), ("impr", "Impr."), ("impr_prec", "Préc."), ("gain_position", "Gain pos.")]) +
                     "</div><div><h3>Plus fortes baisses</h3>" + simple_table(S.get("requetes_baisses", [])[:10], [("requete", "Requête"), ("impr", "Impr."), ("impr_prec", "Préc."), ("gain_position", "Gain pos.")]) + "</div></div>")
    if S.get("requetes_nouvelles"):
        nw, lo = S["requetes_nouvelles"], S.get("requetes_perdues", {})
        parts.append(f'<p>{nf(nw["nombre"])} nouvelles requêtes ({nf(nw["impr"])} impressions) et {nf(lo.get("nombre"))} requêtes perdues ({nf(lo.get("impr_prec"))} impressions à la période précédente).</p>')
    if parts: out.append("<section><h2>4. Requêtes et thématiques</h2>" + "".join(parts) + "</section>")

    # 5. Opportunités
    op = []
    if S.get("position_d_attaque"):
        op.append(f'<h3>Requêtes en position d’attaque (4 à 20)</h3><p class="note">Clics potentiels si la requête passait en position 3, au CTR repère. Gisement total : <b>{nf(S.get("gisement_clics_pos3"), 1)}</b> clics par période.</p>' +
                  simple_table(S["position_d_attaque"][:15], [("requete", "Requête"), ("impr", "Impressions"), ("pos", "Position"), ("clics", "Clics"), ("clics_potentiels_pos3", "Potentiel")]))
    if S.get("ctr_faible"):
        op.append("<h3>Titres à retravailler : CTR sous la moitié du repère en top 10</h3>" + simple_table(S["ctr_faible"][:12], [("requete", "Requête"), ("impr", "Impressions"), ("pos", "Position"), ("ctr", "CTR %"), ("ctr_repere", "Repère %"), ("clics_manquants", "Clics manquants")]))
    QU = S.get("questions")
    if QU and QU.get("top"):
        op.append(f'<h3>Questions et requêtes de type prompt (signal GEO)</h3><p>{nf(QU["nombre"])} requêtes formulées en question ({nf(QU["impr"])} impressions, position moyenne {nf(QU["pos_moy"], 1)}) et '
                  f'{nf((S.get("requetes_type_prompt") or {}).get("nombre"))} requêtes longues de type prompt d’agent IA. Elles nourrissent les FAQ et les paragraphes réponse.</p>' +
                  simple_table(QU["top"][:10], [("requete", "Question"), ("impr", "Impressions"), ("pos", "Position")]))
    if op: out.append("<section><h2>5. Opportunités chiffrées</h2>" + "".join(op) + "</section>")

    # 6. Pages
    PG = S.get("pages")
    if PG:
        C = PG["concentration"]; dd = PG.get("decomposition")
        rows = [{"page": short(x["page"]), "impr": x["impr"], "clics": x["clics"], "pos": x["pos"], "impr_prec": x.get("impr_prec")} for x in PG["top"][:15]]
        txt = (f'Le premier contenu pèse {nf(C["top1_pct"], 1, " %")} des impressions, les trois premiers {nf(C["top3_pct"], 1, " %")}, les dix premiers {nf(C["top10_pct"], 1, " %")} '
               f'(indice de Gini {nf(C["gini"], 2)} : plus il approche 1, plus la visibilité repose sur peu de pages).')
        if dd: txt += f' {nf(dd["nombre_nouvelles_pages"])} pages sans impression à la période précédente apportent {nf(dd["impr_nouvelles_pages"])} impressions ; les pages existantes varient de {nf(dd["delta_pages_existantes"])}.'
        out.append(f'<section><h2>6. Pages</h2><p>{txt}</p>' + bar_table(rows, [("page", "Page"), ("impr", "Impressions"), ("clics", "Clics"), ("pos", "Position", lambda v: nf(v, 1)), ("impr_prec", "Préc.")], "impr") +
                   (("<h3>Pages en recul</h3>" + simple_table([{"p": short(x["page"]), "i": x["impr"], "ip": x["impr_prec"], "pos": x["pos"], "pp": x["pos_prec"]} for x in PG["en_baisse"]],
                                                              [("p", "Page"), ("i", "Impr."), ("ip", "Préc."), ("pos", "Position"), ("pp", "Pos. préc.")])) if PG.get("en_baisse") else "") + "</section>")

    # 7. Audit technique
    if A:
        sc = [{"c": k, "s": v} for k, v in A.get("scores", {}).items()]
        cnt = A.get("compteurs", {})
        crit = [i for i in A.get("problemes", []) if i["severite"] == "critique"][:12]
        al = [i for i in A.get("problemes", []) if i["severite"] == "alerte"][:12]
        lst = lambda xs: "<ul class=b>" + "".join(f'<li><span class="pill">{E(i["categorie"])}</span> {E(i["message"])} <span class="note">{E(i["ou"])}</span></li>' for i in xs) + "</ul>"
        bots = A.get("robots_ia") or {}
        bl = [b for b, s in bots.items() if s.startswith("bloqu")]
        out.append(f'<section><h2>7. Audit technique et indexation</h2><p>Score global <b>{nf(A.get("score_global"))}/100</b> sur {nf(A.get("pages_indexables"))} pages indexables : '
                   f'<span class="crit">{nf(cnt.get("critique"))} critiques</span>, {nf(cnt.get("alerte"))} alertes, {nf(cnt.get("opportunite"))} opportunités. '
                   f'Robots IA bloqués : {E(", ".join(bl) or "aucun")}. Couverture llms.txt : {nf(A.get("llms_couverture_pct"), 0, " %")}. Clé IndexNow : {"présente" if A.get("cle_indexnow") else "absente"}.</p>' +
                   bar_table(sc, [("c", "Catégorie"), ("s", "Score /100")], "s", 100) + (("<h3>Critiques</h3>" + lst(crit)) if crit else "") + (("<h3>Alertes</h3>" + lst(al)) if al else "") +
                   "".join(f"<p>{x}</p>" for x in L(P.get("technique"))) + "</section>")

    # 8. SERP et concurrence
    if P.get("serp") or P.get("concurrents"):
        s = "<section><h2>8. SERP et concurrence</h2>"
        if P.get("serp"): s += simple_table(P["serp"], [("cluster", "Thématique"), ("requete", "Requête testée"), ("format_dominant", "Format qui gagne"), ("concurrents", "Domaines en tête"), ("notre_position", "Nous"), ("decision", "Décision")])
        if P.get("concurrents"): s += "<h3>Concurrents</h3>" + simple_table(P["concurrents"], [("nom", "Concurrent"), ("forces", "Ce qu’il fait bien"), ("contenus_absents_chez_nous", "Contenus que nous n’avons pas")])
        out.append(s + "</section>")

    # 9. GEO
    G = P.get("geo") or {}
    if G:
        s = "<section><h2>9. Visibilité dans les moteurs IA (GEO)</h2>"
        if G.get("panel"):
            n_ok = sum(1 for x in G["panel"] if x.get("cite")); s += f'<p>Citations du site : <b>{n_ok} sur {len(G["panel"])}</b> requêtes testées.</p>'
            s += simple_table(G["panel"], [("plateforme", "Plateforme"), ("prompt", "Requête"), ("cite", "Site cité"), ("sources_citees", "Sources citées")])
        s += "".join(f"<p>{x}</p>" for x in L(G.get("constats")))
        out.append(s + "</section>")

    # 10. Plan d'action
    if P.get("actions"):
        out.append("<section><h2>10. Plan d’action</h2>" + simple_table(P["actions"], [("priorite", "Priorité"), ("action", "Action"), ("page", "Page"), ("justification", "Donnée qui justifie"), ("impact", "Impact"), ("effort", "Effort"), ("statut", "Statut"), ("echeance", "Échéance")]) + "</section>")
    if P.get("indexation"):
        out.append("<section><h2>11. Indexation et soumissions</h2>" + simple_table(P["indexation"], [("systeme", "Système"), ("moteurs", "Moteurs"), ("urls", "URL"), ("statut", "Statut"), ("note", "Remarque")]) + "</section>")
    if P.get("mesure"):
        out.append("<section><h2>12. Mesure et prochaines étapes</h2>" + simple_table(P["mesure"], [("kpi", "Indicateur"), ("valeur_actuelle", "Aujourd’hui"), ("cible", "Cible"), ("echeance", "Échéance"), ("source", "Où le lire")]) + "</section>")

    meth = P.get("methodologie") or ("Données Google Search Console (recherche Web, toutes zones), lues dans l’interface ou exportées, période comparée à la précédente de même durée. "
                                     "Positions moyennes pondérées par les impressions. Les requêtes anonymisées par Google ne figurent pas dans les tableaux de requêtes. "
                                     "Les données Search Console ont 2 à 3 jours de décalage. Les potentiels de clics sont des ordres de grandeur calculés avec le CTR repère, pas des prévisions.")
    src = "".join(f'<li><a href="{E(x.get("url"))}">{E(x.get("titre"))}</a></li>' for x in P.get("sources", []))
    out.append(f'<section><h2>Méthodologie et sources</h2><p class="note">{E(meth)}</p>{("<ul class=b>" + src + "</ul>") if src else ""}</section>')
    title = f'{P.get("titre", "Compte rendu SEO et GEO")} · {P.get("site", "")}'
    credit = ('<br><span class="credit">Réalisé avec le skill audit-seo-geo de '
              '<a href="https://sequalo.com/?utm_source=audit-seo-geo&amp;utm_medium=rapport">Sequalo</a></span>'
              if mention and P.get("mention", True) else "")
    return (f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title>'
            f'<style>{CSS.replace("--brand:#2F46EB", "--brand:" + brand)}</style></head><body><div class="wrap">{"".join(out)}'
            f'<footer>{E(P.get("pied", "Compte rendu généré à partir des données de la Search Console, de l’audit des fichiers du site et des relevés effectués dans le navigateur."))}'
            f'{credit}</footer></div><script>{JS}</script></body></html>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", required=True); ap.add_argument("--audit"); ap.add_argument("--spec"); ap.add_argument("--out", required=True)
    ap.add_argument("--sans-mention", action="store_true", help="retirer la mention de la méthode en pied de page")
    a = ap.parse_args()
    S = json.load(open(a.stats, encoding="utf-8"))
    A = json.load(open(a.audit, encoding="utf-8")) if a.audit else None
    P = json.load(open(a.spec, encoding="utf-8")) if a.spec else {}
    open(a.out, "w", encoding="utf-8").write(build(S, A, P, mention=not a.sans_mention))
    print("Rapport écrit :", a.out)


if __name__ == "__main__":
    main()
