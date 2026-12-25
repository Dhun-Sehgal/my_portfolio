"""Reading the draft, freezing it into a publication, and loading one back."""
import json

from sqlalchemy import delete, select

from .models import Publication, SiteText, Skill, SkillCategory
from .schema import COLLECTIONS, TEXT_FIELDS
from .seed import TEXT

SIMPLE = ("projects", "experiences", "goals", "socials")
EMPTY = {"text": "", "area": "", "email": "", "image": "", "pdf": "", "list": [], "pairs": [], "bool": True}
KEEP = 30


def row_dict(name, row):
    return {"id": row.id, **{x["key"]: getattr(row, x["key"]) for x in COLLECTIONS[name]["fields"]}}


def rows(db, name):
    model = COLLECTIONS[name]["model"]
    return [row_dict(name, r) for r in db.scalars(select(model).order_by(model.position, model.id))]


def texts(db):
    """Fields added in a later version start with their seed text until edited."""
    stored = {t.key: t.value for t in db.scalars(select(SiteText))}
    return {k: stored.get(k, TEXT.get(k, EMPTY[x["type"]])) for k, x in TEXT_FIELDS.items()}


def draft(db):
    skills = rows(db, "skills")
    return {
        "text": texts(db),
        **{n: rows(db, n) for n in SIMPLE},
        "toolbox": [{**c, "skills": [s for s in skills if s["category_id"] == c["id"]]} for c in rows(db, "skill_categories")],
    }


def public_view(full):
    """Strip hidden items, so they never leave the server for a visitor."""
    show = lambda items: [{k: v for k, v in i.items() if k != "visible"} for i in items if i["visible"]]
    return {
        "text": full["text"],
        **{n: show(full[n]) for n in SIMPLE},
        "toolbox": [{**c, "skills": show(c["skills"])} for c in show(full["toolbox"])],
    }


def latest(db):
    return db.scalars(select(Publication).order_by(Publication.id.desc()).limit(1)).first()


def _same(a, b):
    """Compare content only; row ids change when a version is restored."""
    strip = lambda v: ({k: strip(x) for k, x in v.items() if k not in ("id", "category_id")} if isinstance(v, dict)
                       else [strip(x) for x in v] if isinstance(v, list) else v)
    return json.dumps(strip(a), sort_keys=True) == json.dumps(strip(b), sort_keys=True)


def changed_sections(db):
    pub, now = latest(db), draft(db)
    if not pub:
        return ["everything"]
    old = pub.full
    names = {"projects": "Projects", "experiences": "Experience", "goals": "Currently exploring", "socials": "Social links", "toolbox": "Toolbox"}
    out = [label for k, label in names.items() if not _same(old.get(k), now[k])]
    if old.get("text") != now["text"]:
        out.append("Text")
    return out


def publish(db):
    full = draft(db)
    pub = Publication(full=full, public=public_view(full))
    db.add(pub)
    db.flush()
    db.execute(delete(Publication).where(Publication.id <= pub.id - KEEP))
    return pub


def load(db, full):
    """Replace the whole draft. Used by the first-run seed and by Restore."""
    for name in ("skills", "skill_categories", *SIMPLE):
        db.execute(delete(COLLECTIONS[name]["model"]))
    db.execute(delete(SiteText))
    db.flush()
    for k, v in full["text"].items():
        if k in TEXT_FIELDS:
            db.add(SiteText(key=k, value=v))

    def make(name, item, pos, **extra):
        keys = {x["key"] for x in COLLECTIONS[name]["fields"]}
        return COLLECTIONS[name]["model"](position=pos, **{**{k: v for k, v in item.items() if k in keys}, **extra})

    for name in SIMPLE:
        for i, item in enumerate(full[name]):
            db.add(make(name, item, i))
    for i, cat in enumerate(full["toolbox"]):
        c = make("skill_categories", cat, i)
        db.add(c)
        db.flush()
        for j, s in enumerate(cat["skills"]):
            db.add(make("skills", s, j, category_id=c.id))
    db.flush()
