# Hospital Management System with AI Symptom Checker

A full-stack hospital management web app built with **Flask + SQLite**, with an
**AI chatbot** (OpenAI API) for symptom checking, plus a REST API for managing
patients, doctors, appointments, and medical records.

---

## 1. What's inside

```
hospital_management_system/
├── app.py              # App factory, creates DB tables, starts the server
├── config.py           # Reads .env, sets DB path and OpenAI settings
├── extensions.py       # SQLAlchemy + Flask-Login instances
├── models.py           # User, Doctor, Patient, Appointment, MedicalRecord, ChatLog
├── auth.py             # /register /login /logout (session-based auth)
├── api.py              # The 10 REST API endpoints (patients/appointments/records)
├── chatbot.py          # /api/chatbot/symptom-check — calls OpenAI
├── views.py            # HTML page routes (dashboard, patients, appointments, chatbot)
├── requirements.txt
├── .env.example        # Copy to .env and put your OpenAI key here
├── templates/           # Jinja2 HTML pages
├── static/css/style.css
└── static/js/*.js       # Fetch calls to the REST API from the browser
```

## 2. How the pieces fit together

- **Flask app factory** (`app.py`) builds the app, wires up the database, and
  registers four **blueprints** (auth, api, chatbot, views) — this keeps
  login logic, the REST API, the AI chatbot, and the HTML pages in separate
  files instead of one giant script.
- **SQLite** (`instance/hospital.db`) is created automatically the first time
  you run the app — no separate database server needed. SQLAlchemy (the ORM)
  turns the Python classes in `models.py` into database tables.
- **Flask-Login** handles staff sessions: you register/login once, and a
  session cookie keeps you logged in for the dashboard and API calls.
- **The REST API** (`api.py`) is pure JSON in/out — it doesn't render HTML.
  The browser pages (`patients.html`, `appointments.html`) use plain
  JavaScript `fetch()` calls (in `static/js/`) to talk to these endpoints and
  update the table on the page without a full reload.
- **The AI chatbot** (`chatbot.py`) takes whatever symptoms the user types,
  sends them to OpenAI's chat completion API along with a system prompt that
  tells the model to act as a cautious triage assistant (not a diagnosing
  doctor), and returns the reply. Every conversation is also saved to the
  `ChatLog` table so you can show a "past AI chats" report later if you want.

## 3. The 10 REST API endpoints

| # | Method | Endpoint | Purpose |
|---|--------|----------|---------|
| 1 | GET | `/api/patients` | List all patients |
| 2 | POST | `/api/patients` | Create a patient |
| 3 | GET | `/api/patients/<id>` | Get one patient |
| 4 | PUT | `/api/patients/<id>` | Update a patient |
| 5 | DELETE | `/api/patients/<id>` | Delete a patient |
| 6 | GET | `/api/appointments` | List appointments (optional `?date=YYYY-MM-DD`) |
| 7 | POST | `/api/appointments` | Book an appointment (blocks double-booking a doctor) |
| 8 | PUT | `/api/appointments/<id>` | Reschedule / change status |
| 9 | DELETE | `/api/appointments/<id>` | Cancel an appointment |
| 10 | POST | `/api/records` | Add a medical record (diagnosis/prescription/notes) |

Two small helper endpoints are also included since the UI needs them:
`GET /api/doctors` and `GET /api/patients/<id>/records`.

Plus the AI endpoint: `POST /api/chatbot/symptom-check`.

All API routes require you to be logged in (session cookie), same as the
dashboard pages.

## 4. Setup — step by step

**Requirements:** Python 3.10+ installed.

1. **Unzip** the project and open a terminal inside the folder.

2. **Create a virtual environment** (recommended so this project's packages
   don't clash with anything else on your machine):
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up your `.env` file — this is where the OpenAI API key goes:**
   - Find the file `.env.example` in the project root.
   - Make a copy of it named exactly `.env` (remove `.example`).
   - Open `.env` in any text editor. You'll see:
     ```
     OPENAI_API_KEY=sk-paste-your-key-here
     SECRET_KEY=change-this-to-a-random-secret-string
     OPENAI_MODEL=gpt-4o-mini
     ```
   - Replace `sk-paste-your-key-here` with your real key from
     https://platform.openai.com/api-keys (starts with `sk-`).
   - Replace `SECRET_KEY` with any random string of your choice.
   - Save the file. **Never commit `.env` to GitHub** — `.gitignore`
     already excludes it, only `.env.example` (with no real key) should be
     pushed.

5. **Run the app:**
   ```bash
   python app.py
   ```
   The first run creates `instance/hospital.db` automatically and seeds 3
   demo doctors.

6. **Open your browser** at `http://127.0.0.1:5000`. You'll be sent to the
   login page — click "Register here" to create your first staff account,
   then log in.

## 5. Using it

- **Dashboard** — quick counts of patients, doctors, and scheduled visits.
- **Patients** — add/view/delete patients (calls endpoints 1, 2, 5).
- **Appointments** — book by picking a doctor, date, and time (calls
  endpoints 6, 7, 9). The API rejects a booking if that doctor already has a
  scheduled appointment at that exact date/time.
- **Symptom Checker** — type symptoms in plain language; the AI replies with
  possible causes, an urgency level, and which specialist to consider. This
  is general guidance only, not a diagnosis — the UI shows that disclaimer.

## 6. If the chatbot returns an error

- `"OPENAI_API_KEY is not set"` — you haven't created `.env` yet, or it still
  has the placeholder value. Redo step 4 above and restart the app
  (`Ctrl+C` then `python app.py` again — Flask only reads `.env` on startup).
- `"OpenAI request failed: ..."` — your key is invalid/expired, or your
  OpenAI account has no billing/credits set up. Check
  https://platform.openai.com/account/billing.

## 7. Notes for extending this for your portfolio

- Swap `OPENAI_MODEL` in `.env` to any model you have access to (e.g.
  `gpt-4o`) without touching code.
- To deploy (Render, Railway, PythonAnywhere, etc.), set `OPENAI_API_KEY` and
  `SECRET_KEY` as environment variables in the host's dashboard instead of a
  `.env` file — the code already reads from `os.environ`, so nothing changes.
- SQLite is great for a demo/portfolio project; for a "real" production app
  you'd swap the `SQLALCHEMY_DATABASE_URI` in `config.py` for PostgreSQL.
