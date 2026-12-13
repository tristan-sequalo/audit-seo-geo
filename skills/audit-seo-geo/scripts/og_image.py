#!/usr/bin/env python3
"""Image de partage Open Graph 1200 × 630 au style du site (fond en dégradé, deux lueurs, logo carré,
pastille de rubrique, titre sur deux lignes dont la seconde en couleur d'accent, domaine et signature).

Toujours imiter d'abord les images OG existantes du site : ouvrir l'une d'elles, relever les couleurs,
puis passer les valeurs en paramètres. Exemple :
  python3 og_image.py --out og/mon-article.jpg --pill "GUIDE · CLAUDE" --l1 "Claude Code en entreprise :" \
     --l2 "prix et déploiement." --brand MaMarque --domain exemple.com --tagline "Votre signature." \
     --font police-du-site.woff2 --bg1 "#0e1b4a" --bg2 "#080d28" --glow1 "#2f46eb" --glow2 "#1e785f" --accent "#3ddc97" --logo "#4c60f2"
Dépendances : Pillow et numpy ; fontTools et brotli pour lire une police .woff2 (pip install --break-system-packages fonttools brotli).
"""
import argparse, os, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630


def hexrgb(h):
    h = h.lstrip("#"); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def load_font(path, size, weight):
    if path and path.endswith(".woff2"):
        from fontTools.ttLib import TTFont
        ttf = os.path.join(tempfile.gettempdir(), os.path.basename(path) + ".ttf")
        if not os.path.exists(ttf):
            f = TTFont(path); f.flavor = None; f.save(ttf)
        path = ttf
    cands = [path] if path else []
    cands += ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
    for c in cands:
        if c and os.path.exists(c):
            f = ImageFont.truetype(c, size)
            try: f.set_variation_by_axes([weight])
            except Exception: pass
            return f
    return ImageFont.load_default()


def background(bg1, bg2, glow1, glow2):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (x / W * 0.6 + y / H * 0.4)[..., None]
    base = np.array(hexrgb(bg1), np.float32) * (1 - t) + np.array(hexrgb(bg2), np.float32) * t
    def glow(cx, cy, r, col, a):
        d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
        m = np.clip(1 - d, 0, 1) ** 2 * a
        return m[..., None] * (np.array(hexrgb(col), np.float32) - base)
    base += glow(290, 170, 520, glow1, .85)
    base += glow(980, 540, 380, glow2, .45)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True); ap.add_argument("--pill", default="GUIDE")
    ap.add_argument("--l1", required=True); ap.add_argument("--l2", default="")
    ap.add_argument("--brand", default=""); ap.add_argument("--domain", default=""); ap.add_argument("--tagline", default="")
    ap.add_argument("--font"); ap.add_argument("--bg1", default="#0e1b4a"); ap.add_argument("--bg2", default="#080d28")
    ap.add_argument("--glow1", default="#2f46eb"); ap.add_argument("--glow2", default="#1e785f")
    ap.add_argument("--accent", default="#3ddc97"); ap.add_argument("--logo", default="#4c60f2")
    a = ap.parse_args()
    im = background(a.bg1, a.bg2, a.glow1, a.glow2); d = ImageDraw.Draw(im, "RGBA")
    F = lambda s, w: load_font(a.font, s, w)
    if a.brand:
        d.rounded_rectangle((80, 78, 144, 142), 14, fill=tuple(hexrgb(a.logo)))
        d.text((112, 110), a.brand[0].upper(), font=F(30, 600), fill="white", anchor="mm")
        d.text((166, 110), a.brand, font=F(31, 600), fill="white", anchor="lm")
    fp = F(21, 500); tw = d.textlength(a.pill, font=fp)
    d.rounded_rectangle((80, 197, 80 + tw + 52, 249), 26, fill=(255, 255, 255, 22), outline=(255, 255, 255, 70), width=1)
    d.text((106, 223), a.pill, font=fp, fill=(220, 226, 255), anchor="lm")
    sz = 66
    while sz > 44:
        ft = F(sz, 800)
        if max(d.textlength(a.l1, font=ft), d.textlength(a.l2 or " ", font=ft)) <= 1040: break
        sz -= 2
    ft = F(sz, 800)
    d.text((78, 330), a.l1, font=ft, fill="white", anchor="ls")
    if a.l2: d.text((78, 330 + int(sz * 1.18)), a.l2, font=ft, fill=tuple(hexrgb(a.accent)), anchor="ls")
    if a.domain: d.text((80, 555), a.domain, font=F(26, 600), fill="white", anchor="lm")
    if a.tagline: d.text((1117, 555), a.tagline, font=F(21, 400), fill=(154, 166, 216), anchor="rm")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.convert("RGB").save(a.out, quality=88)
    print("Image écrite :", a.out)


if __name__ == "__main__":
    main()
