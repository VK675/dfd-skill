#!/usr/bin/env python3
"""preview.py - render every page of a .drawio file to PNG so you can look at it.

  python3 preview.py diagram.drawio [-o outdir] [--scale 2]

Needs a Chromium/Chrome binary (set CHROME=/path, or it searches PATH and the
Playwright cache) and internet access (loads the diagrams.net viewer script).
Prints the PNG paths. If no browser is found it leaves HTML files to open by hand.
Offline: if the draw.io desktop CLI is installed (`drawio`, `draw.io`), `--offline` (or a failed
browser render) exports with it instead: drawio -x -f png -p <page> (untested here: no CLI on the author's machine).
"""
import argparse, glob, html, json, os, re, shutil, subprocess, sys

def find_chrome():
    if os.environ.get("CHROME"): return os.environ["CHROME"]
    for n in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"):
        if shutil.which(n): return shutil.which(n)
    hits = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    return hits[-1] if hits else None

def drawio_cli():
    for n in ("drawio", "draw.io"):
        if shutil.which(n): return shutil.which(n)
    return None

def cli_export(cli, src, png, page, scale):
    subprocess.run([cli, "-x", "-f", "png", "-p", str(page), "-s", str(scale), "-o", png, src],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    return os.path.exists(png)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("-o", "--out")
    ap.add_argument("--scale", type=float, default=1, help="pixel density, e.g. 2 for print-quality PNGs")
    ap.add_argument("--offline", action="store_true", help="use the draw.io desktop CLI instead of the web viewer")
    a = ap.parse_args()
    xml = open(a.file, encoding="utf-8").read()
    out = a.out or os.path.splitext(a.file)[0] + "_preview"
    os.makedirs(out, exist_ok=True)
    chrome = None if a.offline else find_chrome()
    cli = drawio_cli()
    pages = re.split(r"<diagram\b", xml)[1:] or [xml]
    n = len(pages)
    for i in range(n):
        boxes = [tuple(float(v) for v in g) for g in re.findall(
            r'<mxGeometry[^>]*?x="(-?[\d.]+)"[^>]*?y="(-?[\d.]+)"[^>]*?width="([\d.]+)"[^>]*?height="([\d.]+)"', pages[i])]
        W = int(max([b[0] + b[2] for b in boxes] + [1100])) + 80
        H = int(max([b[1] + b[3] for b in boxes] + [700])) + 80
        cfg = json.dumps({"xml": xml, "page": i, "nav": False, "toolbar": "", "lightbox": False})
        page = os.path.abspath(os.path.join(out, f"page{i+1}.html"))
        with open(page, "w", encoding="utf-8") as f:
            f.write('<!doctype html><html><body style="margin:0;background:#fff">'
                    f'<div class="mxgraph" data-mxgraph="{html.escape(cfg)}"></div>'
                    '<script src="https://viewer.diagrams.net/js/viewer-static.min.js"></script></body></html>')
        png = page[:-5] + ".png"
        if not chrome:
            if cli and cli_export(cli, os.path.abspath(a.file), png, i, a.scale): print(png)
            else: print(page)
            continue
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={W},{H}", f"--force-device-scale-factor={a.scale}", "--virtual-time-budget=15000", f"--screenshot={png}",
                        "file://" + page], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        if not os.path.exists(png) and cli: cli_export(cli, os.path.abspath(a.file), png, i, a.scale)
        print(png if os.path.exists(png) else f"render failed (no network for viewer.diagrams.net?): {page}")
    if not chrome:
        print("no Chrome/Chromium found: open the HTML files above in a browser", file=sys.stderr)

if __name__ == "__main__":
    main()
