import io
import json

import pytest
from PIL import Image

from app import create_app
from app.db import set_owner
from app.schema import COLLECTIONS, TEXT_FIELDS, validate
from app.seed import CONTENT

EMAIL, PASSWORD = "owner@example.com", "correct horse battery"


@pytest.fixture
def app(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text('<head><title>Portfolio</title></head><body><div id="root"></div></body>')
    import os
    url = os.getenv("TEST_DATABASE_URL") or f"sqlite:///{tmp_path / 't.db'}"
    if url.startswith("postgresql"):
        from sqlalchemy import create_engine
        from app.models import Base
        Base.metadata.drop_all(create_engine(url))
    app = create_app({"DATABASE_URL": url, "DIST": dist, "TESTING": True})
    with app.extensions["db"][1]() as db:
        set_owner(db, EMAIL, PASSWORD)
    return app


@pytest.fixture
def visitor(app):
    return app.test_client()


@pytest.fixture
def owner(app):
    c = app.test_client()
    r = c.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert r.status_code == 200
    c.environ_base["HTTP_X_CSRF_TOKEN"] = r.json["csrf"]
    return c


def png(size=(40, 30)):
    b = io.BytesIO()
    Image.new("RGB", size, "red").save(b, "PNG")
    b.seek(0)
    return b


def test_seed_matches_schema():
    assert set(CONTENT["text"]) == set(TEXT_FIELDS)
    validate(TEXT_FIELDS.values(), CONTENT["text"])
    for name in ("projects", "experiences", "goals", "socials"):
        for item in CONTENT[name]:
            assert validate(COLLECTIONS[name]["fields"], item) == item


def test_visitor_blocked_from_every_admin_route(app, visitor):
    seen = 0
    for rule in app.url_map.iter_rules():
        if not rule.rule.startswith("/api/admin"):
            continue
        url = rule.rule.replace("<name>", "projects").replace("<int:item_id>", "1").replace("<int:version_id>", "1").replace("<string:media_id>", "x")
        for method in rule.methods - {"HEAD", "OPTIONS"}:
            assert visitor.open(url, method=method, json={}).status_code == 401, (method, url)
            seen += 1
    assert seen >= 13
    assert len(visitor.get("/api/site").json["projects"]) == 6


def test_forged_session_rejected(visitor):
    visitor.set_cookie("portfolio_session", "eyJvd25lciI6MSwidmVyc2lvbiI6MX0.aaaa.bbbb")
    assert visitor.get("/api/admin/state").status_code == 401


def test_writes_need_csrf_and_same_origin(owner):
    token = owner.environ_base.pop("HTTP_X_CSRF_TOKEN")
    assert owner.post("/api/admin/publish").status_code == 403
    assert owner.post("/api/admin/publish", headers={"X-CSRF-Token": "é"}).status_code == 403
    assert owner.post("/api/admin/publish", headers={"X-CSRF-Token": token, "Origin": "https://evil.example"}).status_code == 403
    assert owner.post("/api/admin/publish", headers={"X-CSRF-Token": token, "Origin": "http://localhost"}).status_code == 200


def test_login_rate_limit(visitor):
    for _ in range(5):
        assert visitor.post("/api/auth/login", json={"email": EMAIL, "password": "wrong"}).status_code == 401
    assert visitor.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD}).status_code == 429


def test_password_is_hashed_and_logout_ends_all_sessions(app, owner):
    from app.models import Owner
    with app.extensions["db"][1]() as db:
        assert db.query(Owner).one().password_hash.startswith("scrypt:")
    other = app.test_client()
    other.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert other.get("/api/admin/state").status_code == 200
    assert owner.post("/api/auth/logout").status_code == 200
    assert other.get("/api/admin/state").status_code == 401


def test_password_change(app, owner):
    assert owner.put("/api/admin/password", json={"current": "nope", "new": "another long password"}).status_code == 422
    assert owner.put("/api/admin/password", json={"current": PASSWORD, "new": "short"}).status_code == 422
    r = owner.put("/api/admin/password", json={"current": PASSWORD, "new": "another long password"})
    assert r.status_code == 200
    assert app.test_client().post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD}).status_code == 401
    assert app.test_client().post("/api/auth/login", json={"email": EMAIL, "password": "another long password"}).status_code == 200


def test_draft_is_private_until_published(owner, visitor):
    assert owner.get("/api/admin/state").json["status"]["changed"] == []
    r = owner.put("/api/admin/text", json={"hero.greeting": "New hello <script>"})
    assert r.json["status"]["changed"] == ["Text"]
    assert visitor.get("/api/site").json["text"]["hero.greeting"] == "Hey, I'm Dhun!"
    assert owner.get("/api/admin/preview").json["text"]["hero.greeting"] == "New hello <script>"
    owner.post("/api/admin/publish")
    assert visitor.get("/api/site").json["text"]["hero.greeting"] == "New hello <script>"
    page = visitor.get("/").text
    assert "New hello \\u003cscript>" in page and "New hello <script>" not in page


def test_hidden_items_never_reach_visitors(owner, visitor):
    pid = owner.get("/api/admin/state").json["collections"]["projects"][0]["id"]
    owner.put(f"/api/admin/items/projects/{pid}", json={"visible": False})
    owner.post("/api/admin/publish")
    assert "Data Detective" not in json.dumps(visitor.get("/api/site").json["projects"])


@pytest.mark.parametrize("name", list(COLLECTIONS))
def test_create_edit_reorder_delete(owner, name):
    state = owner.get("/api/admin/state").json["collections"]
    data = {"title": "T", "name": "T", "role": "T", "label": "T", "url": "https://example.com",
            "category_id": state["skill_categories"][0]["id"], "nonsense": "dropped"}
    r = owner.post(f"/api/admin/items/{name}", json=data)
    assert r.status_code == 201, r.json
    new, key = r.json["id"], COLLECTIONS[name]["name"]
    assert r.json["items"][-1]["id"] == new
    assert owner.put(f"/api/admin/items/{name}/{new}", json={key: "Edited"}).json["items"][-1][key] == "Edited"
    ids = [i["id"] for i in r.json["items"]][::-1]
    assert [i["id"] for i in owner.put(f"/api/admin/order/{name}", json=ids).json["items"]] == ids
    assert owner.put(f"/api/admin/order/{name}", json=ids[1:]).status_code == 409
    assert new not in [i["id"] for i in owner.delete(f"/api/admin/items/{name}/{new}").json["items"]]


@pytest.mark.parametrize("url", ["javascript:alert(1)", "data:text/html,x", "//evil.com", "ftp://x.com", "https://", "nope"])
def test_bad_links_rejected(owner, url):
    assert "github_url" in owner.post("/api/admin/items/projects", json={"title": "x", "github_url": url}).json["fields"]
    assert "url" in owner.post("/api/admin/items/socials", json={"label": "x", "url": url}).json["fields"]


@pytest.mark.parametrize("field,value", [("title", ""), ("title", 5), ("title", "x" * 141), ("tech", "x"), ("metrics", [{"label": "a"}]),
                                         ("cover", "https://evil.com/a.png"), ("cover", "/media/../x"), ("accent", "red"), ("featured", "yes")])
def test_bad_values_rejected(owner, field, value):
    r = owner.post("/api/admin/items/projects", json={"title": "ok", field: value})
    assert r.status_code == 422 and field in r.json["fields"]


def test_category_in_use_cannot_be_deleted(owner):
    cid = owner.get("/api/admin/state").json["collections"]["skill_categories"][0]["id"]
    assert owner.delete(f"/api/admin/items/skill_categories/{cid}").status_code == 409


def test_images(owner, visitor):
    r = owner.post("/api/admin/media", data={"file": (png(), "../../a<b>.png")})
    assert r.status_code == 201 and "/" not in r.json["filename"] and "<" not in r.json["filename"]
    url, mid = r.json["url"], r.json["id"]
    assert visitor.get(url).status_code == 404 and owner.get(url).status_code == 200
    pid = owner.get("/api/admin/state").json["collections"]["projects"][0]["id"]
    owner.put(f"/api/admin/items/projects/{pid}", json={"cover": url})
    owner.post("/api/admin/publish")
    assert visitor.get(url).mimetype == "image/png"
    assert owner.delete(f"/api/admin/media/{mid}").status_code == 409


def test_bad_uploads_rejected(owner):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>'
    for data, name in ((svg, "x.svg"), (b"<script>1</script>", "x.png"), (b"", "x.png"), (png().getvalue()[:60], "x.png")):
        assert owner.post("/api/admin/media", data={"file": (io.BytesIO(data), name)}).status_code == 422
    assert owner.post("/api/admin/media", data={"file": (png((6000, 5000)), "big.png")}).status_code == 422
    assert owner.post("/api/admin/media", data={"file": (io.BytesIO(b"0" * 10_000_000), "x.png")}).status_code == 413
    polyglot = png().getvalue() + b"<script>alert(1)</script>"
    r = owner.post("/api/admin/media", data={"file": (io.BytesIO(polyglot), "x.png")})
    assert b"<script>" not in owner.get(r.json["url"]).data


def test_restore_then_add(owner, visitor):
    first = owner.get("/api/admin/versions").json[-1]["id"]
    for p in owner.get("/api/admin/state").json["collections"]["projects"]:
        owner.delete(f"/api/admin/items/projects/{p['id']}")
    owner.post("/api/admin/publish")
    assert visitor.get("/api/site").json["projects"] == []
    owner.post(f"/api/admin/versions/{first}/restore")
    assert visitor.get("/api/site").json["projects"] == []
    r = owner.post("/api/admin/items/projects", json={"title": "After restore"})
    assert r.status_code == 201 and len(r.json["items"]) == 7


def test_restoring_the_live_version_counts_as_no_change(owner):
    v = owner.get("/api/admin/versions").json[0]["id"]
    assert owner.post(f"/api/admin/versions/{v}/restore").json["status"]["changed"] == []


def test_production_needs_a_real_secret(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("SECRET_KEY", "short")
    with pytest.raises(RuntimeError):
        create_app()


def test_headers_and_unknown_paths(visitor):
    r = visitor.get("/")
    assert "script-src 'self'" in r.headers["Content-Security-Policy"] and r.headers["X-Frame-Options"] == "SAMEORIGIN"
    for path in ("/api/nope", "/nope", "/../backend/.env", "/.env"):
        assert visitor.get(path).status_code == 404
    assert visitor.get("/admin/projects").status_code == 200


PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"


def test_resume_upload_is_private_then_downloads(owner, visitor):
    r = owner.post("/api/admin/media", data={"kind": "pdf", "file": (io.BytesIO(PDF), "My CV.pdf")})
    assert r.status_code == 201 and visitor.get(r.json["url"]).status_code == 404
    owner.put("/api/admin/text", json={"resume.file": r.json["url"]})
    owner.post("/api/admin/publish")
    got = visitor.get(r.json["url"])
    assert got.data == PDF and got.mimetype == "application/pdf"
    assert got.headers["Content-Disposition"].startswith("attachment") and "My CV.pdf" in got.headers["Content-Disposition"]


def test_only_real_pdfs_accepted(owner):
    for data in (b"<script>1</script>", b"%PDF-1.4 cut off", png().getvalue()):
        assert owner.post("/api/admin/media", data={"kind": "pdf", "file": (io.BytesIO(data), "x.pdf")}).status_code == 422
    for bad in ("https://evil.example/x.pdf", "/files/../secret.pdf", "javascript:1"):
        assert owner.put("/api/admin/text", json={"resume.file": bad}).status_code == 422


def test_older_database_gets_new_fields(app, owner):
    from app.models import SiteText
    with app.extensions["db"][1]() as db:
        db.delete(db.get(SiteText, "resume.file"))
        db.commit()
    assert owner.get("/api/admin/state").json["text"]["resume.file"].endswith(".pdf")
