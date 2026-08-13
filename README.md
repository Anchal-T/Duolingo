# Duolingo Clone

A functional Duolingo-style web application: a skill-tree learning path, a lesson
player with five exercise types, and transaction-safe gamification (XP, streaks,
hearts, daily goals, leaderboard).

- **Frontend** — Next.js (App Router, TypeScript), `frontend/`
- **Backend** — FastAPI + SQLAlchemy 2 + Alembic + SQLite, `backend/`
- Full design and rationale: [docs/design.md](docs/design.md)

Bonuses included: browser text-to-speech, persistent achievements, a weekly XP
league, Legendary challenges, dark mode, and a phone / tablet / desktop layout.

## Quick start

### Backend

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
cp .env.example .env            # adjust if needed
.venv/bin/alembic upgrade head  # create the schema
.venv/bin/uvicorn app.main:app --reload --port 8000
```

On first start the app seeds automatically (`DUOLINGO_AUTO_SEED=true`): one
Spanish course, two units, four skills, eight lessons covering all five exercise
types, a demo learner with mid-path progress, and four leaderboard users.
Seeding is idempotent — safe to run on every boot.

API docs: http://localhost:8000/docs · Health: http://localhost:8000/health

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local      # BACKEND_URL=http://localhost:8000
npm run dev                     # http://localhost:3000
```

The browser only ever talks to Next.js. `/api/backend/*` proxies to FastAPI and
relays cookies, so auth cookies stay `HttpOnly` and out of JavaScript.

### Seeded credentials

| Account | Email | Password |
| --- | --- | --- |
| Demo learner (mid-path progress) | `demo@duolingo.app` | `password123` |
| Pia / Victor / Grace / Bob (league) | `{name}@duolingo.app` | `password123` |

All four leaderboard users use the same password. Change
`DUOLINGO_SEED_CREDENTIALS_PASSWORD` for any non-demo environment.

## Architecture

```
Browser ──▶ Next.js App Router ── /api/backend/* proxy ──▶ FastAPI /api/v1
                                                              │
                                                              ▼
                                        Domain services (auth, lesson, gamification)
                                                              │
                                                              ▼
                                          SQLAlchemy 2 ──▶ SQLite (WAL, FK, busy_timeout)
```

- Next.js Server Components render page shells; the path, lesson player,
  exercise widgets, and modals are Client Components.
- FastAPI is the authorization authority: every protected router validates the
  JWT from an `HttpOnly` cookie. Access tokens are short-lived; refresh tokens
  are opaque, stored only as hashes, and rotate on every use.
- The lesson loop is one transactional flow: answer submission scores via typed
  evaluators, loses a heart on mistakes, and completion applies
  progress + XP + streak + daily activity atomically. `xp_events` and
  `heart_events` have unique attempt references, so double-award is impossible
  at the database level.
- Hearts regenerate lazily from `hearts_updated_at` (no cron); streak and
  daily-goal dates derive from the learner's timezone through an injectable
  clock, so all gamification logic is deterministically testable.

## Database schema (23 tables)

- **Content** — `courses → units → skills → lessons → exercises`, with
  `exercise_options`, `accepted_answers`, `word_bank_tokens`, `match_pairs`,
  and `skill_prerequisites` (supports a true path/tree, seeded linear).
- **Users** — `users`, `refresh_sessions`, `course_enrollments`.
- **Progress** — `lesson_attempts`, `exercise_attempts` (raw submitted answers,
  unique per exercise), `lesson_progress` (composite PK; skill crowns derive
  from these rows). Legendary completion is stored on `lesson_progress`, not as
  a second path.
- **Gamification** — `user_stats` (optimistic-lock `version` column),
  `xp_events` (immutable ledger; weekly league ranks sum this week’s rows),
  `daily_activity`, `heart_events`, `achievements`, `user_achievements`.

All timestamps round-trip as aware UTC via a custom `UtcDateTime` type; SQLite
runs with foreign keys, WAL, and a busy timeout on a single persistent process.

## API overview (`/api/v1`)

| Area | Endpoints |
| --- | --- |
| Auth | `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me` |
| Learning | `GET /courses`, `GET /courses/{id}/path` (lock states + crowns), `GET /lessons/{id}` |
| Lesson loop | `POST /lessons/{id}/attempts` (idempotent; `mode=standard\|legendary`), `GET /attempts/{id}`, `POST /attempts/{id}/answers`, `POST /attempts/{id}/complete` |
| Gamification | `GET /profile` (full badge catalog), `PATCH /profile/daily-goal`, `GET /leaderboard` (weekly XP + zones), `POST /hearts/refill` |

Errors use a stable envelope: `{"error": {"code", "message"}}`. `401` identity,
`403` locked/ownership, `409` stale/duplicate transitions, `422` malformed
commands. Correct answers are never included in lesson-start payloads.

## Tests & checks

```bash
# Backend: lint, types, tests
cd backend
.venv/bin/ruff check app tests
.venv/bin/mypy app
.venv/bin/pytest

# Frontend: types, unit tests, production build
cd frontend
npm run typecheck
npx vitest run --pool=threads
npm run build
```

## Deployment notes

- Vercel for the frontend (`BACKEND_URL` points at the hosted API).
- Railway/Render for FastAPI with a **persistent volume**: SQLite must not run
  on serverless or horizontally scaled workers.
- Set `DUOLINGO_SECRET_KEY` (≥ 32 bytes), `DUOLINGO_COOKIE_SECURE=true`, and a
  strong `DUOLINGO_SEED_CREDENTIALS_PASSWORD` in production.

## Assumptions

- One seeded Spanish course. Spoken prompts use the browser Speech Synthesis
  API (`speech_text` from the API, never hidden answers). There are no audio
  files; unsupported browsers hide the speaker button.
- Legendary is unlocked only after a lesson is completed. It lasts 90 seconds,
  uses 3 challenge lives (regular hearts are untouched), and awards 20 XP.
- Hearts regenerate at `DUOLINGO_HEART_REGEN_MINUTES` (default 30) per heart;
  the in-app "practice" action refills instantly (mocked, ledger-recorded).
- Streak: first activity = 1, same-day activity does not increment, yesterday
  extends, a gap resets to 1.
- Theme is `light` / `dark` / `system`, stored in `localStorage`, applied
  before first paint.

## Hosted demo

Public repository and a hosted demo are part of the assignment submission.
Point the frontend `BACKEND_URL` at a persistent FastAPI instance; SQLite
cannot run serverless. Do not invent demo URLs here — publish the real ones
with the repo.
