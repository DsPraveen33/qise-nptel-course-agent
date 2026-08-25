# Studyloop — Course Learning Agent

Studyloop is a personal course learning workspace that combines confirmed lesson progress, source-aware study material, practice questions, and safe browser automation visibility.

## Run & Operate

- `pnpm --filter @workspace/api-server run dev` — run the API server (port 5000)
- `pnpm --filter @workspace/course-learning-agent run dev` — run the Studyloop web app
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from the OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- Required env: `DATABASE_URL` — Postgres connection string

## Stack

- pnpm workspaces, Node.js 24, TypeScript 5.9
- API: Express 5
- DB: PostgreSQL + Drizzle ORM
- Validation: Zod (`zod/v4`), `drizzle-zod`
- API codegen: Orval (from OpenAPI spec)
- Build: esbuild (CJS bundle)

## Where things live

- `artifacts/course-learning-agent/src/App.tsx` — Studyloop routes and UI
- `artifacts/course-learning-agent/src/index.css` — visual tokens and global styles
- `artifacts/api-server/src/routes/course.ts` — course workspace API
- `lib/api-spec/openapi.yaml` — source of truth for the course API contract

## Architecture decisions

- The automation surface defaults to paused/manual-action when selectors are not verified; it never presents unconfirmed progress as complete.
- Course-specific DOM selectors are intentionally not guessed because the live QISe DOM is not available in the development environment.
- The first build uses a focused in-memory course service so the UI and interaction contract are usable while the local Playwright runner is calibrated.

## Product

- Overview dashboard with progress, mastery, recent activity, and automation checkpoint.
- Searchable lesson library and source-aware lesson details.
- Interactive practice with explanations and source lesson attribution.
- Settings surface for selector readiness, safety boundaries, reminders, and start/pause controls.

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

_Populate as you build — sharp edges, "always run X before Y" rules._

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
