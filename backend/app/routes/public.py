"""Everything a visitor can reach. Read-only, and only published content."""
import json

from flask import Blueprint, Response, abort, current_app, g, jsonify, send_from_directory
from markupsafe import escape

from ..content import latest
from ..models import Media
from ..security import current_owner

bp = Blueprint("public", __name__)


@bp.get("/api/site")
def site():
    pub = latest(g.db)
    if not pub:
        return jsonify(error="Nothing has been published yet."), 404
    resp = jsonify(pub.public)
    resp.headers["Cache-Control"] = "no-cache"
    resp.add_etag()
    return resp


@bp.get("/api/health")
def health():
    return jsonify(ok=True)


@bp.get("/media/<string:media_id>")
def media(media_id):
    item = g.db.get(Media, media_id)
    if not item:
        abort(404)
    pub = latest(g.db)
    published = bool(pub) and f"/media/{item.id}" in json.dumps(pub.public)
    if not published and not current_owner():
        abort(404)  # unpublished uploads stay private
    resp = Response(item.data, mimetype=item.mime)
    resp.headers["Cache-Control"] = "public, max-age=86400" if published else "private, no-store"
    resp.headers["Content-Security-Policy"] = "default-src 'none'; sandbox"
    if item.mime == "application/pdf":
        resp.headers.set("Content-Disposition", "attachment", filename=item.filename)
    return resp


@bp.get("/", defaults={"path": ""})
@bp.get("/<path:path>")
def spa(path):
    """Serve the built frontend; the published content is embedded to save a round trip."""
    dist = current_app.config["DIST"]
    if path.startswith("api/"):
        abort(404)
    if path and path != "index.html" and (dist / path).is_file():
        resp = send_from_directory(dist, path)
        resp.headers["Cache-Control"] = "public, max-age=31536000, immutable" if path.startswith("assets/") else "public, max-age=86400"
        return resp
    index = dist / "index.html"
    if not index.is_file():
        return Response("The frontend has not been built yet. Run: cd frontend && npm install && npm run build", 503, mimetype="text/plain")
    if path not in ("", "index.html") and path.split("/")[0] != "admin":
        abort(404)
    html = index.read_text("utf-8")
    pub = latest(g.db)
    if pub and not path.startswith("admin"):
        t = pub.public["text"]
        data = json.dumps(pub.public, ensure_ascii=False).replace("<", "\\u003c")
        title, desc = escape(t.get("seo.title", "")), escape(t.get("seo.description", ""))
        html = html.replace("<title>Portfolio</title>",
            f'<title>{title}</title><meta name="description" content="{desc}"><meta property="og:title" content="{title}">'
            f'<meta property="og:description" content="{desc}"><meta property="og:type" content="website">')
        html = html.replace('<div id="root"></div>', f'<div id="root"></div><script id="site-data" type="application/json">{data}</script>')
    resp = Response(html, mimetype="text/html")
    resp.headers["Cache-Control"] = "no-cache"
    return resp
