from flask import Blueprint, g, jsonify, request, session

from ..models import LoginAttempt
from ..security import check_login, current_owner, fail, require_owner, start_session, too_many_attempts

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@bp.get("/me")
def me():
    owner = current_owner()
    return jsonify(loggedIn=True, email=owner.email, csrf=session["csrf"]) if owner else jsonify(loggedIn=False)


@bp.post("/login")
def login():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return fail(400, "Enter your email and password.")
    email, password = body.get("email"), body.get("password")
    if not (isinstance(email, str) and isinstance(password, str)) or len(password) > 200 or len(email) > 254:
        return fail(400, "Enter your email and password.")
    if too_many_attempts(g.db):
        return fail(429, "Too many attempts. Wait 15 minutes, then try again.")
    owner = check_login(g.db, email, password)
    if not owner:
        g.db.add(LoginAttempt(ip=request.remote_addr or "?"))
        g.db.commit()
        return fail(401, "That email and password don't match.")
    start_session(owner)
    return jsonify(loggedIn=True, email=owner.email, csrf=session["csrf"])


@bp.post("/logout")
def logout():
    if (denied := require_owner()):
        return denied
    current_owner().session_version += 1  # ends sessions on every device
    g.db.commit()
    session.clear()
    return jsonify(loggedIn=False)
