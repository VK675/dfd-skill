#!/usr/bin/env python3
"""preview.py - render every page of a .drawio file to PNG so you can look at it.

  python3 preview.py diagram.drawio [-o outdir] [--scale 2]

Needs a Chromium/Chrome binary (set CHROME=/path, or it searches PATH and the
Playwright cache) and internet access (loads the diagrams.net viewer script).
Prints the PNG paths. If no browser is found it leaves HTML files to open by hand.
Offline: if the draw.io desktop CLI is installed (`drawio`, `draw.io`), `--offline` (or a failed
browser render) exports with it instead: drawio -x -f png -p <page> (untested here: no CLI on the author's machine).
"""
import argparse, glob, html, json, os, re, shutil, struct, subprocess, sys, zlib

def find_chrome():
    if os.environ.get("CHROME"): return os.environ["CHROME"]
    for n in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome"):
        if shutil.which(n): return shutil.which(n)
    hits = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    return hits[-1] if hits else None

def png_is_blank(path, share=0.002):
    """True if (almost) every pixel is white: the viewer script did not load (offline) or drew nothing.
    Decodes 8-bit RGB/RGBA/gray PNGs with the stdlib (filters undone row by row)."""
    try:
        data = open(path, "rb").read()
        pos, idat, w, h, ctype = 8, b"", 0, 0, 2
        while pos < len(data):
            ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
            if typ == b"IHDR":
                w, h, depth, ctype = struct.unpack(">IIBB", data[pos + 8:pos + 18])
                if depth != 8: return False                      # unusual format: do not judge
            if typ == b"IDAT": idat += data[pos + 8:pos + 8 + ln]
            pos += 12 + ln
        bpp = {0: 1, 2: 3, 4: 2, 6: 4}.get(ctype)
        if not bpp or not w: return False
        raw = zlib.decompress(idat); stride = w * bpp
        prev = bytearray(stride); dark = 0; i = 0
        for _ in range(h):
            f = raw[i]; row = bytearray(raw[i + 1:i + 1 + stride]); i += 1 + stride
            for x in range(stride):
                a_ = row[x - bpp] if x >= bpp else 0; b_ = prev[x]; c_ = prev[x - bpp] if x >= bpp else 0
                if f == 1: row[x] = (row[x] + a_) & 255
                elif f == 2: row[x] = (row[x] + b_) & 255
                elif f == 3: row[x] = (row[x] + ((a_ + b_) >> 1)) & 255
                elif f == 4:
                    p_ = a_ + b_ - c_; pa, pb, pc = abs(p_ - a_), abs(p_ - b_), abs(p_ - c_)
                    row[x] = (row[x] + (a_ if pa <= pb and pa <= pc else b_ if pb <= pc else c_)) & 255
            dark += sum(1 for v in row if v < 0xF0)
            prev = row
        return dark / (w * h * bpp) < share
    except Exception:
        return False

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
    failed = False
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
        if (not os.path.exists(png) or png_is_blank(png)) and cli:
            if os.path.exists(png): os.remove(png)
            cli_export(cli, os.path.abspath(a.file), png, i, a.scale)
        if os.path.exists(png) and not png_is_blank(png): print(png)
        else:
            if os.path.exists(png): os.remove(png)
            print(f"render failed (blank page: no network for viewer.diagrams.net, and no draw.io CLI): {page}")
            failed = True
    if not chrome:
        why = ("--offline and no draw.io CLI (drawio / draw.io) found" if a.offline else "no Chrome/Chromium found")
        if not any(os.path.exists(os.path.join(out, f"page{i+1}.png")) for i in range(n)):
            print(f"{why}: no PNG made; open the HTML files above in a browser", file=sys.stderr); failed = True
    if failed: sys.exit(2)

if __name__ == "__main__":
    main()
