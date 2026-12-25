"""Owner-only API. The before_request hook guards every route in this file."""
import json

from flask import Blueprint, abort, g, jsonify, request
from sqlalchemy import func, select
from werkzeug.security import check_password_hash

from .. import content
from ..images import read_pdf, read_upload
from ..models import Media, Publication, SiteText, Skill, SkillCategory
from ..schema import ACCENTS, COLLECTIONS, ICONS, TEXT_FIELDS, TEXT_GROUPS, Invalid, validate
from ..security import current_owner, fail, hash_password, require_owner, start_session

bp = Blueprint("admin", __name__, url_prefix="/api/admin")
bp.before_request(require_owner)


@bp.errorhandler(Invalid)
def invalid(e):
    g.db.rollback()
    return fail(422, str(e), fields=e.errors)


def body():
    data = request.get_json(silent=True)
    if data is None:
        raise Invalid({"_": "Expected JSON."})
    return data


def spec(name):
    return COLLECTIONS.get(name) or abort(404)


def status():
    pub = content.latest(g.db)
    return {"changed": content.changed_sections(g.db), "publishedAt": pub.created_at.isoformat() if pub else None}


def media_dict(x):
    return {"id": x.id, "url": f"/media/{x.id}", "filename": x.filename, "width": x.width, "height": x.height, "size": x.size, "pdf": x.mime == "application/pdf"}


@bp.get("/state")
def state():
    """Everything the dashboard needs, in one request."""
    return jsonify(
        schema={"groups": TEXT_GROUPS, "accents": ACCENTS, "icons": ICONS,
                "collections": {k: {x: v[x] for x in ("title", "one", "name", "fields")} for k, v in COLLECTIONS.items()}},
        text=content.texts(g.db),
        collections={k: content.rows(g.db, k) for k in COLLECTIONS},
        media=[media_dict(x) for x in g.db.scalars(select(Media).order_by(Media.created_at.desc()))],
        status=status())


@bp.get("/preview")
def preview():
    return jsonify(content.public_view(content.draft(g.db)))


# ---- text ----
@bp.put("/text")
def save_text():
    for k, v in validate(TEXT_FIELDS.values(), body(), partial=True).items():
        g.db.merge(SiteText(key=k, value=v))
    g.db.commit()
    return jsonify(text=content.texts(g.db), status=status())


# ---- collections ----
def check_category(data):
    if "category_id" in data and not g.db.get(SkillCategory, data["category_id"]):
        raise Invalid({"category_id": "Pick a category."})


@bp.post("/items/<name>")
def create(name):
    s = spec(name)
    data = validate(s["fields"], body())
    check_category(data)
    top = g.db.scalar(select(func.max(s["model"].position)))
    row = s["model"](position=0 if top is None else top + 1, **data)
    g.db.add(row)
    g.db.commit()
    return jsonify(id=row.id, items=content.rows(g.db, name), status=status()), 201


@bp.put("/items/<name>/<int:item_id>")
def update(name, item_id):
    s = spec(name)
    row = g.db.get(s["model"], item_id) or abort(404)
    data = validate(s["fields"], body(), partial=True)
    check_category(data)
    for k, v in data.items():
        setattr(row, k, v)
    g.db.commit()
    return jsonify(id=row.id, items=content.rows(g.db, name), status=status())


@bp.delete("/items/<name>/<int:item_id>")
def remove(name, item_id):
    s = spec(name)
    row = g.db.get(s["model"], item_id) or abort(404)
    if name == "skill_categories" and g.db.scalar(select(func.count()).select_from(Skill).where(Skill.category_id == item_id)):
        return fail(409, "Move or delete the technologies in this category first.")
    g.db.delete(row)
    g.db.commit()
    return jsonify(items=content.rows(g.db, name), status=status())


@bp.put("/order/<name>")
def reorder(name):
    s = spec(name)
    ids = body()
    found = {r.id: r for r in g.db.scalars(select(s["model"]))}
    if not isinstance(ids, list) or not all(type(i) is int for i in ids) or len(ids) != len(found) or set(ids) != set(found):
        return fail(409, "The list changed in another tab. Reload and try again.")
    for pos, i in enumerate(ids):
        found[i].position = pos
    g.db.commit()
    return jsonify(items=content.rows(g.db, name), status=status())


# ---- images ----
@bp.post("/media")
def upload():
    file = request.files.get("file")
    if not file:
        return fail(400, "Choose a file to upload.")
    try:
        item = read_pdf(file) if request.form.get("kind") == "pdf" else read_upload(file)
    except ValueError as e:
        return fail(422, str(e))
    g.db.add(item)
    g.db.commit()
    return jsonify(media_dict(item)), 201


@bp.delete("/media/<string:media_id>")
def delete_media(media_id):
    item = g.db.get(Media, media_id) or abort(404)
    pub = content.latest(g.db)
    if f"/media/{item.id}" in json.dumps([content.draft(g.db), pub.full if pub else None]):
        return fail(409, "This file is still in use. Remove it from the page and publish first.")
    g.db.delete(item)
    g.db.commit()
    return jsonify(ok=True)


# ---- publishing ----
@bp.post("/publish")
def publish():
    content.publish(g.db)
    g.db.commit()
    return jsonify(status=status())


@bp.get("/versions")
def versions():
    return jsonify([{"id": p.id, "createdAt": p.created_at.isoformat()} for p in g.db.scalars(select(Publication).order_by(Publication.id.desc()))])


@bp.post("/versions/<int:version_id>/restore")
def restore(version_id):
    """Bring an old version back as the draft. It goes live only on Publish."""
    pub = g.db.get(Publication, version_id) or abort(404)
    content.load(g.db, pub.full)
    g.db.commit()
    return jsonify(status=status())


# ---- account ----
@bp.put("/password")
def password():
    data, owner = body(), current_owner()
    current = data.get("current") if isinstance(data, dict) else None
    if not isinstance(current, str) or not check_password_hash(owner.password_hash, current[:200]):
        raise Invalid({"current": "That isn't your current password."})
    try:
        owner.password_hash = hash_password(data.get("new"))
    except ValueError as e:
        raise Invalid({"new": str(e)}) from None
    owner.session_version += 1
    g.db.commit()
    start_session(owner)
    from flask import session
    return jsonify(csrf=session["csrf"])
