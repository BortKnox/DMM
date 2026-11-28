# AGENTS.md — handoff brief for DMM

For anyone (person or coding agent) picking this repo up. Ten minutes here should be enough to start safely.
Product detail, history and the ordered roadmap live in [`memory/PRD.md`](memory/PRD.md). The public README is [`README.md`](README.md).

## What this is

DMM (Debrid Media Manager) is a **personal TorBox front end**: discover a film, pick a release, play it from a browser or from Harbor/Stremio. It is one unit of a personal workshop, built for the owner's own bench and published to be read, forked or borrowed from. **It is not a service.** Do not add accounts, hosting features, telemetry, monetisation or anything that assumes strangers will use one instance.

## Ground rules

1. **Read before writing.** `memory/PRD.md` says what is built, what is only planned and what was only observed once. Keep that honesty in anything you write.
2. **Docs and housekeeping are fair game; application code is not, unless asked.** Safe without asking: README and `docs/` fixes, link checks, typo and small doc corrections, this file, the PRD. Ask first before changing anything under `backend/` or `frontend/src/`, the root `index.html`, or anything that alters behaviour.
3. **No secrets, ever.** Provider keys are entered in Settings and live in MongoDB. Never put a key in code, `.env`, tests, fixtures, logs, commit messages or docs. Test files must keep `REDACTED` placeholders.
4. **Never generalise or invent playback claims.** Playback notes (`docs/FIELD-NOTES.md`) are observations on specific releases. Do not generalise them.
5. **State limits plainly.** No auth, readable keys in the database, playback can add a TorBox entry, conversion cannot seek past what is generated. If a doc or UI string implies otherwise, fix it.
6. **Prefer small, reviewable PRs.** Docs-only PRs are ideal. Never force-push, and do not delete branches.

## Branches (important)

`main` currently **lags** the work it documents. The real app is on `feature/discovery-desk` (PR #3, open). The README's clone command checks out that branch on purpose. Branch from `feature/discovery-desk` for anything that touches the app, and check PR #3's state before branching from `main`.

## Repo map

```
README.md, assets/readme/      public README and its editable SVG artwork
AGENTS.md                      this file
memory/PRD.md                  product notes, history, roadmap (kept at this path on purpose)
docs/                          GitHub Pages preview (index.html, browse.html, catalog.js),
                               FIELD-NOTES.md, REMOTE-ACCESS.md, screening-room.jpg
backend/server.py              FastAPI app, all /api routes (large; splitting is on the roadmap)
backend/cinemeta.py            keyless catalogue client
backend/tests/                 4 integration suites, 44 tests (see Tests)
frontend/src/pages/            Discover, Home (browse), Detail, Library, SearchResults, Settings, Stremio
frontend/src/components/       Layout (owns the .bench theme wrapper), MediaCard, Player, SourceRow, ...
frontend/src/components/ui/    stock shadcn/ui primitives; do not hand-edit
frontend/src/lib/api.js        backend origin and API calls
index.html (repo root)         owner's file; leave unchanged
design_guidelines.json         describes the underlying dark shell, NOT the visible theme
```

## Run it

You need Python 3, Node with **Yarn Classic 1.22.22**, MongoDB running, and optionally `ffmpeg` + `ffprobe` on the backend host's PATH. The README's "Run it" section has the exact PowerShell and shell commands. In short:

- Backend: venv, `pip install fastapi uvicorn httpx motor python-dotenv "pydantic>=2,<3"`, set `MONGO_URL` and `DB_NAME`, then `python -m uvicorn server:app --host 127.0.0.1 --port 8000 --reload` from `backend/`.
- Frontend: `yarn install`, set `REACT_APP_BACKEND_URL=http://localhost:8000`, `yarn start` from `frontend/`.
- Add the TorBox key in Settings. Cinemeta browsing needs no key.

Do **not** `pip install -r backend/requirements.txt`: it is a full environment freeze from the platform that generated the early code (it includes `emergentintegrations` and many unused SDKs). Trimming it is on the roadmap.

## Tests

The suites in `backend/tests/` are **integration tests against a running backend**, not unit tests. They read `REACT_APP_BACKEND_URL` (some files also read `/app/frontend/.env`, a path from the original hosted environment) and several expect real provider keys that are deliberately not in the repo. `backend/pytest.ini` pins `-n 2 --dist loadscope` (needs `pytest-xdist`); run serially with `-n 0`. Expect failures or errors on a machine without keys and a live backend. That does not mean the code is broken. Making them runnable locally is roadmap item 4. Recorded past results are in `test_reports/` (history, not live status).

## Design rules

- The visible look is the **bench theme**: `.bench` in `frontend/src/App.css` plus `pages/Discover.css` (paper `#e5e6de` / ink `#242723` / orange signal, mono labels, 4px radii, light default with a persisted dark toggle).
- That theme works by **remapping the older dark utility classes** (`text-slate-*`, `bg-blue-*`, `border-white/*`). New UI should use those classes or the bench variables (`--sheet --panel --fg --muted --line --accent`). Do not reintroduce the metallic-blue look and do not follow `design_guidelines.json` literally.
- Interactive controls need visible focus (`:focus-visible` is already themed) and a real label. Keep contrast in both light and dark.
- README and docs voice: first person from the owner, plain, workshop-bench language. No marketing, no "seamless", no promises about playback.

## Leftovers and what they are

| Path | What it is | Decision |
|---|---|---|
| `.emergent/` | Cron helpers, build image id and `system_deps.txt` (records the `ffmpeg` and `cron` versions) from the hosting platform that generated iterations 1–4 | Kept: platform-managed and harmless; `system_deps.txt` is useful evidence that FFmpeg is a hard dependency |
| `test_result.md` | That platform's testing-agent log; its header says do not edit or remove the protocol block | Kept untouched, excluded from the Pages build |
| `test_reports/` | JSON and XML results from iterations 1–4 | Kept as history |
| `memory/` | The platform's agent-memory folder; holds `PRD.md` | Kept; the README links to this path |
| `.gitconfig` | Committed bot identity (`emergent-agent-e1`) | Removed in the handoff PR; git never read it from the repo root |
| `tests/__init__.py` (repo root) | Empty stray package; real tests are in `backend/tests/` | Removed in the handoff PR |
| `frontend/README.md` | Create React App boilerplate (told you to use `npm`; this project uses Yarn) | Replaced with a short pointer in the handoff PR |

## Open decisions (owner's call, do not act unilaterally)

1. **Merge PR #3** so `main` matches its README.
2. **Third-party scripts:** `frontend/public/index.html` loads an Emergent script and a PostHog snippet. Keep, document or remove.
3. **Hot-linked logo/icon assets** on `static.prod-images.emergentagent.com` (add-on manifest logo, `api.js`, Library fallback, favicon): self-host them.
4. **Dormant PayPal "Pro supporter" code** in `server.py`: unused; remove deliberately.

## Before you open a PR

- Relative links in the README, `docs/` and this file resolve (a quick script or `grep` is enough).
- No keys or personal URLs in the diff.
- Docs say only what the code and the field notes support.
- Say in the PR description what you did **not** touch and why.
