#!/usr/bin/env python3
"""Captures de contrôle d'un site statique avant livraison (bureau 1280 px et mobile 390 px).

Démarre un serveur local sur le dossier du site, ouvre chaque chemin avec Playwright, masque les
bandeaux cookies, fait défiler jusqu'à l'ancre demandée et enregistre une capture. Affiche les
erreurs de console. Le navigateur Chrome de l'utilisateur ne voit pas ce serveur local : ces captures
se font dans l'espace de travail.

Usage :
  python3 screenshots.py --site DOSSIER --out captures/ --pages "/ressources/mon-article.html#faq" "/ressources/"
Dépendance : pip install --break-system-packages playwright ; navigateur : Chrome système ou `playwright install chromium`.
"""
import argparse, asyncio, functools, http.server, os, shutil, socketserver, threading


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def serve(root):
    handler = functools.partial(Quiet, directory=root)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


async def run(site, out, pages):
    from playwright.async_api import async_playwright
    httpd, port = serve(site)
    os.makedirs(out, exist_ok=True)
    exe = next((p for p in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser") if os.path.exists(p)), None)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else await p.chromium.launch()
        for w, h, tag in ((1280, 900, "bureau"), (390, 844, "mobile")):
            pg = await b.new_page(viewport={"width": w, "height": h})
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            for path in pages:
                url, anchor = (path.split("#", 1) + [""])[:2]
                await pg.goto(f"http://127.0.0.1:{port}{url}", wait_until="networkidle")
                await pg.evaluate("""document.querySelectorAll('[id*=cookie],[class*=cookie],[id*=consent],[class*=consent]').forEach(e=>e.remove());
                    document.querySelectorAll('[data-rv],.rv,.reveal').forEach(e=>{e.style.opacity=1;e.style.transform='none'})""")
                if anchor:
                    el = await pg.query_selector("#" + anchor)
                    if el: await el.scroll_into_view_if_needed()
                await pg.wait_for_timeout(500)
                name = (url.strip("/").replace("/", "_").replace(".html", "") or "accueil") + (f"_{anchor}" if anchor else "") + f"_{tag}.png"
                await pg.screenshot(path=os.path.join(out, name))
                print("capture", name)
            print(tag, "erreurs console :", errs or "aucune")
        await b.close()
    httpd.shutdown()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", required=True); ap.add_argument("--out", default="captures"); ap.add_argument("--pages", nargs="+", default=["/"])
    a = ap.parse_args()
    asyncio.run(run(a.site, a.out, a.pages))


if __name__ == "__main__":
    main()
