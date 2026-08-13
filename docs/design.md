# Duolingo Clone — System and Implementation Design

> Living document. Diagrams and decisions below drive the code; update this file
> whenever the architecture changes.

## Scope and architectural decisions

- Implement every must-have in the assignment plus the six bonuses: browser
  TTS, persistent achievements, a weekly XP leaderboard, Legendary challenges,
  dark mode, and responsive layouts.
- Use Next.js App Router + TypeScript in `frontend/`, FastAPI + Pydantic +
  SQLAlchemy 2 + Alembic in `backend/`, and SQLite as required.
- Use email/password authentication with Argon2 password hashes, short-lived
  access JWTs, rotating refresh sessions, and `HttpOnly`/`Secure` cookies. A
  same-origin Next.js backend proxy keeps cookies out of browser JavaScript;
  FastAPI remains the authorization authority.
- Keep the backend modular but small: HTTP routers, domain services for
  lesson/gamification transactions, ORM models, Pydantic schemas, and focused
  query modules. No generic repositories or speculative abstractions.
- One seeded Spanish course, four ordered skills across two units, two lessons
  per skill, all five exercise types, one primary learner, and several
  leaderboard learners.

## System architecture

```
Browser ── pages/interactions ──▶ Next.js App Router ── same-origin /api/backend/* ──▶ FastAPI REST API
                                                                                          │
                                                                                          ▼
                                                                       Domain services (lesson, gamification, auth)
                                                                                          │
                                                                                          ▼
                                                                    SQLAlchemy 2 ──▶ SQLite (WAL, FK, busy_timeout)
```

- Next.js Server Components provide page shells; interactive path nodes,
  exercise widgets, animated feedback, and modals are Client Components.
- The browser calls `/api/backend/*`; the Next.js route handler forwards allowed
  methods and cookies to FastAPI. Middleware only redirects when auth cookies
  are absent; every protected FastAPI router validates the JWT.
- FastAPI exposes versioned `/api/v1` endpoints and performs all answer
  validation, unlock checks, XP awards, heart changes, and streak updates.
  Correct answers are never included in lesson-start payloads.
- SQLite runs with foreign keys, WAL, and a busy timeout on a single persistent
  backend instance. SQLite is not placed in serverless or horizontally scaled
  workers.

## Backend modules

- `app/main.py` — FastAPI app factory, lifespan (migrate/seed), router mounting.
- `app/core/` — settings, JWT/Argon2 security, injectable `Clock`, error types.
- `app/db/` — engine factory with SQLite pragmas, session factory, declarative base.
- `app/models/` — ORM models (users, content, attempts, gamification).
- `app/schemas/` — Pydantic request/response contracts.
- `app/services/` — `AuthService`, `LessonService`, `GamificationService`,
  `AchievementService`, `PathQuery`, answer evaluators.
- `app/queries/` — focused read-model queries (path, weekly leaderboard, profile).
- `app/achievements/catalog.py` — static badge definitions.
- `app/api/v1/` — HTTP routers.
- `app/seed/` — content + idempotent seeder (speech text, badges, weekly XP).

## Database design

See the ER diagram and invariants in the assignment design. Key points:

- Integer surrogate PKs, UTC timestamps, explicit FKs, `CHECK` constraints,
  unique ordering constraints, indexes on every FK.
- Content is relational; only submitted answers use JSON (shape differs by
  exercise type).
- `xp_events.lesson_attempt_id` and `heart_events.exercise_attempt_id` are
  unique, making double-award impossible. Weekly league XP is the sum of
  `xp_events` in the current UTC Monday–Monday window.
- `user_achievements` is unique on `(user_id, achievement_id)`.
- Legendary runs are `lesson_attempts.mode = legendary` with `deadline_at` and
  challenge lives. Completing one writes `lesson_progress.legendary_completed_at`
  and does not increment `completion_count`.
- `user_stats.version` is an optimistic-lock column.
- Streak / daily activity dates derive from the learner timezone through the
  injected clock; heart regeneration is lazy (no cron).

## API surface

- Auth: `POST /api/v1/auth/register|login|refresh|logout`, `GET /api/v1/me`.
- Learning: `GET /api/v1/courses`, `GET /api/v1/courses/{id}/path`,
  `GET /api/v1/lessons/{id}`.
- Lesson loop: `POST /api/v1/lessons/{id}/attempts` (`mode` standard or
  legendary), `GET /api/v1/attempts/{id}`, `POST /api/v1/attempts/{id}/answers`,
  `POST /api/v1/attempts/{id}/complete` (`new_achievements` on success).
- Gamification: `GET /api/v1/profile` (catalog + earned badges), `GET /api/v1/leaderboard`
  (weekly XP, promotion/safe/demotion zones, period bounds),
  `POST /api/v1/hearts/refill`, `PATCH /api/v1/profile/daily-goal`.

Error envelope: `{"error": {"code": ..., "message": ...}}`. `401` invalid
identity, `403` locked lessons/ownership, `409` stale/duplicate transitions,
`422` malformed commands.

## Frontend modules

- `src/app/(auth)/login`, `src/app/(app)/learn`, `.../lesson/[lessonId]`,
  `.../leaderboard`, `.../profile`, `settings` (theme + spoken text), placeholder `shop`.
- `src/components/layout|path|lesson|gamification|theme|ui`.
- `src/features/lesson/lesson-reducer.ts` — single reducer/state machine
  (`loading | answering | feedback | advancing | completed | failed`). Legendary
  countdown is derived from `deadline_at`; the reducer does not tick.
- `src/lib/speech.ts` — Speech Synthesis wrapper; Settings can disable it.
- `src/lib/theme.ts` — `light` / `dark` / `system` with a pre-paint bootstrap script.
- `src/app/api/backend/[...path]/route.ts` — same-origin proxy forwarding
  cookies to FastAPI.
- CSS custom properties for the Duolingo palette, including `[data-theme="dark"]`;
  transitions/keyframes respect `prefers-reduced-motion`. Breakpoints: 640 /
  768–979 / 980 / 1280.

## Legendary rules

- Only a lesson the learner has already completed can start in Legendary mode.
- 90-second deadline, 3 challenge lives, 20 XP, no regular-heart loss.
- Time expiry and out-of-lives fail the attempt; the server is the authority.
- Path nodes on completed skills expose Practice and Legendary.
