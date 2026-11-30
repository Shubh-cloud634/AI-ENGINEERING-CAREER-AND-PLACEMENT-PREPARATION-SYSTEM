# Setup and operations

## Application

1. Install Python 3.14 and Node.js 20.19+ (this workspace uses Python 3.14 and Node 24).
2. Run `scripts/start.ps1`. It creates `.venv`, installs the locked backend packages and runs `npm ci`.
3. Visit `http://127.0.0.1:5173`. Use this exact hostname; the allowed origin defaults to it.
4. Create an account. No privileged account or production password is seeded.
5. `scripts/stop.ps1` stops only the recorded project processes after checking their command lines.

Manual terminals:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
npm.cmd --prefix frontend run dev
```

`backend/.env.example` lists supported settings. Copy it to `backend/.env` only if customization is needed. The default SQLite database is `backend/placement.db`; keep it private and back it up with the server stopped. Files are parsed in memory; extracted resume/JD text is stored in the database until the user deletes its record. Deleting a resume review does not delete interview context already copied into a session; remove that session separately. Records and generated responses are never automatically added to training data.

The local QA smoke script creates `qa-local@placement.test`, a synthetic test-only student. Its credential is deliberately non-secret and belongs only in local development. Do not publish this database. You should create your own account for personal work. No emails are sent.

## Ollama

Ollama was found installed with `llama3.1:8b`. The app is configured to reuse it.

```powershell
.\scripts\setup-ollama.ps1
# Only when choosing a model that is not already installed:
.\scripts\setup-ollama.ps1 -Model llama3.1:8b -Pull
```

Ollama must serve `http://127.0.0.1:11434`. If stopped, start the Ollama application or run `ollama serve`. Set `OLLAMA_MODEL` in `backend/.env` when changing models. The backend, not the browser, calls Ollama. Local inference needs no paid API key. The current machine's Ollama accepts `format: "json"`; the backend includes the schema in the request and validates every feedback object with Pydantic. Invalid feedback leaves the session unchanged. Requests time out after 180 seconds; only one local generation is active at a time. Context is limited to 4096 tokens; long resumes/transcripts may be truncated by Ollama and should be kept concise.

## Coding runner

Start Docker Desktop with its Linux engine, then:

```powershell
docker build -t placement-runner:local infra/runner
```

Code runs as a non-root user, with no network, read-only root filesystem, no capabilities, 96 MB memory, 0.5 CPU, 32-process limit and an 8-second wall-clock limit per hidden test. Candidate output is bounded before it reaches the API. Hidden expected outputs stay in the backend; code sees only one test input per container. Containers are forcibly removed on failure. Docker is not automatically installed, privileged, or exposed to the frontend. The API process requires access to the Docker engine: do not expose this development server publicly.

## Tests and builds

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests ml/tests/test_data.py -q
npm.cmd --prefix frontend run build
.\.mlvenv\Scripts\python.exe -m pytest ml/tests -q
```

Backend lock: `backend/requirements.lock`; frontend lock: `frontend/package-lock.json`. The optional ML stack is separate; see TRAINING.md.

## Authorization and security

All registered users are students. Administrative summary access requires role `admin`; assign it deliberately with `.venv/Scripts/python.exe scripts/make_admin.py your@email.example`. No role from a registration payload is trusted. Session tokens have 24-hour expiry and only their SHA-256 hashes are stored; passwords use Argon2id. Login issues a fresh session, logout revokes it, and password change revokes all sessions. Authentication errors are generic; login attempts are rate-limited. CSRF tokens are held in frontend memory and checked on authenticated mutations. Origin checking also covers login and registration.

For a hosted deployment: require HTTPS and `COOKIE_SECURE=true`, enforce ingress body-size limits, deploy behind a single configured origin, move rate limiting/queues to shared infrastructure, add database migrations and backups, use PostgreSQL, and isolate code execution on a dedicated worker. Current rate limiting and model concurrency are per-process; run one API worker locally. Email verification, reset-by-email and MFA are not implemented. Do not describe this build as production hardened.

Frontend acceptance tests: `npm.cmd --prefix frontend test`. Repeated startup now reuses recorded running project services rather than launching duplicates. Registration and password-change forms include password confirmation.
