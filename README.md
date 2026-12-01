# Placement Intelligence Platform

An AI-driven placement intelligence and career optimization platform built with **FastAPI**, **PostgreSQL / SQLAlchemy**, **Groq**, and a **React + Vite + Tailwind CSS** frontend.

## Project Structure

```text
placement-intelligence-platform/
├── app/                # FastAPI backend, routers, models, schemas, services
├── data/               # Placement datasets, manifests, and processed fixtures
├── frontend/           # React + Vite + Tailwind CSS client
├── migrations/         # SQL migration drafts
├── scripts/            # Database bootstrap and admin management utilities
├── tests/              # Pytest test suite
├── .env.example        # Backend environment template
└── requirements.txt    # Python dependencies
```

---

## Prerequisites

- **Python** 3.11+
- **Node.js** 18+ and **npm**
- **PostgreSQL** (local or hosted)
- **Git**

---

## Local Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Anuragkumar262/placement-intelligence-platform.git
cd placement-intelligence-platform
```

### 2. Backend Setup (FastAPI)

Create and activate a virtual environment, then install Python dependencies:

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create your local `.env` from `.env.example` and fill in your credentials (`DATABASE_URL`, `JWT_SECRET_KEY`, `GROQ_API_KEY`, `ALLOWED_ORIGINS`):

```bash
cp .env.example .env
```

> **Note:** Never commit `.env` or real API keys/secrets to Git.

If you are setting up a brand-new empty PostgreSQL database, initialize the schema explicitly using `scripts/init_db.py`:

```bash
# PowerShell
$env:INIT_DB_DATABASE_URL="postgresql://<user>:<password>@localhost:5432/<dbname>"
python scripts/init_db.py --confirm
```

To manage T&P administrator accounts:

```bash
python scripts/manage_admin.py --list
python scripts/manage_admin.py --create <email> <password> --role tnp
```

Start the backend server:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000` (interactive docs at `http://127.0.0.1:8000/docs`).

### 3. Frontend Setup (React + Vite)

In a separate terminal:

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

The frontend dev server runs at `http://localhost:5173`.

---

## Running Tests & Checks

From the repository root (with `venv` activated):

```bash
pytest
```

From `frontend/`:

```bash
npm run lint
npm run build
```

---

## Team Collaboration Workflow

To avoid conflicts on `main`, teammates should work on feature branches and merge via Pull Requests:

1. **Sync with latest `main`:**
   ```bash
   git checkout main
   git pull origin main
   ```
2. **Create a feature branch:**
   ```bash
   git checkout -b feat/your-feature-name
   ```
3. **Make changes, verify tests, and commit:**
   ```bash
   git status
   git add <files>
   git commit -m "feat: concise description of your change"
   ```
4. **Push your branch and open a Pull Request on GitHub:**
   ```bash
   git push -u origin feat/your-feature-name
   ```
5. **Before committing:** Verify `git status` does not include `.env`, `venv/`, `node_modules/`, or local `.db` files.

---

## Supabase Keep-Alive Workflow

A scheduled GitHub Action (`.github/workflows/keep-supabase-alive.yml`) runs daily at `08:00 UTC` (and can also be triggered manually via `workflow_dispatch`) to run lightweight read queries against Supabase so the free-tier database does not auto-pause after 7 days of inactivity.

- Add the **Supabase Session Pooler** URI (IPv4-compatible, from **Supabase Dashboard → Connect → Session pooler**) as a repository secret named `SUPABASE_DB_URL` under **Settings → Secrets and variables → Actions**.
