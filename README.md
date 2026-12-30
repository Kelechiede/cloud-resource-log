# Cloud Resource Log

A small cloud-cost tracker: a FastAPI backend with JWT login, full CRUD for simulated cloud instances, and a live Plotly dashboard.

**Live demo:** https://cloud-resource-log.onrender.com/dashboard
&nbsp;|&nbsp; **API docs:** https://cloud-resource-log.onrender.com/docs

> The demo runs on Render's free tier, which sleeps when idle. The first visit after a quiet period can take about 50 seconds to wake up.

![Dashboard](docs/screenshots/dashboard.png)

## What it does

- Tracks simulated cloud instances: name, type, region, vCPUs, RAM, hourly cost, status and uptime.
- Calculates the total cost of each instance (hourly cost x uptime hours).
- Shows a dashboard with summary cards, four charts (CPU, RAM, cost, uptime) and a detail table.
- Protects create, update and delete with a login. Reading data is public.
- Fills itself with sample data on startup, so the demo is never empty.

All data is simulated. There are no real cloud accounts or credentials anywhere in this project.

## Try the protected endpoints

1. Open the [API docs](https://cloud-resource-log.onrender.com/docs) and click **Authorize**.
2. Log in with the public demo account: username `demo`, password `DemoPass123!`.
3. Use `POST /instances`, `PUT /instances/{id}` or `DELETE /instances/{id}`, then refresh the dashboard.

The demo account is public on purpose. The data is simulated and resets whenever the service restarts.

![API docs](docs/screenshots/api-docs.png)

## Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/` | none | Welcome message |
| POST | `/auth/register` | none | Create an admin account |
| POST | `/auth/login` | none | Log in and receive a JWT |
| GET | `/instances` | none | List all instances with total cost |
| GET | `/instances/{id}` | none | One instance |
| POST | `/instances` | JWT | Create an instance |
| PUT | `/instances/{id}` | JWT | Update an instance (partial updates allowed) |
| DELETE | `/instances/{id}` | JWT | Delete an instance |
| GET | `/dashboard` | none | HTML dashboard with charts and table |

## Tech stack

Python, FastAPI, SQLAlchemy, SQLite, Pydantic, JWT (python-jose), bcrypt (passlib), Plotly, Uvicorn, Render.

## Run it locally

```bash
git clone https://github.com/Kelechiede/cloud-resource-log.git
cd cloud-resource-log
python -m venv .venv
source .venv/Scripts/activate      # Windows Git Bash. On macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open http://127.0.0.1:8000/dashboard and http://127.0.0.1:8000/docs.

The database file `cloud.db` is created on first start and seeded with 8 sample instances and the demo account.

## Configuration

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Signs login tokens. Set it in production. If it is missing, a random key is generated at startup, so tokens stop working after a restart. |

## Project layout

```
main.py          routes: auth, instances CRUD, dashboard
auth.py          password hashing and JWT creation and checking
models.py        SQLAlchemy tables: Admin, Instance
schemas.py       Pydantic request models
database.py      engine and session setup
seed.py          demo account and sample instances (fills empty tables only)
render.yaml      Render deployment settings
```

## Security notes

- Passwords are stored as bcrypt hashes, never in plain text.
- The signing key comes from the environment and is not stored in the repository.
- Values shown in the dashboard table are HTML-escaped, so a malicious instance name cannot inject script into the page.
- Registration is open so visitors can try the full flow. For a real deployment I would close it or require an invite.

## Known limitations and next steps

- SQLite on a free Render instance is not persistent. Moving to PostgreSQL would keep data across restarts.
- No automated test suite yet. The next step is pytest tests for auth and CRUD, run in CI.
- No pagination or filtering on `GET /instances`.
- No rate limiting on login.
