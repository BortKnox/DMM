# DMM frontend

React 19 interface for DMM. It talks to the FastAPI backend in `../backend` and needs the backend origin set explicitly during development.

```
yarn install                                  # Yarn Classic 1.22.22
REACT_APP_BACKEND_URL=http://localhost:8000 yarn start
```

On PowerShell: `$env:REACT_APP_BACKEND_URL = "http://localhost:8000"` then `yarn start`. The app opens at http://localhost:3000.

A production build (`yarn build`) can use same-origin `/api` behind a reverse proxy; see [`docs/REMOTE-ACCESS.md`](../docs/REMOTE-ACCESS.md).

The full setup (backend, MongoDB, optional FFmpeg) is in the [main README](../README.md#run-it). Theme and design rules are in [`AGENTS.md`](../AGENTS.md#design-rules): the visible look is the bench theme in `src/App.css`, not the older dark shell the utility classes are written against.
