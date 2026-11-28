# Notes for Claude

Read `AGENTS.md` first; it is the handoff brief. One standing rule outranks the rest of this repo's conventions.

## Credentials never go in this repository

Provider keys (TorBox, TMDB, OMDb, Fanart.tv, RPDB, TheTVDB, anything else) are entered by the owner in Settings, per session, and live only in the running instance's database. Everywhere else they are placeholders:

- Code, tests, fixtures, test reports, docs, logs, commit messages, PR text, notes: `REDACTED` only. Never a real value, never a partial one, never "just for this test".
- Need a key to test something? Ask the owner to enter it in Settings, or read it from an environment variable at run time. Do not write it to a file, and do not paste it into a reply.
- Run `python scripts/check_secrets.py` before committing. One-time per clone: `git config core.hooksPath .githooks` makes it automatic.
- If you ever find a real-looking value in the files or the history, stop and tell the owner straight away. Deleting a line does not remove it from history. Treat the key as compromised and have it rotated.
- Tool output is not private. Mask values before you print anything while searching for keys.

## Leave the next instance a note

At the end of every session, add a short dated entry to the **Handoff log** at the bottom of `AGENTS.md`: what changed, what is half-done, what the owner still has to decide. Entries are append-only and never contain a secret. Keep this section and this rule in place, and hand the same instruction on to whoever comes after you.
