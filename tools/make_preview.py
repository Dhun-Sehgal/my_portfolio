"""Packs the public page into one HTML file that opens without a server.

Run:  python tools/make_preview.py output.html     (needs Node; the dashboard is not included)
"""
import base64, json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from app.seed import CONTENT  # noqa: E402

n = 0
def ids(v):
    global n
    if isinstance(v, dict):
        n += 1
        return {**{k: ids(x) for k, x in v.items()}, "id": n}
    return [ids(x) for x in v] if isinstance(v, list) else v

data = {k: (v if k == "text" else ids(v)) for k, v in CONTENT.items()}
art = ROOT / "frontend/public"
uri = lambda p, mime: f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"
assets = {"/" + p.relative_to(art).as_posix(): uri(p, "image/png") for p in art.rglob("*.png")}
assets |= {"/" + p.relative_to(art).as_posix(): uri(p, "application/pdf") for p in art.rglob("*.pdf")}
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run(["npx", "vite", "build", "--outDir", tmp, "--config", "vite.preview.config.js", "--logLevel", "error"], cwd=ROOT / "frontend", check=True)
    out = Path(tmp)
    css = "".join(p.read_text() for p in out.glob("assets/*.css"))
    js = "".join(p.read_text() for p in out.glob("assets/*.js"))
    css = re.sub(r"""url\(["']?/(assets/[^"')]+\.(woff2?))["']?\)""", lambda m: f"url({uri(out / m[1], 'font/' + m[2])})" if m[2] == "woff2" else "url(data:,)", css)
css = re.sub(r"""url\(["']?(/art/[^"')]+)["']?\)""", lambda m: f"url({assets[m[1]]})", css)
safe = lambda s: s.replace("</script", "<\\/script")
html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{data['text']['seo.title']}</title><link rel="icon" href="{assets['/art/favicon.png']}"><style>{css}</style></head><body><div id="root"></div>
<script id="site-data" type="application/json">{json.dumps(data, ensure_ascii=False).replace('<', chr(92) + 'u003c')}</script>
<script>globalThis.__ASSETS__={json.dumps(assets)}</script><script type="module">{safe(js)}</script></body></html>"""
Path(sys.argv[1]).write_text(html, "utf-8")
print(f"{sys.argv[1]}: {len(html) // 1024} KB")
