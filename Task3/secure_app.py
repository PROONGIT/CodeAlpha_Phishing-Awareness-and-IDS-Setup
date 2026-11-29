import hmac
import ipaddress
import json
import os
import secrets
import sqlite3
import subprocess
from functools import wraps
from urllib.parse import urlparse

from flask import (Flask, abort, redirect, render_template_string, request,
                   send_from_directory, session)
from markupsafe import escape
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)

# --- Configuration -----------------------------------------------------------
# Secret comes from the environment, never from source code.
app.secret_key = os.environ["APP_SECRET_KEY"]
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("APP_HTTPS", "1") == "1",
    MAX_CONTENT_LENGTH=2 * 1024 * 1024,          # 2 MB upload cap
)
DB = os.environ.get("APP_DB", "app.db")
UPLOAD_DIR = os.path.abspath("uploads")
ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".pdf", ".txt"}


def get_db():
    return sqlite3.connect(DB)


def init_db():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT, role TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
    admin_pw = os.environ.get("APP_ADMIN_PASSWORD")      # no default password
    if admin_pw:
        db.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES ('admin', ?, 'admin')",
                   (generate_password_hash(admin_pw),))
    db.commit()


# --- Helpers: auth, CSRF, headers -------------------------------------------
def login_required(role=None):
    def deco(fn):
        @wraps(fn)
        def wrapper(*a, **kw):
            if "user" not in session:
                abort(401)
            if role and session.get("role") != role:     # server-side role, not a cookie
                abort(403)
            return fn(*a, **kw)
        return wrapper
    return deco


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)
    return session["csrf"]


@app.before_request
def check_csrf():
    if request.method in ("POST", "PUT", "PATCH", "DELETE"):
        sent = request.headers.get("X-CSRF-Token") or request.form.get("csrf_token", "")
        if not hmac.compare_digest(sent, session.get("csrf", "")):
            abort(400, "CSRF token missing or invalid")


@app.after_request
def security_headers(resp):
    resp.headers["Content-Security-Policy"] = "default-src 'self'"
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    return resp


def is_safe_redirect(target):
    p = urlparse(target or "")
    return target and not p.scheme and not p.netloc and target.startswith("/") and not target.startswith("//")


# --- Routes ------------------------------------------------------------------
@app.route("/csrf")
def csrf():
    return csrf_token()


@app.route("/register", methods=["POST"])
def register():
    u = request.form.get("username", "").strip()
    pw = request.form.get("password", "")
    if not (3 <= len(u) <= 32) or len(pw) < 10:
        abort(400, "Username 3-32 chars, password at least 10 chars")
    try:
        db = get_db()
        db.execute("INSERT INTO users (username, password, role) VALUES (?, ?, 'user')",
                   (u, generate_password_hash(pw)))
        db.commit()
    except sqlite3.IntegrityError:
        abort(400, "Registration failed")                # no enumeration detail
    return "registered"


@app.route("/login", methods=["POST"])
def login():
    u = request.form.get("username", "")
    pw = request.form.get("password", "")
    row = get_db().execute("SELECT username, password, role FROM users WHERE username=?", (u,)).fetchone()
    if row and check_password_hash(row[1], pw):
        session.clear()                                  # prevent session fixation
        session["user"], session["role"] = row[0], row[2]
        csrf_token()
        nxt = request.args.get("next")
        return redirect(nxt if is_safe_redirect(nxt) else "/")
    return "Invalid credentials", 401                    # generic message


@app.route("/search")
def search():
    q = request.args.get("q", "")
    # user input is passed as data and auto-escaped, never concatenated into the template
    return render_template_string("<h1>Results for {{ q }}</h1>", q=q)


@app.route("/note/<int:note_id>")
@login_required()
def get_note(note_id):
    row = get_db().execute("SELECT body FROM notes WHERE id=? AND owner=?",
                           (note_id, session["user"])).fetchone()      # ownership enforced
    if not row:
        abort(404)
    return str(escape(row[0]))


@app.route("/note", methods=["POST"])
@login_required()
def add_note():
    body = request.form.get("body", "")[:5000]
    db = get_db()
    db.execute("INSERT INTO notes (owner, body) VALUES (?, ?)", (session["user"], body))
    db.commit()
    return "ok"


@app.route("/upload", methods=["POST"])
@login_required()
def upload():
    f = request.files.get("file")
    if not f or not f.filename:
        abort(400)
    ext = os.path.splitext(secure_filename(f.filename))[1].lower()
    if ext not in ALLOWED_EXT:
        abort(400, "File type not allowed")
    name = secrets.token_hex(16) + ext                   # server-chosen name
    f.save(os.path.join(UPLOAD_DIR, name))
    return name


@app.route("/download")
@login_required()
def download():
    # send_from_directory rejects paths that escape UPLOAD_DIR
    return send_from_directory(UPLOAD_DIR, request.args.get("name", ""), as_attachment=True)


@app.route("/ping")
@login_required("admin")
def ping():
    try:
        host = str(ipaddress.ip_address(request.args.get("host", "127.0.0.1")))   # strict IP validation
    except ValueError:
        abort(400, "Invalid IP address")
    out = subprocess.run(["ping", "-c", "1", "-W", "2", host],       # argv list, no shell
                         capture_output=True, text=True, timeout=5, check=False)
    return "<pre>" + str(escape(out.stdout)) + "</pre>"


@app.route("/restore", methods=["POST"])
@login_required("admin")
def restore():
    try:
        data = json.loads(request.get_data())            # data-only format instead of pickle
    except ValueError:
        abort(400, "Invalid JSON")
    return json.dumps(data)


@app.route("/admin/users")
@login_required("admin")
def admin_users():
    rows = get_db().execute("SELECT id, username, role FROM users").fetchall()   # never expose hashes
    return json.dumps(rows)


if __name__ == "__main__":
    init_db()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    app.run(host="127.0.0.1", port=5000, debug=False)    # use gunicorn + HTTPS reverse proxy in production
