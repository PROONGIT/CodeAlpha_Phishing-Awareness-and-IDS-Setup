# Secure Code Review — Flask Notes App

**Language / app audited:** Python 3 + Flask (small web app: register, login, search, notes, file upload/download, admin tools)
**Methods:** (1) static analysis with Bandit 1.9, (2) manual code review against the OWASP Top 10 / CWE, (3) proof-of-concept exploit tests run against the vulnerable and the fixed version.
**Files:** `vulnerable_app.py` (before), `secure_app.py` (after), `exploit_tests.py` (verification), `bandit_before.txt`, `bandit_after.txt`

---

## 1. Summary

| | Before | After |
|---|---|---|
| Bandit findings | 12 (5 High, 4 Medium, 3 Low) | 3 (all Low, informational) |
| Real vulnerabilities found | 17 | 0 exploitable |
| Exploit tests that succeeded | 12 / 12 | 0 / 12 |

**Key lesson:** Bandit caught only 8 of the 17 real problems. It does **not** detect XSS/SSTI, IDOR, CSRF, path traversal, open redirects, or broken access control, because these are logic and data-flow flaws. Static analysis and manual review are complementary; neither is enough alone.

---

## 2. Findings

Severity is a judgement combining impact and ease of exploitation.

| # | Vulnerability | Location | CWE / OWASP | Severity | Found by |
|---|---|---|---|---|---|
| 1 | SQL injection (login bypass: `admin' --`) | `/login`, `/register` | CWE-89 · A03 Injection | **Critical** | Bandit + manual |
| 2 | OS command injection (`host=1.1.1.1;id`) | `/ping` | CWE-78 · A03 | **Critical** | Bandit |
| 3 | Insecure deserialization → remote code execution (`pickle.loads`) | `/restore` | CWE-502 · A08 | **Critical** | Bandit |
| 4 | Debug mode on (Werkzeug console = RCE) + bound to `0.0.0.0` | `app.run` | CWE-94 / CWE-605 · A05 | **Critical** | Bandit |
| 5 | Broken access control: admin decided by client-set cookie `is_admin=1` | `/admin/users` | CWE-639/285 · A01 | **Critical** | Manual |
| 6 | Server-side template injection (`{{7*7}}` → 49, leads to RCE) | `/search` | CWE-1336 · A03 | **Critical** | Manual |
| 7 | Path traversal on download (`../secret.txt`) | `/download` | CWE-22 · A01 | **High** | Manual |
| 8 | Path traversal / unrestricted upload (`../pwn.txt`, any type, any size) | `/upload` | CWE-22/434 · A01/A04 | **High** | Manual |
| 9 | Weak password hashing: unsalted MD5 | `/register`, `/login`, `init_db` | CWE-327/916 · A02 | **High** | Bandit |
| 10 | Hard-coded Flask secret key (session forgery) | `app.secret_key` | CWE-798/259 · A02 | **High** | Bandit |
| 11 | Default admin credentials (`admin/admin123`) | `init_db` | CWE-1392 · A07 | **High** | Manual |
| 12 | Reflected XSS | `/search` | CWE-79 · A03 | **High** | Manual |
| 13 | IDOR: any visitor can read any note by ID | `/note/<id>` | CWE-639 · A01 | **High** | Manual |
| 14 | Password hashes exposed to admin endpoint | `/admin/users` | CWE-200 · A02 | Medium | Manual |
| 15 | No CSRF protection on state-changing requests | `/note`, all POSTs | CWE-352 · A01 | Medium | Manual |
| 16 | Open redirect via `?next=` | `/login` | CWE-601 · A01 | Medium | Manual |
| 17 | Session fixation, weak cookie flags, user echoed in error message, no security headers | `/login`, config | CWE-384/1004/209 · A05/A07 | Medium | Manual |

---

## 3. Remediation (what changed in `secure_app.py`)

| # | Fix |
|---|---|
| 1 | **Parameterized queries** everywhere (`execute("... WHERE username=?", (u,))`). Never build SQL with f-strings or `%`. |
| 2 | No shell. Input validated with `ipaddress.ip_address()` and passed as an argv list: `subprocess.run(["ping","-c","1",host])`. Endpoint restricted to admins. |
| 3 | Replaced `pickle` with `json` (data-only format). Rule: never unpickle data you did not produce yourself. |
| 4 | `debug=False`, bind to `127.0.0.1`; production runs behind gunicorn + HTTPS reverse proxy. |
| 5 | Role comes from the **server-side signed session** and is enforced by a `@login_required(role="admin")` decorator. Never trust cookies or headers the client can set. |
| 6, 12 | User input passed as a **template variable** (`render_template_string("...{{ q }}", q=q)`), so it is auto-escaped and never parsed as template code. Added a `Content-Security-Policy` header as defence in depth. |
| 7, 8 | `send_from_directory` for downloads; uploads use `secure_filename`, an **extension allow-list**, a **random server-side filename**, and `MAX_CONTENT_LENGTH` (2 MB). |
| 9 | `generate_password_hash` / `check_password_hash` (scrypt/PBKDF2 with per-password salt). Minimum password length enforced. |
| 10 | Secret key loaded from environment variable (`APP_SECRET_KEY`); app refuses to start without it. Use a secrets manager in production. |
| 11 | No default account; admin is created only if `APP_ADMIN_PASSWORD` is provided. |
| 13 | Ownership check in the query: `WHERE id=? AND owner=?`; login required. |
| 14 | Admin listing returns `id, username, role` only. |
| 15 | Per-session **CSRF token** verified on every POST/PUT/PATCH/DELETE (`hmac.compare_digest`). In real projects use Flask-WTF/CSRFProtect. |
| 16 | `next` accepted only if it is a local path (no scheme, no host, not `//`). |
| 17 | `session.clear()` on login; cookies `HttpOnly`, `SameSite=Lax`, `Secure`; generic "Invalid credentials" message; headers `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`. |

### Remaining Bandit notes (accepted)
Three Low findings (B404, B603, B607) remain for the `subprocess` import and the `ping` call. They are informational: the arguments are a fixed list plus a strictly validated IP address, so there is no injection path. Use an absolute path (`/bin/ping`) if you want to silence B607.

### Not implemented (recommended for production)
- Rate limiting / lockout on `/login` (Flask-Limiter) against brute force.
- Server-side session store or short session lifetime; logout endpoint.
- Content-type sniffing of uploads (e.g. `python-magic`) and malware scanning.
- Audit logging of logins, admin actions and failures.
- Dependency scanning (`pip-audit`), secret scanning (`gitleaks`), and a CI pipeline running Bandit on every commit.

---

## 4. Verification results (`exploit_tests.py`)

| Attack | Vulnerable app | Secure app |
|---|---|---|
| SQL injection (login bypass) | EXPLOITED | blocked |
| SSTI (`{{7*7}}` evaluated) | EXPLOITED | blocked |
| Reflected XSS | EXPLOITED | blocked |
| IDOR (read another user's note) | EXPLOITED | blocked |
| Forged `is_admin` cookie | EXPLOITED | blocked |
| Open redirect | EXPLOITED | blocked |
| Command injection | EXPLOITED | blocked |
| Pickle RCE | EXPLOITED | blocked |
| Path traversal (download) | EXPLOITED | blocked |
| Path traversal (upload) | EXPLOITED | blocked |
| CSRF (POST without token) | EXPLOITED | blocked |
| Weak password hash (MD5) | EXPLOITED | blocked |

Run it yourself: `pip install flask bandit && python exploit_tests.py` (the secure app needs `APP_SECRET_KEY`; the test script sets it).

---

## 5. Secure coding checklist (reusable)

1. **Never trust input** (forms, query strings, cookies, headers, files, JSON). Validate with allow-lists, then encode on output.
2. **Parameterize** every database query; never concatenate.
3. **Avoid dangerous sinks:** `eval`, `exec`, `pickle`, `os.system`, `shell=True`, string-built templates.
4. **Authenticate and authorize on the server**, on every request, including object-level ownership checks.
5. **Hash passwords** with scrypt/argon2/bcrypt; never MD5/SHA1; never store plaintext.
6. **Keep secrets out of code** (env vars / vault); rotate them.
7. **Defence in depth:** CSRF tokens, CSP and security headers, secure cookie flags, HTTPS only.
8. **Fail safely:** generic error messages to users, details to logs; debug off in production.
9. **Least privilege:** bind to localhost, restrict admin features, limit upload size and types.
10. **Automate:** Bandit + pip-audit + secret scan in CI, plus periodic manual review. For Java/Android, use Android Lint, SpotBugs/FindSecBugs and MobSF; for HTML/JS, ESLint security plugins and CSP evaluation.

> Choice of language: Python was used because you know it and Flask is widely used. The same classes of flaws (injection, broken access control, weak crypto) apply in Java (Spring) and JavaScript (Node/Express), only the fix syntax changes.
