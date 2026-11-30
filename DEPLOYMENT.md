# 🚀 Placement Studio — Full Deployment Guide

**Stack:** React 19 + FastAPI + SQLite + Groq AI  
**Platform:** Render.com (free tier)  
**AI Model:** `llama-3.1-8b-instant` via Groq (replaces local Ollama for cloud)

---

## Architecture (Cloud)

```
Browser ──→ Render Static Site (React/Vite)
                │  /api/* requests
                ↓
          Render Web Service (FastAPI)
                │  GROQ_API_KEY
                ↓
            Groq Cloud API (LLM)
                │  SQLite
                ↓
          Render Persistent Disk (/data/placement.db)
```

---

## Step 1 — Get a Free Groq API Key

1. Go to **https://console.groq.com**
2. Sign up / Log in → **API Keys → Create API Key**
3. Copy the key (starts with `gsk_...`) — you'll need it in Step 4

> Groq free tier: 14,400 requests/day, 30 req/min on `llama-3.1-8b-instant` — plenty for a college project.

---

## Step 2 — Push Code to GitHub

```bash
cd C:\Users\shubh\OneDrive\Desktop\Major-1

# If not already a git repo:
git init
git add .
git commit -m "feat: add Render deployment config + Groq AI support"

# Push to GitHub (create a new repo at github.com first):
git remote add origin https://github.com/YOUR_USERNAME/placement-studio.git
git branch -M main
git push -u origin main
```

> **What to exclude** (already in `.gitignore`):  
> `.venv/`, `node_modules/`, `*.db`, `*.log`, `.env`, `ml/outputs/`, `ml/models/`, `ml/wheels/`

---

## Step 3 — Deploy the Backend on Render

1. Go to **https://dashboard.render.com** → **New → Web Service**
2. Connect your GitHub account and select the `placement-studio` repository
3. Configure:

| Field | Value |
|-------|-------|
| **Name** | `placementstudio-api` |
| **Region** | Singapore |
| **Branch** | `main` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r backend/requirements.txt` |
| **Start Command** | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --app-dir backend` |
| **Plan** | Free |

4. Under **Advanced → Add Disk**:
   - Name: `db-data`
   - Mount Path: `/data`
   - Size: 1 GB

5. Click **Environment → Add Environment Variables**:

| Variable | Value |
|----------|-------|
| `DATABASE_URL` | `sqlite:////data/placement.db` |
| `GROQ_API_KEY` | `gsk_your_key_here` ← paste your key |
| `GROQ_MODEL` | `llama-3.1-8b-instant` |
| `COOKIE_SECURE` | `true` |
| `ALLOWED_ORIGIN` | `https://placementstudio.onrender.com` ← update after frontend deploy |

6. Click **Create Web Service** — wait ~3 minutes for first deploy  
7. Note your backend URL: `https://placementstudio-api.onrender.com`

> **Test the backend:** Visit `https://placementstudio-api.onrender.com/api/health`  
> Should return: `{"status":"ok","version":"1.0.0"}`

---

## Step 4 — Deploy the Frontend on Render

1. Go to Render → **New → Static Site**
2. Select the same repository
3. Configure:

| Field | Value |
|-------|-------|
| **Name** | `placementstudio` |
| **Branch** | `main` |
| **Build Command** | `cd frontend && npm ci && npm run build` |
| **Publish Directory** | `frontend/dist` |

4. **Environment Variables:**

| Variable | Value |
|----------|-------|
| `VITE_API_BASE` | `https://placementstudio-api.onrender.com` |

5. Click **Create Static Site** — wait ~2 minutes  
6. Note your frontend URL: `https://placementstudio.onrender.com`

---

## Step 5 — Update Backend CORS Origin

Go back to the **backend service → Environment** on Render and update:

```
ALLOWED_ORIGIN = https://placementstudio.onrender.com
```

Then click **Save Changes** → backend will auto-redeploy (~1 min).

---

## Step 6 — Test the Full Stack

1. Open `https://placementstudio.onrender.com`
2. Register a new account
3. Test features:
   - ✅ Login / Register
   - ✅ Profile update
   - ✅ Resume upload
   - ✅ Quiz module
   - ✅ Interview practice (powered by Groq LLM)
   - ✅ Coach panel
   - ⚠️ Coding runner — Docker not available on Render free tier (shows helpful error message)

---

## Step 7 — (Optional) Create Admin Account

SSH into your Render service (or use the Shell tab in Render dashboard):

```bash
python backend/scripts/make_admin.py --email your@email.com
```

---

## Running Locally (Development)

The project still runs fully local with Ollama as before:

```powershell
# Start Ollama first
ollama serve
ollama pull qwen2.5:1.5b

# Start the app
.\scripts\start.ps1
```

For local dev with Groq instead of Ollama:
```powershell
# Create backend/.env with:
# GROQ_API_KEY=gsk_...
# GROQ_MODEL=llama-3.1-8b-instant
.\scripts\start.ps1
```

---

## Important Notes

### SQLite on Render Free Tier
- Render free tier **spins down** after 15 min of inactivity
- On spin-up, the persistent disk at `/data/placement.db` is re-mounted — **data is preserved**
- First request after spin-down takes ~30 seconds (cold start)

### Docker Coding Runner
- Docker is not available on Render free tier
- The coding submission endpoint returns a clear `503` error: *"Docker is required for isolated code execution"*
- To enable coding: upgrade to Render Standard plan (~\$7/mo) or deploy on a VPS with Docker

### Model Differences (Groq vs Ollama)
| Feature | Local Ollama | Groq Cloud |
|---------|-------------|------------|
| Model | `qwen2.5:1.5b` | `llama-3.1-8b-instant` |
| Response quality | Lower (1.5B) | Much higher (8B) |
| Speed | Fast (local GPU) | Very fast (Groq chips) |
| Cost | Free | Free (quota limited) |
| Privacy | 100% local | Groq processes prompts |

### Scaling Up
If you need more:
- **PostgreSQL**: Replace SQLite URL with Render's managed Postgres (add `psycopg2-binary` to requirements)
- **Redis rate limiting**: Replace in-memory `limit()` with Redis-backed counter
- **Coding sandbox**: Use Railway.app or a \$6/mo DigitalOcean droplet with Docker

---

## Files Created for Deployment

| File | Purpose |
|------|---------|
| `render.yaml` | Render Blueprint (auto-configure both services) |
| `backend/app/ai.py` | Updated — supports both Ollama and Groq |
| `backend/app/config.py` | Updated — added `GROQ_API_KEY`, `GROQ_MODEL` settings |
| `backend/app/modules/interviews.py` | Updated — `/status` reports Groq as ready |
| `frontend/vite.config.ts` | Updated — exposes `VITE_API_BASE` for production |
| `frontend/src/api.ts` | Updated — uses `VITE_API_BASE` in production builds |
| `backend/.env.production.example` | Reference env file for production |
| `backend/runtime.txt` | Tells Render to use Python 3.12 |
