<div align="center">

# 🔐 Cybersecurity Internship - @CODEALPHA

**Hands-on experience in cybersecurity principles and practices**

</div>

<p align="center">
  <img src="https://img.shields.io/badge/Skill-Cybersecurity-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Ver-Virtualbox%20v7.2-0070C0?style=flat-square&labelColor=000000" />
  <img src="https://img.shields.io/badge/Lab%20Setup-Network%20Intrusion%20Detection%20System-238F89?style=flat-square&labelColor=000000" />
  <img src="https://img.shields.io/badge/Python%20v3.14-0070C0?style=flat-square&labelColor=000000&logo=Python&logoColor=#3776AB" />
  <img src="https://img.shields.io/badge/Suricata%20v8.0.8-C00000?style=flat-square&labelColor=000000&logo=Socket&logoColor=white" />
  <img src="https://img.shields.io/badge/Kali%20Linux-v2026.3-E87500?style=flat-square&labelColor=000000&logo=kalilinux&logoColor=white" />
  <img src="https://img.shields.io/badge/Local%20Network-10.0.0.0%2F24-238F89?style=flat-square&labelColor=000000" />
  <img src="https://img.shields.io/badge/Web%20Dev-Phishing%20Awareness%20Training%20Online%20App-238F89?style=flat-square&labelColor=000000" />
  <img src="https://img.shields.io/badge/Penetration%20Testing-C00000?style=flat-square&labelColor=000000&logo=kalilinux&logoColor=white" />
  <img src="https://img.shields.io/badge/Skill-Virtualization-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Ethical%20Hacking-E87500?style=flat-square&labelColor=000000&logo=kalilinux&logoColor=white" />
  <img src="https://img.shields.io/badge/Skill-Linux-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Kali%20Linux-404040?style=flat-square&labelColor=C00000&logo=kalilinux&logoColor=white" />
  <img src="https://img.shields.io/badge/Skill-Network%20Security-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Skill-SIEM%20/%20XDR%20/%20EDR%20/%20SOAR%20/%20SOC-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Skill-Cybersecurity%20Awareness-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Skill-Training-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/Skill-Communication%20&%20Leadership-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/GitHub-404040?style=flat-square&labelColor=0070C0&logo=github&logoColor=white" />
  <img src="https://img.shields.io/badge/CodeAlpha-404040?style=flat-square&labelColor=C00000" />
  <img src="https://img.shields.io/badge/AZIAGBEDO%20KOKOU%20SODJINE%20-%20CCEP-C00000?style=flat-square" />
</p>

---

## 📌 🖥️ Internship Overview

This internship program offers hands-on experience in cybersecurity principles and practices. CodeAlpha is a leading software development company dedicated to building secure and resilient systems. The internship equips beneficiaries with skills to identify vulnerabilities, implement security measures, and conduct risk assessments. Interns practice network security, ethical hacking, encryption, and threat detection, gaining practical exposure through real-world projects. Expert mentorship and a collaborative environment prepare interns to contribute effectively to organizational security.

---

## ✳️ Tasks Navigation

- [**Task 1**](#-python-script---basic-network-sniffer)

- [**Task 2**](#-phishing-awareness-training---online-web-app)
  
- [**Task 3**](#-secure-coding-review--flask-notes-app)

- [**Task 4**](#-network-intrusion-detection-system---suricata)

---

# 🐍 Python Script - Basic Network Sniffer

---

## ✅ TASK 1 :

● Build a Python program to capture network traffic packets.

● Analyze captured packets to understand their structure and content.

● Learn how data flows through the network and the basics of protocols.

● Use libraries like `scapy` or `socket` for packet capturing.

● Display useful information such as source/destination IPs, protocols and payloads.

---

## 💎 My built solution

I wrote a Pyhton script **`network_sniffer.py`**, a Scapy-based sniffer that decodes Ethernet, IP, TCP/UDP/ICMP, ARP and DNS. It shows the Ethernet layer and payloads in the terminal, and saves everything to ./captures/capture_<timestamp>/.

The code file is available at **`/Task1/network_sniffer.py`**.

---

## 💎 What it does

It captures packets live with `sniff()` and decodes them layer by layer: Ethernet, then ARP or IPv4/IPv6, then TCP, UDP or ICMP, then DNS. Plain HTTP requests and responses are also recognised.

It prints source and destination IPs and ports, TTL, TCP flags, sequence numbers and the service name (HTTP, SSH, DNS and so on).

It shows payloads as a hex plus ASCII dump by default in the terminal. `--no-payload` hides them there, and they always stay in `packets.log`.

It saves everything automatically when you run `sudo python3 network_sniffer.py` with no options, into `./captures/capture_<timestamp>/`:

  - `capture.pcap`, `dns.pcap` and `http.pcap` for Wireshark.
    
  - `packets.log` with the full decoded text, and `packets.csv` with one row per packet.
    
  - `summary.txt` and `summary.json`.
    
  When you stop (Ctrl+C), it prints a summary covering:
  
  - packet and byte totals, duration and packets per second;
  
  - a per-protocol breakdown;
  
  - the top talkers, conversations and ports;
  
  - the DNS names queried and the HTTP requests seen.
 
---

### 📜 Files saved in each capture folder

These are what each saved file contains.

|File	|Contents|
|-----|-----|
|capture.pcap|	Every packet, readable in Wireshark.
|dns.pcap	|DNS only, the same as -f "udp port 53".
|http.pcap	|Plain HTTP only, the same as -f "tcp port 80".
|packets.log|	Every packet fully decoded, with payload dumps.
|packets.csv	|One row per packet, for Excel or pandas.
|summary.txt and summary.json|	The summary, as text and as JSON.

The .pcap files are written packet by packet, so Ctrl+C or kill never loses data.

---

### 🎯 What the summary reports

The summary reports :

- Packet and byte totals, duration and packets per second.

- A per-protocol breakdown with packet counts, bytes and percentages.

- The top source IPs, the top conversations and the top destination ports.

- Every DNS name that was queried.

- Every HTTP request line, with its Host header.

---

## 💎 How to run it

To run **`network_sniffer.py`**, install scapy then run the script as below:

```bash
sudo apt update
sudo apt install python3-scapy
sudo python3 network_sniffer.py
```

The other options are `-i` for the interface and `-e` to show MAC addresses. The filters use standard BPF syntax.

---

### 👉 Options (all optional)

-i interface, -c packet count, -f BPF filter, -l to list interfaces.

-t stops after a number of seconds.

-o sets the output folder.

-q turns off terminal output while still saving files.

--no-payload and --no-ether hide those parts in the terminal only.

--no-save writes no files.

---

### 👉 Things to try

- Run `ping 8.8.8.8` in another terminal and watch the ICMP echo request and reply.

- Run `curl http://example.com` with `-p` and you'll see the TCP handshake (SYN, SYN-ACK, ACK) followed by the plaintext HTTP request. HTTPS payloads will look like random bytes because they are encrypted.

- Run `nslookup` and compare the DNS query with its response.

---

## 📷 Screenshots

---

![1_scapy_installation.png](/Task1/1_scapy_installation.png)

---

![2_summary_1.png](/Task1/2_summary_1.png)

---

![3_summary_2.png](/Task1/3_summary_2.png)

---

## ⚖️ Liability Disclaimer

Only capture on networks you own or have written authorization to monitor.

This project is conducted in a controlled environment for educational purposes only. These techniques must never be applied to any system without explicit written permission from the owner.

Do not use anything from here to break the law. The author and CodeAlpha are not responsible for what you do with this knowledge. Every action you take is your own responsibility. Misuse can lead to criminal charges, heavy fines, loss of your job and a permanent record. 

---

# 🪝 Phishing Awareness Training - Online web app

---

## ✅ TASK 2 :

● Create a presentation or online module focused on phishing attacks.

● Explain how to recognize phishing emails and fake websites.

● Educate about social engineering tactics used by attackers.

● Provide best practices and tips to avoid falling victim.

● Include real-world examples and interactive quizzes for better engagement.

---

## 💎 My built solution

I built an interactive phishing awareness module as a shareable web page, with lessons, real-world examples and quizzes.

It's a course of about 25 minutes, accessible in English and French, with a progress bar that tracks the seven modules of the training. 

The **PhishGame** is an optional Module 8 that is a play-to-learn game.

The web application **Spot the Phish** is published and live. The link to the application is available in the [resources](#-tools--resources) section.

You can try the **Spot the Phish** web application by clicking on this link :  [https://spot-the-phish.com](https://proongit.github.io/CodeAlpha_Phishing-Awareness-and-IDS-Setup/)

---

## 💎 The "Spot the Phish" app description 

Spot the Phish is a bilingual (English and French) phishing awareness course delivered as one self-contained HTML file. 

The course has seven core modules, a fixed 10-question Mindset Quiz and an optional game called PhishGame with a bank of 50 questions. A progression bar at the top shows how much of the core course you have completed.

- **Audience:** staff, students and the general public in order to recognize phishing emails, fake websites and social engineering.
- **Languages:** English by default, with a switch to French at any time.
- **Works on:** any modern browser, on a computer or a mobile phone.

### Getting and opening the code file

The whole app is the single file **`/Task2/Spot the Phish.html`**; you can open it on your own computer or put it online as **`index.html`**. It does not require any server, setting or installation. So it can easily be shared hand-to-hand or downloaded.

1. **Save the file.** Keep `spot-the-phish.html` in any folder.
2. **Open it locally.** Double-click the file, or drag it into Chrome, Edge, Firefox or Safari. It runs straight from your disk.
3. **Publish it (optional).** Upload the same file to any static web host, such as GitHub Pages, Netlify or your organization's web server. Share the resulting address with learners.
4. **Share the published page (optional).** The page published from Claude is private until its owner shares it from the Share menu.

The page loads its fonts from Google Fonts, so a connection improves the look. Without internet it still works and falls back to your system fonts. To change anything, open the file in a plain text editor such as Notepad or VS Code; no build step is needed.

### Using the app

Work through the modules in order, or jump to any of them from the menu. The top bar has two lines: the full menu of eight links on the first line, then your progression, a "How is it calculated?" link and the EN/FR switch on the second.

| Module | What you do | How it counts |
| --- | --- | --- |
| 1. Basics | Read the types of phishing (phishing, spear phishing, whaling, smishing, vishing, BEC, quishing, fake sites) | Press **Done** |
| 2. Emails | Tap the 7 suspicious parts of a fake bank email; each one explains itself | Counts when all 7 are found |
| 3. Fake sites | Learn the parts of a web address, then judge 6 addresses as real or fake | Counts when all 6 are answered and score is at least 4/6 |
| 4. Social engineering | Read 7 manipulation tactics, each with a sample message and a counter | Press **Done** |
| 5. Habits | Tick the 11 safe habits; each ticked habit turns green | Counts when all 11 are ticked |
| 6. Real cases | Read 6 reported incidents with their lessons | Press **Done** |
| 7. Mindset Quiz | Answer 10 scenario questions | Counts when you reach at least a score of 6/10 |
| 8. PhishGame | Optional extra rounds of questions | Doesn't count for the general progression |

The EN/FR switch changes every text, including questions and explanations, without losing your place.

### Progression and scoring

Your progression is the number of core modules completed out of 7, so each module is worth about 14%. The bar therefore moves through 14%, 29%, 43%, 57%, 71%, 86% and 100%. PhishGame is optional and never changes it.

Modules 1, 4 and 6 are reading modules, so they have a **Done** button; press it again to undo. Modules 2, 3, 5 and 7 complete on their own once you finish their activity and get a mnimum required score of 60%. A card under the title lists the seven modules and shows a tick next to each one that counts.

Scores are kept separate from progression:

- **Module 2:** a counter shows how many of the 7 signs you have found.
- **Module 3:** each address gives instant feedback; the minimum required score to validate is 4/6.
- **Mindset Quiz:** 1 point per correct answer, out of 10. A score of 8 to 10 is "strong instincts", 6 to 7 is "solid base, revisit the missed modules", and 0 to 5 suggests another pass through modules 2 to 5. The minimum required score to validate is 6/10.
- **PhishGame:** 1 point per correct answer, scored per round out of 10 and in total out of 50. A minimum score of 6/10 is required to validate a round.

Progress and scores live in the open page and reset when you reload it. Only your language choice is remembered.

### Mindset Quiz

The Mindset Quiz is a fixed set of 10 scenario questions, always in the same order, so a learner can get familiar with them. The answer options also keep a fixed order.

1. Read the scenario and pick one of four answers.
2. The right answer turns green and a wrong pick turns red, followed by a short explanation.
3. Press **Next question** until the last one, then **See results**.
4. The results show your score out of 10, a short verdict, and an explanation for every question you missed.
5. Press **Try again** to replay, or **Go to PhishGame** to go further.

Reaching the results marks module 7 as complete, whatever your score. A retry replays the same 10 questions.

### PhishGame

PhishGame is an optional challenge of up to 5 rounds, each with 10 random questions drawn from a bank of 50. You need more than 50% in a round, which means at least 6 correct answers out of 10, to unlock the next one.

| Rule | How it works |
| --- | --- |
| Start | Press **Play Game**. The 50 questions are shuffled and Round 1 gets the first 10. |
| Scoring | 1 point per correct answer. There is no timer and no penalty for a wrong answer. |
| Passing a round | 6 or more out of 10 unlocks the next round. |
| No repeats | Each round takes the next 10 questions of the same shuffled list, so no question appears twice in a session. |
| Answer order | The four options are shuffled for every question. |
| Failing a round | 5 or fewer ends the session. You see your total, the rounds played and an explanation for each missed question. |
| Finishing | Passing Round 5 shows your total out of 50 and a review of missed questions. |
| New session | Press **New session** or **Play again**. The bank is reshuffled, so the questions, their order and the answer order all change. |

A full run of 5 rounds uses all 50 questions exactly once. A round you fail still uses up its 10 questions for that session. Progress through the rounds is shown by five numbered markers that fill in as you pass them.

### How questions are set and edited

The 50 PhishGame questions cover eight themes:

| Theme | Questions |
| --- | --- |
| Emails | 8 |
| Web addresses and fake sites | 7 |
| SMS, calls and chat scams | 7 |
| Social engineering | 6 |
| Good practices | 8 |
| After an incident | 5 |
| Work and payments | 5 |
| QR codes, apps and documents | 4 |

50 questions in the PhishGame bank, every round deals 10. With more than 50, each session draws a different 50, which adds variety. The Mindset Quiz is written for 10 questions, and its intro text and score verdicts use that number. The shuffling lives during the PhishGame and affects only that game; the Mindset Quiz uses no shuffle.

### Tips, limits and the mobile app

Use the course in two steps: take the Mindset Quiz first as a baseline, then play PhishGame for more depth. For a group session, ask learners to compare their results after each round and discuss the questions they missed.

Know these limits before you deploy it:

- **No saved results.** Scores are not stored or sent anywhere, so the web version suits self-study rather than tracking a team.
- **Easy to pass by luck.** With four options, a guesser can reach 6 out of 10 now and then. Raise the pass mark in the code if you need a stricter bar.
- **Fictional examples.** Banks, senders and addresses are invented, and training addresses end in `.example`. The real-world case summaries come from general knowledge, so check them before using the course in a formal training.

A mobile app version exists as an Expo (React Native) project with the same content and functions, and it also saves progress and language on the phone. 

---

## 📚Spot the Phish Documentation

My web app User Guide **`/Task2/Spot the Phish — User Guide.md`** and slides for its presentation to the public **`/Task2/Spot the Phish — Solution Presentation.pdf`** are documented and publicly available.

The code file is **`/Task2/Spot the Phish.html`**. 

---

## 📷 Screenshots

---

![1_top.png](/Task2/1_top.png)

---

![2_phishgame.png](/Task2/2_phishgame.png)

---

# 🔒 Secure Coding Review — Flask Notes App

---

## ✅ TASK 3 :

● Select a programming language and application to audit.

● Perform a code review to identify security vulnerabilities.

● Use tools like static analyzers or manual inspection methods.

● Provide recommendations and best practices for secure coding.

● Document findings and suggest remediation steps for safer code.

---

## 💎 My built solution




**Language / app audited:** Python 3 + Flask (small web app: register, login, search, notes, file upload/download, admin tools)
**Methods:** (1) static analysis with Bandit 1.9, (2) manual code review against the OWASP Top 10 / CWE, (3) proof-of-concept exploit tests run against the vulnerable and the fixed version.
**Files:** `vulnerable_app.py` (before), `secure_app.py` (after), `exploit_tests.py` (verification), `bandit_before.txt`, `bandit_after.txt`

---

### 1. Summary

| | Before | After |
|---|---|---|
| Bandit findings | 12 (5 High, 4 Medium, 3 Low) | 3 (all Low, informational) |
| Real vulnerabilities found | 17 | 0 exploitable |
| Exploit tests that succeeded | 12 / 12 | 0 / 12 |

**Key lesson:** Bandit caught only 8 of the 17 real problems. It does **not** detect XSS/SSTI, IDOR, CSRF, path traversal, open redirects, or broken access control, because these are logic and data-flow flaws. Static analysis and manual review are complementary; neither is enough alone.

---

### 2. Findings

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

### 3. Remediation (what changed in `secure_app.py`)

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

#### Remaining Bandit notes (accepted)
Three Low findings (B404, B603, B607) remain for the `subprocess` import and the `ping` call. They are informational: the arguments are a fixed list plus a strictly validated IP address, so there is no injection path. Use an absolute path (`/bin/ping`) if you want to silence B607.

#### Not implemented (recommended for production)
- Rate limiting / lockout on `/login` (Flask-Limiter) against brute force.
- Server-side session store or short session lifetime; logout endpoint.
- Content-type sniffing of uploads (e.g. `python-magic`) and malware scanning.
- Audit logging of logins, admin actions and failures.
- Dependency scanning (`pip-audit`), secret scanning (`gitleaks`), and a CI pipeline running Bandit on every commit.

---

### 4. Verification results (`exploit_tests.py`)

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

### 5. Secure coding checklist (reusable)

These are recommendations and best practices for secure coding.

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

---

# 🔐 Network Intrusion Detection System - Suricata

---

## ✅ TASK 4 :

● Set up a network-based intrusion detection system using tools like Snort or Suricata.

● 2. Configure rules and alerts to detect suspicious or malicious activity.

● 3. Monitor network traffic continuously for potential threats.

● 4. Implement response mechanisms for detected intrusions.

● 5. Optionally, visualize detected attacks using dashboards or graphs.

---

## 💎 My built solution



---

# 🔗 Tools & Resources

- **Scapy:** [https://scapy.net/](https://scapy.net/)
- **Python:** [https://docs.python.org/3/](https://docs.python.org/3/)
- **Spot The Phish plain link:** [https://proongit.github.io/CodeAlpha_Phishing-Awareness-and-IDS-Setup/](https://proongit.github.io/CodeAlpha_Phishing-Awareness-and-IDS-Setup/)
- **Phishing Detection Using Content-Based Image Classification**, Shekhar Khandelwal, Rik Das, 2022: [https://www.researchgate.net/publication/360234056_Phishing_Detection_Using_Content-Based_Image_Classification](https://www.researchgate.net/publication/360234056_Phishing_Detection_Using_Content-Based_Image_Classification)
- **Bandit:** [https://pypi.org/project/bandit/](https://pypi.org/project/bandit/)
- **OWASP Secure Coding Practices:** [https://owasp.org/projects/secure-coding-practices-quick-reference-guide](https://owasp.org/projects/secure-coding-practices-quick-reference-guide)
- **Suricata download:** [https://suricata.io/download/](https://suricata.io/download/)

---

# 👤 Author

**AZIAGBEDO KOKOU SODJINE**\
Certified Cybersecurity Educator Professional (CCEP)\
Computer Science Eng. | IT Security & Data science

LinkedIn: https://www.linkedin.com/in/kokou-sodjin%C3%A8-aziagbedo-434b2949

---

## 📌 Project Information

**Program Name:** Cybersecurity at CodeAlpha | **Tasks:** 2 and 4 | **Projects:** Phishing Awareness Training & Network IDS Setup | **Repository:** GitHub

