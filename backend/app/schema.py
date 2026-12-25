"""One description of every editable field.

The API validates against it and the admin dashboard draws its forms from it, so
adding a field here (and a column in models.py for collections) is all it takes.
"""
import re
from urllib.parse import urlsplit

from . import models as m

ACCENTS = ["lavender", "violet", "blue", "cyan", "pink", "peach", "butter", "mint"]
ICONS = ["python", "sql", "pandas", "numpy", "excel", "matplotlib", "seaborn", "sklearn", "lightgbm", "features",
         "evaluation", "folds", "pytorch", "tensorflow", "transformers", "react", "flask", "vue", "sqlite", "git",
         "github", "dsa", "brain", "spark", "chip", "code", "education", "trophy", "scroll", "people", "pencil",
         "shield", "mail"]


def f(key, label, type="text", max=200, help="", **extra):
    return {"key": key, "label": label, "type": type, "max": max, "help": help, **extra}


# ---- single pieces of text, grouped the way the admin sidebar shows them ----
TEXT_GROUPS = [
    {"id": "home", "title": "Home", "fields": [
        f("profile.name", "Full name", required=True),
        f("profile.identity", "Portfolio identity"),
        f("hero.greeting", "Greeting"),
        f("hero.intro", "Introduction line", "area", 400),
        f("hero.primary", "Main button label", max=40),
        f("hero.secondary", "Second button label", max=40),
        f("resume.file", "Resume (PDF)", "pdf", help="Shown on Home and in Contact. Remove it to hide the buttons."),
        f("resume.label", "Resume button label", max=40),
        f("hero.art_alt", "Illustration description", max=300, help="Read aloud by screen readers."),
    ]},
    {"id": "about", "title": "About me", "fields": [
        f("about.heading", "Section heading"),
        f("about.lead", "Lead sentence", "area", 400),
        f("about.body", "Introduction", "area", 3000, "Leave an empty line to start a new paragraph."),
        f("about.facts", "Profile facts", "pairs"),
        f("about.window", "Profile window title", max=60),
        f("about.image", "Profile picture", "image"),
        f("about.image_alt", "Profile picture description", help="Read aloud by screen readers."),
        f("about.education_label", "Education label", max=60),
        f("education.institution", "Institution"),
        f("education.degree", "Degree", max=300),
    ]},
    {"id": "projects", "title": "Projects section text", "fields": [
        f("projects.heading", "Section heading"),
        f("projects.intro", "Section description", "area", 400),
        f("projects.open", "Card button label", max=40),
        f("projects.featured", "Featured label", max=40),
        f("projects.d_overview", "Detail heading: overview", max=60),
        f("projects.d_challenge", "Detail heading: challenge", max=60),
        f("projects.d_approach", "Detail heading: approach", max=60),
        f("projects.d_implementation", "Detail heading: implementation", max=60),
        f("projects.d_highlight", "Detail heading: technical highlight", max=60),
        f("projects.d_results", "Detail heading: results", max=60),
        f("projects.d_learned", "Detail heading: what I learned", max=60),
        f("projects.d_next", "Detail heading: next steps", max=60),
        f("projects.d_tech", "Detail heading: technology stack", max=60),
        f("projects.d_role", "Detail label: role", max=60),
        f("projects.d_type", "Detail label: type", max=60),
        f("projects.d_dataset", "Detail label: dataset", max=60),
        f("projects.l_github", "GitHub button label", max=40),
        f("projects.l_demo", "Live demo button label", max=40),
        f("projects.l_report", "Report button label", max=40),
        f("projects.l_close", "Close button label", max=40),
    ]},
    {"id": "experience", "title": "Experience section text", "fields": [
        f("experience.heading", "Section heading"),
        f("experience.intro", "Section description", "area", 400),
    ]},
    {"id": "toolbox", "title": "Toolbox section text", "fields": [
        f("toolbox.heading", "Section heading"),
        f("toolbox.intro", "Section description", "area", 400),
    ]},
    {"id": "exploring", "title": "Exploring section text", "fields": [
        f("exploring.heading", "Section heading"),
        f("exploring.intro", "Section description", "area", 400),
        f("exploring.status", "Status label", max=40),
    ]},
    {"id": "contact", "title": "Contact and footer", "fields": [
        f("contact.heading", "Section heading"),
        f("contact.intro", "Section description", "area", 400),
        f("contact.email", "Contact email", "email", 254, "The Say Hello button writes to this address."),
        f("contact.button", "Email button label", max=40),
        f("contact.subject", "Subject line for new emails", max=120),
        f("footer.text", "Footer text", "area", 400),
    ]},
    {"id": "navigation", "title": "Navigation and sharing", "fields": [
        f("nav.brand", "Name in the menu bar", max=40),
        f("nav.home", "Menu: Home", max=24), f("nav.about", "Menu: About", max=24),
        f("nav.projects", "Menu: Projects", max=24), f("nav.experience", "Menu: Experience", max=24),
        f("nav.toolbox", "Menu: Toolbox", max=24), f("nav.contact", "Menu: Contact", max=24),
        f("seo.title", "Browser tab title", max=80),
        f("seo.description", "Description in search results and link previews", "area", 300),
    ]},
    {"id": "alien", "title": "Alien companion", "fields": [
        f("alien.enabled", "Show the alien", "bool"),
        f("alien.speech", "Show speech bubbles", "bool"),
        f("alien.hello", "First hello", "list", 60, "One is picked at random each time."),
        f("alien.projects", "Near a project card", "list", 60),
        f("alien.section", "Arriving at a new section", "list", 60),
        f("alien.sleepy", "Falling asleep", "list", 60),
        f("alien.lost", "When a visitor scrolls back and forth", "list", 60),
    ]},
]
TEXT_FIELDS = {x["key"]: x for g in TEXT_GROUPS for x in g["fields"]}

_visible = f("visible", "Show on the website", "bool", default=True)

# ---- lists of things ----
COLLECTIONS = {
    "projects": {"model": m.Project, "title": "Projects", "one": "project", "name": "title", "fields": [
        f("title", "Title", max=140, required=True, group="Basics"),
        f("subtitle", "Subtitle", max=300, group="Basics"),
        f("summary", "Short description for the card", "area", 600, group="Basics"),
        f("category", "Category or type", max=120, group="Basics"),
        f("role", "Role", max=120, group="Basics"),
        f("dataset", "Dataset", max=200, group="Basics"),
        f("featured", "Feature this project", "bool", help="Shown first, in a larger card.", group="Basics"),
        {**_visible, "group": "Basics"},
        f("accent", "Accent colour", "accent", group="Look"),
        f("cover", "Cover image", "image", group="Look"),
        f("cover_alt", "Cover image description", max=200, help="Read aloud by screen readers.", group="Look"),
        f("gallery", "Screenshots", "images", group="Look"),
        f("tech", "Technologies", "tags", 60, group="Technologies and links"),
        f("github_url", "GitHub link", "url", 500, "Leave empty to hide the button.", group="Technologies and links"),
        f("demo_url", "Live demo link", "url", 500, group="Technologies and links"),
        f("report_url", "Report link", "url", 500, group="Technologies and links"),
        f("overview", "Overview", "area", 4000, group="Details"),
        f("challenge", "Problem or challenge", "area", 4000, group="Details"),
        f("approach", "Approach", "area", 4000, group="Details"),
        f("approach_points", "Approach points", "list", 500, group="Details"),
        f("implementation", "Implementation", "area", 4000, group="Details"),
        f("implementation_points", "Implementation points", "list", 500, group="Details"),
        f("highlight", "Technical highlight", "area", 2000, group="Details"),
        f("metrics", "Result figures", "metrics", help="Tick “On card” for the few that matter most.", group="Results and reflection"),
        f("results", "Results text", "area", 4000, group="Results and reflection"),
        f("learned", "What I learned", "list", 500, group="Results and reflection"),
        f("next_steps", "Next steps", "area", 2000, group="Results and reflection"),
    ]},
    "experiences": {"model": m.Experience, "title": "Experience", "one": "experience", "name": "role", "fields": [
        f("role", "Role", max=140, required=True, group="Basics"),
        f("organisation", "Organisation", max=140, group="Basics"),
        f("dates", "Dates", max=80, group="Basics"),
        f("summary", "Description", "area", 1500, group="Basics"),
        {**_visible, "group": "Basics"},
        f("compare_title", "Comparison title", max=140, help="Leave both values empty to hide the comparison bars.", group="Comparison bars"),
        f("compare_a_label", "First label", max=80, group="Comparison bars"),
        f("compare_a", "First value (%)", "percent", group="Comparison bars"),
        f("compare_b_label", "Second label", max=80, group="Comparison bars"),
        f("compare_b", "Second value (%)", "percent", group="Comparison bars"),
        f("metrics", "Achievement figures", "pairs", group="Achievements"),
        f("points", "Details", "list", 500, group="Achievements"),
    ]},
    "skill_categories": {"model": m.SkillCategory, "title": "Categories", "one": "category", "name": "name", "fields": [
        f("name", "Category name", max=80, required=True), f("accent", "Accent colour", "accent"), _visible]},
    "skills": {"model": m.Skill, "title": "Technologies", "one": "technology", "name": "name", "fields": [
        f("name", "Name", max=80, required=True), f("category_id", "Category", "category", required=True),
        f("icon", "Icon", "icon"), _visible]},
    "goals": {"model": m.Goal, "title": "Currently exploring", "one": "learning goal", "name": "title", "fields": [
        f("title", "Goal", max=120, required=True), f("note", "Note", max=240, help="Optional."),
        f("icon", "Icon", "icon"), _visible]},
    "socials": {"model": m.SocialLink, "title": "Social links", "one": "link", "name": "label", "fields": [
        f("label", "Label", max=60, required=True), f("detail", "Text beside it", max=120),
        f("url", "Link", "link", 500, "A web address, or mailto: followed by an email.", required=True),
        f("icon", "Icon", "icon"), _visible]},
}

EMAIL = re.compile(r"^[^@\s<>\"',;]+@[^@\s<>\"',;]+\.[^@\s<>\"',;]+$")
IMAGE = re.compile(r"^/(media/[0-9a-f]{32}|art/[a-z0-9/_-]+\.png)$")


PDF = re.compile(r"^/(media/[0-9a-f]{32}|files/[A-Za-z0-9_-]+\.pdf)$")


class Invalid(ValueError):
    def __init__(self, errors: dict):
        self.errors = errors
        super().__init__("Some fields need attention.")


def _string(v, limit):
    if not isinstance(v, str):
        raise ValueError("Enter text.")
    v = v.replace("\r\n", "\n").replace("\x00", "").strip()
    if len(v) > limit:
        raise ValueError(f"Keep this under {limit} characters (now {len(v)}).")
    return v


def _url(v, limit, mail=False):
    v = _string(v, limit)
    if not v:
        return v
    if mail and v.lower().startswith("mailto:"):
        if not EMAIL.match(v[7:].split("?")[0]):
            raise ValueError("That email address looks incomplete.")
        return v
    try:
        parts = urlsplit(v)
        ok = parts.scheme in ("http", "https") and parts.hostname and "." in parts.hostname and not re.search(r"\s", v)
    except ValueError:
        ok = False
    if not ok:
        raise ValueError("Enter a full link starting with https://")
    return v


def _image(v):
    v = _string(v or "", 200)
    if v and not IMAGE.match(v):
        raise ValueError("Pick an image from the library.")
    return v


def _rows(v, limit=60):
    if not isinstance(v, list) or len(v) > limit:
        raise ValueError(f"Use a list of up to {limit} items.")
    return v


def clean(field, v):
    t, limit = field["type"], field["max"]
    if t in ("text", "area"):
        v = _string(v, limit)
        return v if t == "area" else " ".join(v.split())
    if t == "email":
        v = _string(v, limit)
        if v and not EMAIL.match(v):
            raise ValueError("That email address looks incomplete.")
        return v
    if t == "url":
        return _url(v, limit)
    if t == "link":
        return _url(v, limit, mail=True)
    if t == "bool":
        if not isinstance(v, bool):
            raise ValueError("Choose on or off.")
        return v
    if t in ("list", "tags"):
        return [s for s in (_string(x, limit) for x in _rows(v)) if s]
    if t == "images":
        return [s for s in (_image(x) for x in _rows(v, 12)) if s]
    if t == "image":
        return _image(v)
    if t == "pdf":
        v = _string(v or "", 200)
        if v and not PDF.match(v):
            raise ValueError("Upload a PDF file.")
        return v
    if t in ("pairs", "metrics"):
        out = []
        for row in _rows(v, 24):
            if not isinstance(row, dict):
                raise ValueError("Each figure needs a label and a value.")
            item = {"label": _string(row.get("label", ""), 80), "value": _string(row.get("value", ""), 200)}
            if t == "metrics":
                item |= {"group": _string(row.get("group", ""), 60), "card": row.get("card") is True}
            if item["label"] and item["value"]:
                out.append(item)
            elif item["label"] or item["value"]:
                raise ValueError("Each figure needs both a label and a value.")
        return out
    if t == "percent":
        if v in (None, ""):
            return None
        if isinstance(v, bool):
            raise ValueError("Enter a number.")
        try:
            v = float(v)
        except (TypeError, ValueError):
            raise ValueError("Enter a number.") from None
        if not 0 <= v <= 100:
            raise ValueError("Enter a number from 0 to 100.")
        return v
    if t == "accent":
        if v not in ACCENTS:
            raise ValueError("Pick one of the colours.")
        return v
    if t == "icon":
        if v in ICONS:
            return v
        if isinstance(v, str) and v.startswith("/media/"):
            return _image(v)
        raise ValueError("Pick an icon.")
    if t == "category":
        if isinstance(v, bool) or not isinstance(v, int):
            raise ValueError("Pick a category.")
        return v
    raise ValueError("Unknown field.")


def validate(fields, data, partial=False):
    """Return only known, cleaned fields. Unknown keys are dropped, never stored."""
    if not isinstance(data, dict):
        raise Invalid({"_": "Expected a set of fields."})
    out, errors = {}, {}
    for field in fields:
        k = field["key"]
        if k not in data:
            if field.get("required") and not partial:
                errors[k] = "This can't be empty."
            continue
        try:
            out[k] = clean(field, data[k])
            if field.get("required") and out[k] in ("", None):
                raise ValueError("This can't be empty.")
        except ValueError as e:
            errors[k] = str(e)
    if errors:
        raise Invalid(errors)
    return out
