# Startup Job Matcher

Upload your resume (PDF) and Startup Job Matcher will:

1. extract your skills,
2. match them against startup job openings stored in a database,
3. show your best matches, and
4. write a ready-to-send email to the startup's HR contact.

This is a student learning project built with Flask, Bootstrap 5, PostgreSQL, pdfplumber and scikit-learn.
All companies, people and email addresses in the seed data are fictional.

---

## How it works

```
resume.pdf ──pdfplumber──► text ──regex + aliases──► skills ──TF-IDF + overlap──► ranked jobs ──► email
```

| File | Job |
|---|---|
| `matcher/resume_parser.py` | Reads text from the PDF and gives a friendly error for scanned or empty files |
| `matcher/skill_extractor.py` | Finds known skills and their aliases with word-boundary regex (`js` → JavaScript; `java` is not matched inside `javascript`) |
| `matcher/job_matcher.py` | Scores each job: **0.6 × overlap + 0.4 × TF-IDF cosine** |
| `matcher/email_generator.py` | Fills the email template with your name, your top 3 matched skills and the HR contact |
| `models.py` | Database tables: `companies`, `jobs`, `skills` |
| `app.py` | Flask routes |
| `templates/` | Jinja + Bootstrap pages (`_job_cards.html` is shared by the results page and `/rematch`) |
| `static/js/main.js` | Upload validation, spinner, skill editing, sorting, copy and mailto |

**Scoring:**

- *Overlap* = the job's skills you have ÷ the skills the job needs. Easy to explain: "you have 4 of 5".
- *Cosine similarity* compares TF-IDF vectors. Skills that appear in almost every job (like Git) count for less than rare ones (like PyTorch).
  The vocabulary is learned from the job listings only, so a skill no job asks for is ignored. A skill that *other* jobs ask for still lowers the cosine a little.
  That's why scores rarely reach 100%, even when you meet every requirement.

**Privacy:** your name, email and skills live only in the Flask session (a signed cookie). Resumes are deleted as soon as they have been read, and the app never sends email.

---

## Run it locally

You need Python 3.11+ (3.9+ also works).

```bash
cd startup-job-matcher

# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 2. Install the dependencies
pip install -r requirements.txt

# 3. (Optional) settings: copy the example file. If DATABASE_URL is empty,
#    a local SQLite file (jobs.db) is used, so no database setup is needed.
cp .env.example .env

# 4. Create the tables and add 20 startups, 40 jobs and 80 skills
python seed_data.py

# 5. Start the app
flask run
```

Open **http://127.0.0.1:5000**.

> `seed_data.py` deletes and recreates all tables each time it runs.

### Run the tests

```bash
pytest
```

The tests cover skill extraction (aliases, word boundaries, `C++`/`C#`/`.NET`), matching (score formula, filters, sorting),
PDF parsing (including scanned/empty PDFs), the email generator and the full upload → results → email flow.

---

## Deploy: Render (app) + Neon (database)

### 1. Create the database on Neon
1. Sign up at <https://neon.tech> (free tier) and create a project.
2. Copy the **connection string**. It looks like
   `postgresql://user:password@ep-xxxx.region.aws.neon.tech/neondb?sslmode=require`

### 2. Put the code on GitHub
Push the `startup-job-matcher` folder to a GitHub repository. `.gitignore` already keeps out `venv/`, `.env` and `jobs.db`.

### 3. Create the web service on Render
1. On <https://render.com> choose **New → Web Service** and connect your repository.
2. Settings:
   - **Runtime:** Python 3
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `gunicorn app:app`
   - **Instance type:** Free
3. Under **Environment**, add:
   - `DATABASE_URL` = your Neon connection string
   - `SECRET_KEY` = a long random string (generate one with `python -c "import secrets; print(secrets.token_hex(32))"`)
   - `PYTHON_VERSION` = `3.11.9` (the `.python-version` file also sets this)
4. Click **Create Web Service** and wait for the deploy to finish.

### 4. Seed the Neon database once
Run the seed script **from your own computer**, pointing it at Neon:

```bash
DATABASE_URL="postgresql://...your neon string..." python seed_data.py
```

(On Windows PowerShell: `$env:DATABASE_URL="..."; python seed_data.py`)

Then open your Render URL, e.g. `https://startup-job-matcher.onrender.com`.

### Notes for production
- **Uploads are never stored.** Each PDF is parsed and deleted straight away, which matters because Render's disk is wiped on every restart.
- Free Render services go to sleep when idle, so the first request after a while can take ~30 seconds.
- Neon closes idle connections. `pool_pre_ping` in `config.py` reconnects automatically.

---

## Project structure

```
startup-job-matcher/
├── app.py              # Flask routes
├── config.py           # settings from environment variables
├── models.py           # database tables
├── seed_data.py        # fictional startups, jobs and skills
├── requirements.txt
├── .env.example
├── matcher/            # resume_parser, skill_extractor, job_matcher, email_generator
├── templates/          # base, index, results, _job_cards, job_detail, email_preview, about, 404
├── static/css/style.css
├── static/js/main.js
├── tests/              # pytest tests
└── uploads/            # temporary; files are deleted right after parsing
```
