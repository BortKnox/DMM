# AGENTS.md — handoff brief for DMM

For anyone (person or coding agent) picking this repo up. Ten minutes here should be enough to start safely.
Product detail, history and the ordered roadmap live in [`memory/PRD.md`](memory/PRD.md). The public README is [`README.md`](README.md).

## What this is

DMM (Debrid Media Manager) is a **personal TorBox front end**: discover a film, pick a release, play it from a browser or from Harbor/Stremio. It is one unit of a personal workshop, built for the owner's own bench and published to be read, forked or borrowed from. **It is not a service.** Do not add accounts, hosting features, analytics or telemetry of any kind, monetisation, or anything that assumes strangers will use one instance.

DMM began as a concept build in an agentic app builder (Emergent) and has no ongoing tie to it. Do not reintroduce its scripts, packages, hosted assets or conventions.

## Ground rules

1. **Read before writing.** `memory/PRD.md` says what is built, what is only planned and what was only observed once. Keep that honesty in anything you write.
2. **Docs and housekeeping are fair game; application code is not, unless asked.** Safe without asking: README and `docs/` fixes, link checks, typo and small doc corrections, this file, the PRD. Ask first before changing anything under `backend/` or `frontend/src/`, the root `index.html`, or anything that alters behaviour.
3. **No credentials in the repo, ever, in any form.** Keys are entered by the owner in Settings per session and live only in the running instance's database. Code, tests, fixtures, reports, docs, logs, commit messages and PR text carry `REDACTED` only. Need a key to test? Ask the owner to enter it, or read it from the environment at run time. Run `python scripts/check_secrets.py` before every commit (`git config core.hooksPath .githooks` automates it). If you find a real value anywhere, stop and tell the owner: deleting it is not enough, it must be rotated. See `CLAUDE.md`.
4. **Never generalise or invent playback claims.** Playback notes (`docs/FIELD-NOTES.md`) are observations on specific releases.
5. **State limits plainly.** No auth, readable keys in the database, playback can add a TorBox entry, conversion cannot seek past what is generated. If a doc or UI string implies otherwise, fix it.
6. **No third-party scripts or hot-linked assets.** Anything the app loads at runtime (images, scripts, fonts beyond the existing Google Fonts link) should live in this repo or be something the user configures.
7. **Prefer small, reviewable PRs.** Never force-push, and do not delete branches.

## Branches (important)

`main` is the real app: PRs #3 and #4 were merged into it on 2026-11-29. The old working branch `feature/discovery-desk` still exists (the Pages site and the field notes link to it) but is merged; branch from `main` for new work.

## Repo map

```
README.md, assets/readme/      public README and its editable SVG artwork
AGENTS.md                      this file (ends with the Handoff log)
CLAUDE.md                      standing rules for Claude: credentials, and the handoff note
scripts/check_secrets.py       scans staged changes, the tree or the history for real credentials
.githooks/pre-commit           runs that check on every commit once core.hooksPath is set
memory/PRD.md                  product notes, history, roadmap (path kept because the README links it)
docs/                          GitHub Pages preview (index.html, browse.html, catalog.js),
                               FIELD-NOTES.md, REMOTE-ACCESS.md, screening-room.jpg
backend/server.py              FastAPI app, all /api routes (large; splitting is on the roadmap)
backend/cinemeta.py            keyless catalogue client
backend/requirements*.txt      runtime pins; -dev adds the test tools
backend/tests/                 4 integration suites, 44 tests (see Tests)
frontend/src/pages/            Discover, Home (browse), Detail, Library, SearchResults, Settings, Stremio
frontend/src/components/       Layout (owns the .bench theme wrapper), MediaCard, Player, SourceRow, ...
frontend/src/components/ui/    stock shadcn/ui primitives; do not hand-edit
frontend/src/lib/api.js        backend origin and API calls
index.html (repo root)         owner's file; leave unchanged
test_reports/                  recorded results from iterations 1-4 (history, not live status)
```

## Run it

You need Python 3, Node with **Yarn Classic 1.22.22**, MongoDB running, and optionally `ffmpeg` + `ffprobe` on the backend host's PATH. The README's "Run it" section has the exact PowerShell and shell commands. In short:

- Backend: venv, `pip install -r backend/requirements.txt`, set `MONGO_URL` and `DB_NAME`, then `python -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload` from `backend/`.
- Frontend: `yarn install`, set `REACT_APP_BACKEND_URL=http://localhost:8000`, `yarn start` from `frontend/`.
- Add the TorBox key in Settings. Cinemeta browsing needs no key.

`requirements.txt` lists only what `server.py` and `cinemeta.py` import. After the platform cleanup, `yarn install` and `yarn build` succeed and the backend imports and serves `/api/` on exactly that set. There is no `yarn.lock` yet (roadmap item 3).

## Tests

The suites in `backend/tests/` are **integration tests against a running backend**, not unit tests. Install the tools with `pip install -r backend/requirements-dev.txt`. They read `REACT_APP_BACKEND_URL` (some files also read `/app/frontend/.env`, a path from the old hosted environment) and several expect real provider keys that are deliberately not in the repo: supply them through the environment at run time, never in a file. `backend/pytest.ini` pins `-n 2 --dist loadscope`; run serially with `-n 0`. Expect failures or errors on a machine without keys and a live backend. That does not mean the code is broken. These suites have **not** been re-run since the cleanup. Making them runnable locally is roadmap item 4. Recorded past results are in `test_reports/`.

## Design rules

- The visible look is the **bench theme**: `.bench` in `frontend/src/App.css` plus `pages/Discover.css` (paper `#e5e6de` / ink `#242723` / orange signal, mono labels, 4px radii, light default with a persisted dark toggle).
- That theme works by **remapping the older dark utility classes** (`text-slate-*`, `bg-blue-*`, `border-white/*`), whose base tokens are in `index.css` and `tailwind.config.js`. New UI should use those classes or the bench variables (`--sheet --panel --fg --muted --line --accent`). Do not reintroduce the metallic-blue look.
- Interactive controls need visible focus (`:focus-visible` is already themed) and a real label. Keep contrast in both light and dark.
- README and docs voice: first person from the owner, plain, workshop-bench language. No marketing, no "seamless", no promises about playback.

## Leftovers

Removed in the handoff PR: the old platform scaffolding and everything depending on it (full list in `memory/PRD.md` under Debt). What remains, and why:

| Path | What it is | Status |
|---|---|---|
| `memory/` | Folder name is a leftover convention; holds `PRD.md` | Kept: the README links the path |
| `test_reports/` | JSON and XML results from iterations 1–4 | Kept as history |
| `frontend/plugins/health-check/` | Generic webpack health endpoints, off unless `ENABLE_HEALTH_CHECK=true` | Kept: harmless |
| Emergent-hosted images | The add-on logo (3 places in `server.py`), `frontend/src/lib/api.js` and the Library fallback poster | **Still there**, hot-linked; see below |
| PayPal "Pro supporter" code | Dormant helpers and a `pro_users` collection in `server.py`, called by nothing | Remove deliberately, not as a side effect |

## Open decisions and blockers (owner's call)

1. **Retire `feature/discovery-desk`** once the Pages site and `docs/FIELD-NOTES.md` stop linking to it. It is merged and safe to delete.
2. **The logo.** The images above live on a host that is no longer part of this project and will eventually go away. Replacing them needs the logo file committed to this repo; once it is, point the add-on manifest, `api.js`, the Library fallback and a favicon at it. Do not invent a replacement mark.
3. **The PayPal code**: confirm it can go.

## Before you open a PR

- Relative links in the README, `docs/` and this file resolve (a quick script or `grep` is enough).
- `python scripts/check_secrets.py` is clean; no keys, personal URLs or third-party scripts in the diff.
- Docs say only what the code and the field notes support.
- If you touched the frontend or backend dependencies, say whether you ran `yarn build` and the backend import check.
- Say in the PR description what you did **not** touch and why.

## Handoff log

Append-only, newest last. One short dated entry per session: what changed, what is half-done, what the owner still has to decide. Never put a secret in here. Keep this section, and pass the same instruction on to the next instance.

- **2026-11-29** — Handoff PR (#4): PRD reconciled with the live app, this brief added, Emergent leftovers and the stale dependency freeze removed. The owner ruled that credentials never live in the repo, so early test credentials that had been committed were scrubbed from the whole git history (history was rewritten and force-pushed once: **old clones and old commit hashes are invalid; re-clone**), and the checker, hook and `CLAUDE.md` were added. The owner is rotating every provider key, so treat any key you ever see here as compromised. **Not fully closed:** closed PRs #1 and #2 still pin pre-scrub commits on GitHub, so the old values stay fetchable by commit hash until GitHub Support purges them; the owner has to request that. Still open: merge PR #3 then #4; the logo file (images still hot-linked from a CDN that is no longer part of this project); the dormant PayPal code; tests should read keys from the environment at run time. Tests were not re-run after the cleanup.
- **2026-11-29 (later)** — PRs #3 and #4 are merged into `main`, so `main` now matches its README. The credential scrub is live on every branch; the GitHub Support ticket for the old commits and closed PRs #1 and #2 was submitted, and a reply is pending. The owner has rotated the TorBox key; the free-tier keys are still to be swapped. Next: the logo file, the dormant PayPal code, and tests that read keys from the environment.
