#!/usr/bin/env python3
"""preview.py - render every page of a .drawio file to PNG so you can look at it.

  python3 preview.py diagram.drawio [-o outdir] [--scale 2]

Needs a Chromium/Chrome binary (set CHROME=/path, or it searches PATH and the
Playwright cache) and internet access (loads the diagrams.net viewer script).
Prints the PNG paths. If no browser is found it leaves HTML files to open by hand.
"""
import argparse, glob, html, json, os, re, shutil, subprocess, sys

def find_chrome():
    if os.environ.get("CHROME"): return os.environ["CHROME"]
    for n in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"):
        if shutil.which(n): return shutil.which(n)
    hits = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    return hits[-1] if hits else None

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("-o", "--out")
    ap.add_argument("--scale", type=float, default=1, help="pixel density, e.g. 2 for print-quality PNGs")
    a = ap.parse_args()
    xml = open(a.file, encoding="utf-8").read()
    out = a.out or os.path.splitext(a.file)[0] + "_preview"
    os.makedirs(out, exist_ok=True)
    chrome = find_chrome()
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
        if not chrome:
            print(page); continue
        png = page[:-5] + ".png"
        subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        f"--window-size={W},{H}", f"--force-device-scale-factor={a.scale}", "--virtual-time-budget=15000", f"--screenshot={png}",
                        "file://" + page], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
        print(png if os.path.exists(png) else f"render failed: {page}")
    if not chrome:
        print("no Chrome/Chromium found: open the HTML files above in a browser", file=sys.stderr)

if __name__ == "__main__":
    main()
