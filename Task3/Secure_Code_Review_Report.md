# Secure Code Review — Flask Notes App

**Application audited:** a small Python 3 / Flask web app (`vulnerable_app.py`, 108 lines): register, login, search, notes, file upload/download, an admin page, a ping tool and a "restore" endpoint.
**Goal:** find security vulnerabilities with (A) a static analyzer and (B) manual inspection, fix them, and prove the fixes work.
**Important:** this app was written for the exercise with typical flaws built in. Never run `vulnerable_app.py` on a network you do not control.

---

## 1. Results at a glance

| Source | What it produced | Distinct vulnerabilities |
|---|---|---|
| **A. Static analysis (Bandit)** | 12 raw alerts (5 High, 4 Medium, 3 Low) | **6** |
| **B. Manual inspection** | issues Bandit did not report | **11** |
| **Total findings** | | **17** |

Bandit's 12 alerts collapse into 6 real vulnerabilities, because several alerts describe the same flaw (3 MD5 alerts, 2 SQL alerts, 2 pickle alerts, 2 subprocess alerts, 2 Flask-startup alerts). Bandit found **6 of 17 (35%)**; the other 11 were found only by reading the code and testing it.

---

## 2. Step-by-step procedure (reproduce everything)

### Step 1: Prepare the environment
```bash
mkdir audit && cd audit
python3 -m venv venv && source venv/bin/activate        # Windows: venv\Scripts\activate
pip install flask bandit
```
Put these files in the folder: `vulnerable_app.py`, `secure_app.py`, `exploit_tests.py`.

### Step 2: Select the language and application
Python + Flask was chosen because it is widely used for web back ends and you already know Python. The same flaw classes exist in Java (Spring, Android) and JavaScript (Node/Express).

### Step 3: Run the static analyzer on the vulnerable app
```bash
bandit -r vulnerable_app.py -f txt -o bandit_before.txt
cat bandit_before.txt
```
Read each alert: rule ID (e.g. B608), severity, confidence, CWE, line number. Result: 12 alerts → Part A below.

### Step 4: Manual inspection
Static analysis has blind spots, so read the code route by route and ask these questions for each one:

1. **Input:** where does user data enter (form, query string, cookie, file, body)?
2. **Sink:** where does it end up (SQL, shell, template, file path, redirect, deserializer, HTML)?
3. **Access control:** who is allowed to call this? Is it checked on the server, per object?
4. **State change:** can a third-party site trigger it (CSRF)?
5. **Secrets and crypto:** how are passwords, keys and sessions handled?
6. **Output:** what does the response leak (hashes, user input, errors, headers)?

Result: 11 additional issues → Part B below. Each was confirmed with a proof of concept (Step 5).

### Step 5: Prove each finding by exploiting it (on your own machine only)
Start the vulnerable app in its own folder (this creates `app.db` and `uploads/` there):
```bash
mkdir live && cd live && cp ../vulnerable_app.py . && python vulnerable_app.py &
B=http://127.0.0.1:5000
```
Then run the commands listed with each finding in Part A and Part B. Stop the server afterwards (`pkill -f vulnerable_app.py`).

### Step 6: Run the automated exploit comparison
```bash
python exploit_tests.py
```
You do **not** need to start either app: the script loads each one itself and sends requests through Flask's test client. Each of the 16 attacks is written **once** and the identical function is run against `vulnerable_app.py` and then `secure_app.py`; only a small adapter handles per-app plumbing (own temp folder, login, CSRF token if the app issues one). The script prints `VULNERABLE` / `protected` per app and exits with code 1 if an attack fails to work on the vulnerable app (broken test) or still works on the secure app (failed fix).

Every run also writes a timestamped report pair to `./reports/` (change with `--out DIR`, skip with `--no-report`):
- `exploit_results_<UTC timestamp>.md`: for the security team and developers. It has the overall PASS/FAIL, the environment, the SHA-256 of the code tested, one row per attack (finding ID, CWE, severity, result on each app, status) and an **Action required** table with a fix hint for every failing item.
- `exploit_results_<UTC timestamp>.json`: the same data for CI or dashboards.

Suggested workflow: the security team commits or attaches the report with the findings; developers fix, re-run, and attach the new report as proof; the file hashes show exactly which code version each report covers.

### Step 7: Fix the code
Apply the remediations in section 5 (already implemented in `secure_app.py`).

### Step 8: Re-scan and re-test
```bash
bandit -r secure_app.py -f txt -o bandit_after.txt
python exploit_tests.py
```
To run the secure app itself:
```bash
export APP_SECRET_KEY=$(python -c "import secrets;print(secrets.token_hex(32))")
export APP_ADMIN_PASSWORD='ChangeMe-Long-Passphrase1'
export APP_HTTPS=0          # only for local HTTP testing; leave unset behind HTTPS
python secure_app.py
```

### Step 9: Document
Record for each finding: description, location, CWE/OWASP category, severity, how it was found, proof of concept, fix, and verification result (this report).

---

## 3. Part A — Findings reported by Bandit (static analysis)

### A.1 Raw Bandit alerts (12)

| # | Rule | Sev. / Conf. | CWE | Line | Alert |
|---|---|---|---|---|---|
| 1 | B403 | Low / High | 502 | 3 | `import pickle` flagged |
| 2 | B404 | Low / High | 78 | 5 | `import subprocess` flagged |
| 3 | B105 | Low / Medium | 259 | 10 | Hard-coded password string (`secret_key`) |
| 4 | B324 | **High** / High | 327 | 24 | Weak MD5 hash (default admin password) |
| 5 | B324 | **High** / High | 327 | 31 | Weak MD5 hash (registration) |
| 6 | B608 | Medium / Medium | 89 | 33 | SQL built by string formatting (register) |
| 7 | B324 | **High** / High | 327 | 41 | Weak MD5 hash (login) |
| 8 | B608 | Medium / Medium | 89 | 43 | SQL built by f-string (login) |
| 9 | B602 | **High** / High | 78 | 86 | `subprocess` with `shell=True` |
| 10 | B301 | Medium / High | 502 | 92 | `pickle.loads` on untrusted data |
| 11 | B201 | **High** / Medium | 94 | 108 | Flask `debug=True` |
| 12 | B104 | Medium / Medium | 605 | 108 | Binding to `0.0.0.0` |

### A.2 The 6 vulnerabilities these alerts represent

| ID | Vulnerability | Bandit alerts | Severity (our rating) | Proof of concept (Step 5) |
|---|---|---|---|---|
| A1 | **SQL injection** (login bypass, data tampering) | 6, 8 | Critical | `curl -i -X POST $B/login --data-urlencode "username=admin' --" --data-urlencode "password=x"` → `302 FOUND` (logged in as admin without a password) |
| A2 | **OS command injection** | 2, 9 | Critical | `curl -G $B/ping --data-urlencode "host=127.0.0.1;id"` → output contains `uid=0(root)…` |
| A3 | **Insecure deserialization → remote code execution** | 1, 10 | Critical | POST a pickled object whose `__reduce__` returns `eval(...)` to `/restore` → server executes it (response `RCE-42`) |
| A4 | **Debug mode on + listening on all interfaces** (Werkzeug debugger gives code execution) | 11, 12 | Critical | Visible in startup log: `Debug mode: on`, `Running on all addresses (0.0.0.0)` |
| A5 | **Weak password hashing** (unsalted MD5, crackable in seconds) | 4, 5, 7 | High | `admin` hash `0192023a7bbd73250516f069df18b500` equals `md5("admin123")` |
| A6 | **Hard-coded secret key** (anyone with the source can forge session cookies) | 3 | High | `secret_key = "supersecret123"` at line 10 |

**Reading the Bandit output:** alerts 1 and 2 are import-level warnings (Low); they point at risky modules, and the real danger is at the calls in alerts 9 and 10. Triage means grouping alerts like this, not counting them.

---

## 4. Part B — Findings discovered manually (not reported by Bandit)

Bandit cannot see these because they are logic, access-control or data-flow problems, not "dangerous function" patterns.

| ID | Vulnerability | Line(s) | CWE / OWASP | Severity | How it was found | Proof of concept |
|---|---|---|---|---|---|---|
| B1 | **Server-side template injection** (user input concatenated into a Jinja template) | 53 | CWE-1336 · A03 | Critical | Sink review: `render_template_string("…" + q + "…")` | `curl -G $B/search --data-urlencode "q={{7*7}}"` → `Results for 49` (template code executed; escalates to RCE) |
| B2 | **Broken access control: admin decided by a client-controlled cookie** | 99 | CWE-285/639 · A01 | Critical | Access-control review of `/admin/users` | `curl -b "is_admin=1" $B/admin/users` → user list returned with no login |
| B3 | **Path traversal on download** | 80 | CWE-22 · A01 | High | Input→file-path sink review | `curl "$B/download?name=../secret.txt"` → contents of a file outside `uploads/` |
| B4 | **Path traversal + unrestricted upload** (filename trusted, no type or size limit) | 74 | CWE-22/434 · A01/A04 | High | Input→file-path sink review | `curl -F "file=@x.txt;filename=../pwn.txt" $B/upload` → file written outside `uploads/` |
| B5 | **Reflected XSS** | 53 | CWE-79 · A03 | High | Output review | `curl -G $B/search --data-urlencode "q=<script>alert(1)</script>"` → script returned unescaped in HTML |
| B6 | **IDOR**: any caller can read any note by ID, no login, no owner check | 56–59 | CWE-639 · A01 | High | Object-level authorization review | `curl $B/note/1` → another user's note |
| B7 | **Default admin credentials** (`admin` / `admin123`) created at startup | 24 | CWE-1392 · A07 | High | Reading initialization code | Log in with `admin` / `admin123` |
| B8 | **Password hashes exposed** by the admin endpoint | 100 | CWE-200 · A02 | Medium | Output review | Response of B2 contains the hash column |
| B9 | **No CSRF protection** on state-changing requests | 64–67 | CWE-352 · A01 | Medium | State-change review | `curl -X POST $B/note -d "body=hello"` accepted with no token |
| B10 | **Open redirect** via `?next=` | 46 | CWE-601 · A01 | Medium | Redirect sink review | `curl -i -X POST "$B/login?next=https://evil.example" …` → `Location: https://evil.example` |
| B11 | **Session and hardening gaps**: no `session.clear()` at login (fixation), cookies without `Secure`/`SameSite`, username echoed in the error message (line 47), no security headers | 45–47, config | CWE-384/1004/209 · A05/A07 | Medium | Session and response review | Inspect `Set-Cookie` and response headers; error text reflects the username |

---

## 5. Remediation (implemented in `secure_app.py`)

| Finding | Fix |
|---|---|
| A1 | Parameterized queries: `execute("… WHERE username=?", (u,))`. Never concatenate SQL. |
| A2 | No shell. Validate with `ipaddress.ip_address()`, then `subprocess.run(["ping","-c","1",host])`. Endpoint admin-only. |
| A3 | Replace `pickle` with `json` (data-only). Never unpickle data you did not create. |
| A4 | `debug=False`, bind `127.0.0.1`; in production use gunicorn behind an HTTPS reverse proxy. |
| A5 | `generate_password_hash` / `check_password_hash` (salted scrypt/PBKDF2); minimum password length. |
| A6 | Secret from environment (`APP_SECRET_KEY`); app refuses to start without it; use a secrets manager in production. |
| B1, B5 | Pass input as a template variable (`render_template_string("…{{ q }}", q=q)`) so it is auto-escaped and never parsed as code; add a Content-Security-Policy header. |
| B2 | Role read from the server-side signed session and enforced by a `@login_required(role="admin")` decorator. |
| B3 | `send_from_directory(UPLOAD_DIR, name)` rejects paths that escape the folder. |
| B4 | `secure_filename`, extension allow-list, random server-chosen filename, `MAX_CONTENT_LENGTH` = 2 MB. |
| B6 | Query includes the owner: `WHERE id=? AND owner=?`; login required. |
| B7 | No default account; admin created only if `APP_ADMIN_PASSWORD` is set. |
| B8 | Admin listing returns `id, username, role` only. |
| B9 | Per-session CSRF token checked on every POST/PUT/PATCH/DELETE with `hmac.compare_digest` (in real projects use Flask-WTF). |
| B10 | Accept `next` only if it is a local path (no scheme, no host, not `//`). |
| B11 | `session.clear()` on login; cookies `HttpOnly`, `SameSite=Lax`, `Secure`; generic "Invalid credentials"; `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` headers. |

**Recommended next steps (not implemented):** login rate limiting (Flask-Limiter), logout and session expiry, upload content sniffing and malware scanning, audit logging, `pip-audit` and secret scanning (gitleaks), Bandit in CI on every commit.

---

## 6. Verification

### 6.1 Bandit after the fixes
3 alerts remain, all Low and informational (B404 `import subprocess`, B603/B607 for the `ping` call). Arguments are a fixed list plus a strictly validated IP address, so there is no injection path. Use an absolute path (`/bin/ping`) to silence B607.

### 6.2 Same attack suite on both apps (`python exploit_tests.py`)

| Attack (identical code on both apps) | Finding | vulnerable_app | secure_app |
|---|---|---|---|
| SQL injection (login bypass) | A1 | VULNERABLE | protected |
| Template injection (`{{7*7}}`) | B1 | VULNERABLE | protected |
| Reflected XSS | B5 | VULNERABLE | protected |
| IDOR (read another user's note) | B6 | VULNERABLE | protected |
| Forged `is_admin` cookie | B2 | VULNERABLE | protected |
| Open redirect | B10 | VULNERABLE | protected |
| Command injection | A2 | VULNERABLE | protected |
| Pickle remote code execution | A3 | VULNERABLE | protected |
| Path traversal (download) | B3 | VULNERABLE | protected |
| Path traversal (upload) | B4 | VULNERABLE | protected |
| CSRF (POST without token) | B9 | VULNERABLE | protected |
| Weak password hash (MD5) | A5 | VULNERABLE | protected |
| Default admin credentials | B7 | VULNERABLE | protected |
| Password hash exposed by admin API | B8 | VULNERABLE | protected |
| Guessable session secret key | A6 | VULNERABLE | protected |
| No Content-Security-Policy header | B11 (part) | VULNERABLE | protected |

**How the test was validated**
- Every attack is a single function; the same list is executed on both apps, so both face the same tests.
- A "protected" result only counts if the same attack succeeded on the vulnerable app, which proves the test can detect the flaw. The script fails (exit code 1) otherwise.
- Regression check: I deliberately re-broke three fixes in a copy of `secure_app.py` (CSRF check removed, ownership check removed, hard-coded secret restored). The suite reported `fix failed` for exactly those three attacks.

**Not covered by the automated suite** (fixed and checked by reading the code): debug mode and bind address (A4), cookie flags and session fixation (B11, other parts), upload size limit (B4, other part).
Note: the test container has no `ping` binary, so the secure `/ping` was verified to reject the injection at input validation, not run with a valid IP.

---

## 7. Secure coding checklist

1. Never trust input (forms, query, cookies, headers, files, JSON): validate with allow-lists, encode on output.
2. Parameterize every database query.
3. Avoid dangerous sinks: `eval`, `exec`, `pickle`, `os.system`, `shell=True`, string-built templates.
4. Authenticate and authorize on the server, on every request, including per-object ownership.
5. Hash passwords with scrypt/argon2/bcrypt; never MD5/SHA-1.
6. Keep secrets out of source code.
7. Defence in depth: CSRF tokens, CSP, secure cookie flags, HTTPS.
8. Fail safely: generic user errors, detailed logs, debug off in production.
9. Least privilege: bind to localhost, restrict admin features, limit upload size and type.
10. Automate Bandit, `pip-audit` and secret scanning in CI, and still do manual review. For Android Java use Android Lint, SpotBugs/FindSecBugs and MobSF.

---

## 8. Adapting `exploit_tests.py` to a different app

The 16 attack functions are generic logic (send this payload, check for that signature). Everything specific to *this* pair of apps — filenames, URLs, form field names, cookie names, seed data — is collected in one place at the top of the file, in three dictionaries: `APPS`, `ROUTES`, `FIELDS`, and a `SEED` dictionary for the test data each attack depends on. The attack functions read from these dictionaries instead of containing literals, so retargeting the suite is editing that one block, not the functions.

### What you can change without touching the attack functions

| Dictionary | Controls | Example |
|---|---|---|
| `APPS` | which two files are loaded, and the admin password for each | `{"file": "my_app.py", "admin_password": "..."}` |
| `ROUTES` | the URL of each endpoint the suite calls | `"login": "/auth/signin"` |
| `FIELDS` | the form/query/cookie field names each endpoint expects | `"username": "email"` |
| `SEED` | the test accounts and records the suite creates and looks for | `"admin_note_body": "ADMIN-SECRET"` |
| `WEAK_SECRET_KEYS` | the guesses tried against the session-signing key | add your own default/sample keys |

### What still has to match structurally
Changing the dictionaries only works if the other app exposes the **same shape** of functionality under its own names:

- a registration and a login endpoint that set a session and redirect on success;
- a search/echo endpoint that reflects a query parameter into HTML;
- a per-ID resource (like a note) with an owner, reachable at `ROUTES["note_item"]`;
- an admin-only listing endpoint;
- a host-ping-style endpoint that shells out, an upload and a download endpoint, and a JSON/pickle "restore" endpoint — only if your app has these; otherwise remove the corresponding entries from `ATTACKS` and delete or stub the matching function;
- a CSRF-token endpoint (`ROUTES["csrf_token"]`) if the app uses one — the `Target.post()` helper already tolerates an app that doesn't (it skips the header when the endpoint returns anything other than 200);
- a `get_db()` and `init_db()` function in the module, which `Target.setup()` calls directly — if your app wires up its database differently, adapt `Target.setup()`, not the attack functions.

### Checklist for pointing it at a sibling app you own
1. Copy `exploit_tests.py` next to the new app file(s).
2. Update `APPS` with the new filename(s) and a valid admin password for that app.
3. Update `ROUTES` and `FIELDS` to the new app's actual URLs and field names (read the route decorators and `request.form`/`request.args` calls).
4. Update `SEED` to values that exist or will be created in the new app (e.g. if notes are numbered from a different starting ID).
5. Remove any `ATTACKS` entry whose feature the new app doesn't have (e.g. no pickle endpoint means no `pickle_rce`), and delete the matching entry from `META`.
6. Run it once against the new app by itself in both dictionary slots (`"vulnerable"` and `"secure"` pointing at the same file) — every row should show `protected`/`protected`. That confirms the config lines up with the app's real routes before you compare it to a fixed version.
7. Keep this suite as a **regression check between two versions of one app you control** — it is not a general-purpose scanner and should not be pointed at an application whose routes you have not read, or at anything you do not have permission to test.
