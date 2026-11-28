# DMM — Debrid Media Manager: product notes

Last reconciled: 2026-11-28, against `feature/discovery-desk` (15 commits ahead of `main`, open as PR #3).
The README is the public face; this file is the working memory: what exists, why, and what to do next.
New here? Read `AGENTS.md` first, then this file.

## Mission and ethos

DMM is a **personal screening room**: find a film, pick a release, watch it where you are — a browser, or Harbor/Stremio on the media center. It is Unit 03 of the Bort Knox workshop.

- **Built for one bench first.** One trusted instance, shared settings, no accounts. Public so it can be read, forked or borrowed from — not run as a service. Issues and PRs may sit unanswered; forking is welcome.
- **Honest about limits.** Say what is built, what is planned and what was only observed once. Playback notes are observations on specific releases, never guarantees.
- **No shipped secrets, no phoning home.** Every key (TorBox, TMDB, optional OMDb, Fanart.tv, RPDB, TheTVDB) is entered per instance in Settings and stored in that instance's MongoDB. The app sends no analytics or telemetry.
- **The user is responsible** for the services they connect and the content they access. DMM ships no media catalogue and does not make paid provider access free.

Origin: the first concept pass was generated with Emergent, an agentic app builder, to replace the cluttered debridmediamanager.com with a clean TorBox-centred app (what is genuinely cached, library management, help caching what is missing) plus a Stremio/Harbor add-on. The project then moved out of the platform. **DMM has no ongoing tie to Emergent**; nothing here depends on it.

## Status (2026-11-28)

| Item | State |
|---|---|
| `main` | README, workshop artwork and `docs/` describe the feature branch; **its code is the older metallic-blue build** |
| `feature/discovery-desk` | Holds the real current app. PR #3 into `main` is open, 15 commits ahead, 0 behind |
| Handoff PR #4 | Docs, platform cleanup and dependency trim; targets `feature/discovery-desk` so it travels with #3 |
| Pages site (`docs/`) | Static preview: Cinemeta browsing and search only |
| Build checks | After the cleanup: `yarn install` and `yarn build` succeed; the backend imports and serves `/api/` on the trimmed `requirements.txt`. The integration tests were not run (they need a live backend and provider keys) |

**Until PR #3 merges, `main` and its README disagree.** That is the single most important open item.

## Architecture (as built)

- **Frontend** — React 19, react-router 7, Tailwind + shadcn/ui, TanStack Query, framer-motion, sonner, axios. Yarn Classic 1.22.22; there is no committed `yarn.lock`. Routes: `/` Discover, `/search`, `/browse/:type`, `/title/:mediaType/:tmdbId`, `/library`, `/settings`, `/stremio` (the add-on installer, labelled "plugin" in the UI).
- **Backend** — FastAPI, every route under `/api`, async `httpx`, Motor (MongoDB). `backend/server.py` (~1,435 lines) holds almost everything; `backend/cinemeta.py` (70 lines) is the keyless catalogue client. Env: `MONGO_URL`, `DB_NAME` required; `CORS_ORIGINS` optional. `backend/requirements.txt` lists only direct imports; `requirements-dev.txt` adds the test tools.
- **MongoDB collections** — `config` (one document: provider keys, enabled sources), `saved_releases` (Saved in DMM), `addon_installs` (add-on install records). `pro_users` is dormant (see Debt).
- **Catalogue** — Cinemeta by default (keyless: browse, search, IMDb metadata, seasons). TMDB when a key is set; OMDb ratings, Fanart.tv logos and RPDB posters enrich the TMDB path only.
- **Release sources** — seven adapters: The Pirate Bay (apibay), TheRARBG, EZTV, Nyaa, TorrentGalaxy, LimeTorrents, TorrentDownloads. Defaults enabled: apibay, therarbg, eztv. Results are merged by hash and checked against TorBox availability. YTS, 1337x and EXT.to are Cloudflare-walled and excluded. Adapters are third-party scrapes and will break without warning.
- **Debrid** — TorBox only (`checkcached`, create torrent, `requestdl`, `mylist`, control). `search-api.torbox.app` is unreachable and intentionally unused.
- **Playback** — direct file URL first; in-site player; optional FFmpeg conversion at `/api/stream/transcode` (host-allowlisted to TorBox domains; copies H.264, otherwise 720p H.264; first audio track to stereo AAC; fragmented MP4 stream). Needs both `ffmpeg` and `ffprobe` on the backend host.
- **Caching** — in-process TTL cache (sources 15 min, metadata 1 h, TorBox connection 60 s), warm-on-hover prefetch and a startup warm of trending and library.
- **Add-on** — per-instance manifest at `/api/stremio/{cfg}/…` (streams, library catalog, meta, resolve). Install links must not carry provider keys; this was fixed on the feature branch.

## Design system — two layers (read before touching UI)

1. **Underlying shell** (`frontend/src/index.css`, `tailwind.config.js`): the original dark, metallic blue/silver system — Outfit headings, Inter body, `#050507` ground, blue accents. Components are still written with these utility classes (`text-slate-*`, `bg-blue-*`, `border-white/*`).
2. **Bench theme** (`frontend/src/App.css`, `pages/Discover.css`): the visible "screening room" look — paper/ink palette (`#e5e6de` / `#242723`), orange signal (`#ff713f`), mono labels, 4px radii, light by default with a persisted dark toggle (`localStorage` key `discover-theme`). It is applied by a `.bench` wrapper in `Layout.jsx` that **remaps the dark utility classes** with attribute selectors (e.g. `.bench [class*="text-blue-"]`).

Consequence: do not "restore" the blue theme. For new UI, either use the existing utility classes (the bench remaps them) or the bench variables (`--sheet`, `--panel`, `--fg`, `--muted`, `--line`, `--accent`). The Discover page uses its own `--ink` / `--paper` / `--signal`. Consolidating the two layers is a worthwhile refactor, not an emergency. (The old `design_guidelines.json`, which described layer 1 only, was removed; its tokens live in the two files named above.)

## History

- **Iteration 1** — Discover, browse, TMDB search, title detail with cached badges, Library, Settings, Stremio add-on.
- **Iteration 2** — No shipped keys (Onboarding + Settings), four indexers, search relevance fix, TTL caches, OMDb/RPDB/Fanart enrichment, list/grid sources, "Cache Season".
- **Iteration 3** — Rebrand ("Debrid Media Manager by Bort Knox"; "Stremio" wording replaced by "plugin" in the UI), seven indexers, real pagination, sort and filter on sources, Library cover art, in-site player, per-key Test buttons.
- **Iteration 4** — Warm-on-hover and startup warm, "Disconnect & erase keys", FFmpeg universal playback with auto-fallback.
- **Discovery-desk** (the 15 commits on the feature branch) — session-steered Discover home with mood picks; keyless Cinemeta browsing, search and episodes; release filters (multi-select, size); Saved in DMM vs TorBox downloads split; title saves and episode-aware matching; native-player URLs and Harbor release configuration; configurable poster and page sizes; catalogue failure retry; playback field notes; the bench theme across all tabs; the published Pages catalogue.
- **Platform cleanup (PR #4)** — removed the Emergent scaffolding and everything that depended on it (see Debt).

## Known limits (state these plainly in any docs)

- No authentication or per-user isolation. Not for public hosting.
- Provider keys are stored as readable values in MongoDB. "Disconnect" clears the main key fields; it does not erase backups, installation records or old links.
- Playing or resolving a release can add it to the TorBox account; DMM never auto-deletes it.
- Cache & Play submits and returns; it does not wait for the cache and then start playback.
- Server conversion streams sequentially: no Range delivery, no restart from a timestamp. Do not assume seeking works past what has been produced. One recorded 35–45 s stall during conversion; long-session stability is unchecked.
- Season cache handles at most 30 episodes and may skip missing or failed results.
- TheTVDB has a credential test only; the supplied key failed v4 login (legacy/pin key).
- Direct playback was confirmed on one 720p release; a DDP 5.1 release gave picture with no audio. See `docs/FIELD-NOTES.md`.

## Roadmap — in order

**P0 — ship**
1. **Merge PR #3, then #4** (or #4 into the feature branch first) so `main` matches its README. Until then the README's run commands deliberately clone `feature/discovery-desk`.
2. **Re-add the logo and stop hot-linking it.** The add-on manifest logo (three places in `server.py`), `frontend/src/lib/api.js` (logo and icon), and the Library fallback poster still point at images on Emergent's CDN (`static.prod-images.emergentagent.com`). They are the last Emergent references in the code. They will break when that host goes away. Needs the logo file committed to the repo (blocked on the owner supplying it); the favicon was removed in PR #4 for the same reason and returns with it.

**P1 — make it continuable**
3. **Commit a `yarn.lock`** so installs are reproducible. None is committed today.
4. **Make the tests runnable locally.** Provider keys must come from environment variables at run time, never from a file. They read `REACT_APP_BACKEND_URL` and some also read `/app/frontend/.env` (a path from the old hosted environment), and some expect real provider keys. Add a one-command local run, a fixture for the "cached" hash and clear skips when keys are absent.
5. **Split `server.py` into routers** (config, catalogue, sources, torbox, library, stremio, stream). Pure refactor; run the suite before and after.

**P2 — features**
6. Range-capable conversion delivery so seeking works.
7. Trakt sync (needs a Trakt app client id and secret; OAuth).
8. AI search (planned; not built).
9. Wire TheTVDB or drop it from Settings.
10. Consolidate the two design layers into one token set.

## Debt

- **Dormant PayPal "Pro supporter" code** in `server.py` (`PAYPAL_TIERS`, `grant_pro`, `pro_status`, PayPal keys in `get_keys`, the `pro_users` collection). No route or UI calls it. It contradicts "I do not run it as a service". Remove in a deliberate commit, not as a side effect.
- **Removed in PR #4** (all Emergent-era): the `.emergent/` folder; `test_result.md` (its testing-agent log); `design_guidelines.json`; the unused `frontend/src/constants/testIds/`; the Emergent script, error-suppressor and PostHog snippet in `frontend/public/index.html` (the PostHog snippet was configured with session-recording options and reported to an Emergent host); the `@emergentbase/visual-edits` dev dependency (fetched from an Emergent host, so `yarn install` would have failed once it went away) and its `craco.config.js` hook; the unused `emergentintegrations` and `litellm` entries in `requirements.txt` (one a wheel on an Emergent host); the bot `.gitconfig`; the empty root `tests/__init__.py`; and the stock CRA `frontend/README.md`.
- **Credentials** — a set of early test credentials had been committed in test files and reports; they were scrubbed from the whole history on 2026-11-29 and the keys are being rotated. The standing rule, the checker and the hook are described in `AGENTS.md` and `CLAUDE.md`.
- **Kept on purpose** — `memory/` (the folder name is a leftover convention; the path stays because the README links to it), `test_reports/` (iteration 1–4 results, history only), and `frontend/plugins/health-check` (generic, off unless `ENABLE_HEALTH_CHECK=true`).
- **Pages build** — `_config.yml` excludes `AGENTS.md`, `backend`, `frontend`, `memory` and `test_reports`, leaving `docs/`, the README and the artwork.

## Next tasks

Start at Roadmap P0. Do not add indexers, providers or features until PR #3 is merged and the logo is back in the repo.
