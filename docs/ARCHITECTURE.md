# Architecture and module contracts

```mermaid
flowchart LR
    U[Student browser] --> F[React feature modules]
    F -->|same-origin /api| A[FastAPI routers]
    A --> S[Session + CSRF + owner checks]
    S --> DB[(SQLite via SQLAlchemy)]
    A --> R[Resume rules and quiz bank]
    A --> O[Local Ollama interview adapter]
    A --> D[Restricted Docker coding adapter]
    F --> M[Browser camera / microphone / focus log]
    M --> L[Local preview and user download]
    C[Reviewed consented research data] --> B[Track B: LoRA]
    C --> T[Track C: BPE + custom Transformer]
    B --> E[Held-out evaluation]
    T --> E
    E -. explicit future promotion .-> O
```

## Boundaries

- The frontend never receives password hashes, session token digests or unanswered quiz keys.
- Session identity is provided by an HttpOnly cookie. CSRF is obtained at sign-in or `/auth/me` and held only in JS memory.
- Feature routes call shared owner checks before accessing records. The user ID comes from the session, never a request field.
- Interview state is server-owned. Each answer includes its expected turn; compare-and-swap prevents two concurrent answers from overwriting one another.
- Ollama is an outbound local backend dependency. It has no access to application credentials, Docker or database tools.
- Media, recordings, fullscreen and focus logs are frontend-local. The application has no media upload endpoint.
- ML experiments do not run in HTTP request handlers, and no application record is automatically used as a training example.

## Persistent entities

| Entity | Fields | Security |
|---|---|---|
| users | id, normalized email, name, password_hash, role, profile JSON | Argon2id password hash; public registration always student |
| sessions | token_hash, user_id, csrf, expires | Random token digest; expiry, logout and password-change revocation |
| records | id, user_id, kind, data JSON, created UTC | Owner-filtered queries; interviews, reviews, quizzes, assessments and coding results |

`records` is intentionally a small local modular storage interface, not a normalized analytics warehouse. Production migration should split large transcripts and introduce explicit migrations. Schema creation uses SQLAlchemy metadata at startup; destructive migrations are never automatic.

## Runtime constraints

Local single API worker, 24-hour sessions, 2 MB document upload, 30,000 resume characters, maximum 8 interview answers, 4096-token model context, 180-second generation timeout, original 16-question quiz bank and two coding exercises. History returns the latest 100 records; dashboard statistics currently summarize that window. Source text, limitations and readiness states remain visible rather than hidden behind a generic AI label.
