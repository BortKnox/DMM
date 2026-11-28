# DMM — Debrid Media Manager: product notes

Last reconciled: 2026-11-28, against `feature/discovery-desk` (15 commits ahead of `main`, open as PR #3).
The README is the public face; this file is the working memory: what exists, why, and what to do next.
New here? Read `AGENTS.md` first, then this file.

## Mission and ethos

DMM is a **personal screening room**: find a film, pick a release, watch it where you are — a browser, or Harbor/Stremio on the media center. It is Unit 03 of the Bort Knox workshop.

- **Built for one bench first.** One trusted instance, shared settings, no accounts. Public so it can be read, forked or borrowed from — not run as a service. Issues and PRs may sit unanswered; forking is welcome.
- **Honest about limits.** Say what is built, what is planned and what was only observed once. Playback notes are observations on specific releases, never guarantees.
- **No shipped secrets.** Every key (TorBox, TMDB, optional OMDb, Fanart.tv, RPDB, TheTVDB) is entered per instance in Settings and stored in that instance's MongoDB.
- **The user is responsible** for the services they connect and the content they access. DMM ships no media catalogue and does not make paid provider access free.

Original brief (Emergent, mid-2026): replace the cluttered debridmediamanager.com with a clean TorBox-centred app that shows what is genuinely cached, manages the library and helps cache what is missing, plus a Stremio/Harbor add-on generated from the site.

## Status (2026-11-28)

| Item | State |
|---|---|
| `main` | README, workshop artwork and `docs/` only describe the feature branch; **its code is the older metallic-blue build** |
| `feature/discovery-desk` | Holds the real current app. PR #3 into `main` is open, 15 commits ahead, 0 behind |
| Pages site (`docs/`) | Static preview: Cinemeta browsing and search only |
| Tests | 44 integration tests across 4 iteration files; they hit a **running** backend (see `AGENTS.md`) |

**Until PR #3 merges, `main` and its README disagree.** That is the single most important open item.

## Architecture (as built)

- **Frontend** — React 19, react-router 7, Tailwind + shadcn/ui, TanStack Query, framer-motion, sonner, axios. Yarn Classic 1.22.22. Routes: `/` Discover, `/search`, `/browse/:type`, `/title/:mediaType/:tmdbId`, `/library`, `/settings`, `/stremio` (the add-on installer, labelled "plugin" in the UI).
- **Backend** — FastAPI, every route under `/api`, async `httpx`, Motor (MongoDB). `backend/server.py` (~1,435 lines) holds almost everything; `backend/cinemeta.py` (70 lines) is the keyless catalogue client. Env: `MONGO_URL`, `DB_NAME` required; `CORS_ORIGINS` optional.
- **MongoDB collections** — `config` (one document: provider keys, enabled sources), `saved_releases` (Saved in DMM), `addon_installs` (add-on install records). `pro_users` is dormant (see Debt).
- **Catalogue** — Cinemeta by default (keyless: browse, search, IMDb metadata, seasons). TMDB when a key is set; OMDb ratings, Fanart.tv logos and RPDB posters enrich the TMDB path only.
- **Release sources** — seven adapters: The Pirate Bay (apibay), TheRARBG, EZTV, Nyaa, TorrentGalaxy, LimeTorrents, TorrentDownloads. Defaults enabled: apibay, therarbg, eztv. Results are merged by hash and checked against TorBox availability. YTS, 1337x and EXT.to are Cloudflare-walled and excluded. Adapters are third-party scrapes and will break without warning.
- **Debrid** — TorBox only (`checkcached`, create torrent, `requestdl`, `mylist`, control). `search-api.torbox.app` is unreachable and intentionally unused.
- **Playback** — direct file URL first; in-site player; optional FFmpeg conversion at `/api/stream/transcode` (host-allowlisted to TorBox domains; copies H.264, otherwise 720p H.264; first audio track to stereo AAC; fragmented MP4 stream). Needs both `ffmpeg` and `ffprobe` on the backend host.
- **Caching** — in-process TTL cache (sources 15 min, metadata 1 h, TorBox connection 60 s), warm-on-hover prefetch and a startup warm of trending and library.
- **Add-on** — per-instance manifest at `/api/stremio/{cfg}/…` (streams, library catalog, meta, resolve). Install links must not carry provider keys; this was fixed on the feature branch.

## Design system — two layers (read before touching UI)

1. **Underlying shell** (`index.css`, Tailwind config, `design_guidelines.json`): the original dark, metallic blue/silver system — Outfit headings, Inter body, `#050507` ground, blue accents. Components are still written with these utility classes (`text-slate-*`, `bg-blue-*`, `border-white/*`).
2. **Bench theme** (`frontend/src/App.css`, `pages/Discover.css`): the visible "screening room" look — paper/ink palette (`#e5e6de` / `#242723`), orange signal (`#ff713f`), mono labels, 4px radii, light by default with a persisted dark toggle (`localStorage` key `discover-theme`). It is applied by a `.bench` wrapper in `Layout.jsx` that **remaps the dark utility classes** with attribute selectors (e.g. `.bench [class*="text-blue-"]`).

Consequence: `design_guidelines.json` describes layer 1, not what users see. Do not "restore" the blue theme to match it. For new UI, either use the existing utility classes (the bench remaps them) or the bench variables (`--sheet`, `--panel`, `--fg`, `--muted`, `--line`, `--accent`). The Discover page uses its own `--ink` / `--paper` / `--signal`. Consolidating the two layers is a worthwhile refactor, not an emergency.

## History

- **Iteration 1** — Discover, browse, TMDB search, title detail with cached badges, Library, Settings, Stremio add-on.
- **Iteration 2** — No shipped keys (Onboarding + Settings), four indexers, search relevance fix, TTL caches, OMDb/RPDB/Fanart enrichment, list/grid sources, "Cache Season".
- **Iteration 3** — Rebrand ("Debrid Media Manager by Bort Knox"; "Stremio" wording replaced by "plugin" in the UI), seven indexers, real pagination, sort and filter on sources, Library cover art, in-site player, per-key Test buttons.
- **Iteration 4** — Warm-on-hover and startup warm, "Disconnect & erase keys", FFmpeg universal playback with auto-fallback.
- **Discovery-desk** (the 15 commits on the feature branch) — session-steered Discover home with mood picks; keyless Cinemeta browsing, search and episodes; release filters (multi-select, size); Saved in DMM vs TorBox downloads split; title saves and episode-aware matching; native-player URLs and Harbor release configuration; configurable poster and page sizes; catalogue failure retry; playback field notes; the bench theme across all tabs; the published Pages catalogue.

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

**P0 — decide, then ship**
1. **Merge PR #3** so `main` matches its README. Until then the README's run commands deliberately clone `feature/discovery-desk`.
2. **Decide on third-party telemetry.** `frontend/public/index.html` loads an Emergent script (`assets.emergent.sh`) and a PostHog snippet. That conflicts with a private, local-first ethos. Remove, or document it in the README. Owner's call.

**P1 — make it continuable**
3. **Self-host the logo and icon.** The add-on logo (three places in `server.py`), `api.js`, the Library fallback poster and the favicon are hot-linked from `static.prod-images.emergentagent.com`. If that job's assets disappear, the add-on icon and fallback art break.
4. **Make the tests runnable locally.** They read `REACT_APP_BACKEND_URL` from `/app/frontend/.env` (an Emergent path) and some expect real provider keys. Add a one-command local run, a fixture for the "cached" hash and clear skips when keys are absent.
5. **Split `server.py` into routers** (config, catalogue, sources, torbox, library, stremio, stream). Pure refactor; run the suite before and after.
6. **Trim `backend/requirements.txt`.** It is a full environment freeze (including `emergentintegrations`, Google and AWS SDKs, linters) while the README installs six packages. Pin only what `server.py` and `cinemeta.py` import.

**P2 — features**
7. Range-capable conversion delivery so seeking works.
8. Trakt sync (needs a Trakt app client id and secret; OAuth).
9. AI search (planned; not built).
10. Wire TheTVDB or drop it from Settings.
11. Consolidate the two design layers into one token set.

## Debt and leftovers

- **Dormant PayPal "Pro supporter" code** in `server.py` (`PAYPAL_TIERS`, `grant_pro`, `pro_status`, PayPal keys in `get_keys`, the `pro_users` collection). No route or UI calls it. It contradicts "I do not run it as a service". Remove in a deliberate commit, not as a side effect.
- **`design_guidelines.json`** is stale against the visible theme (see above). Kept because tooling may read it.
- **Emergent scaffolding** — `.emergent/`, `test_result.md`, `memory/` and `test_reports/` come from the platform that generated the first four iterations. They are kept; see `AGENTS.md` for what each is and why it stays.
- **Pages build** — `_config.yml` excludes everything except `docs/`, the README and the artwork.

## Next tasks

Start at Roadmap P0. Do not add indexers, providers or features until PR #3 is merged and the telemetry question is answered.
