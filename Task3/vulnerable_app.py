import hashlib
import os
import pickle
import sqlite3
import subprocess

from flask import Flask, request, session, redirect, render_template_string, send_file, make_response

app = Flask(__name__)
app.secret_key = "supersecret123"          # hard-coded secret
DB = "app.db"
UPLOAD_DIR = "uploads"


def get_db():
    return sqlite3.connect(DB)


def init_db():
    db = get_db()
    db.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, owner TEXT, body TEXT)")
    db.execute("INSERT OR IGNORE INTO users (id, username, password, role) VALUES (1, 'admin', ?, 'admin')",
               (hashlib.md5(b"admin123").hexdigest(),))   # weak hash
    db.commit()


@app.route("/register", methods=["POST"])
def register():
    u = request.form["username"]
    p = hashlib.md5(request.form["password"].encode()).hexdigest()   # MD5, no salt
    db = get_db()
    db.execute("INSERT INTO users (username, password, role) VALUES ('%s', '%s', 'user')" % (u, p))  # SQLi
    db.commit()
    return "registered"


@app.route("/login", methods=["POST"])
def login():
    u = request.form["username"]
    p = hashlib.md5(request.form["password"].encode()).hexdigest()
    db = get_db()
    row = db.execute(f"SELECT username, role FROM users WHERE username='{u}' AND password='{p}'").fetchone()  # SQLi
    if row:
        session["user"], session["role"] = row
        return redirect(request.args.get("next", "/"))        # open redirect
    return "Invalid credentials for " + u, 401                # reflected input, user enumeration style


@app.route("/search")
def search():
    q = request.args.get("q", "")
    return render_template_string("<h1>Results for " + q + "</h1>")   # XSS + SSTI


@app.route("/note/<int:note_id>")
def get_note(note_id):
    db = get_db()
    row = db.execute("SELECT body FROM notes WHERE id=?", (note_id,)).fetchone()   # IDOR: no ownership check
    return row[0] if row else "not found"


@app.route("/note", methods=["POST"])
def add_note():
    db = get_db()
    db.execute("INSERT INTO notes (owner, body) VALUES (?, ?)", (session.get("user"), request.form["body"]))
    db.commit()                                               # no CSRF protection
    return "ok"


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files["file"]
    f.save(os.path.join(UPLOAD_DIR, f.filename))              # path traversal, no type/size check
    return "uploaded"


@app.route("/download")
def download():
    return send_file(os.path.join(UPLOAD_DIR, request.args["name"]))   # path traversal


@app.route("/ping")
def ping():
    host = request.args.get("host", "127.0.0.1")
    out = subprocess.check_output("ping -c 1 " + host, shell=True)     # command injection
    return out


@app.route("/restore", methods=["POST"])
def restore():
    data = pickle.loads(request.get_data())                   # insecure deserialization
    return str(data)


@app.route("/admin/users")
def admin_users():
    # trusts a client-controlled cookie instead of the server-side session
    if request.cookies.get("is_admin") == "1":
        rows = get_db().execute("SELECT id, username, password FROM users").fetchall()
        return str(rows)
    return "forbidden", 403


if __name__ == "__main__":
    init_db()
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    app.run(host="0.0.0.0", port=5000, debug=True)            # debug=True exposes Werkzeug console
