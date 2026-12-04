# Demo recording guide

The committed video (`docs/demo.mp4`) is rendered from real output:

- `docs/demo_transcript.txt` is the captured output of `NO_COLOR=1 ./scripts/demo.sh`.
- `docs/ui.png` is a real screenshot of the running app (headless Chrome).
- `scripts/render_demo_video.py` lays those inputs out as a short screencast.

If a live screen recording is preferred, use this script (about 2–3 minutes):

1. **0:00–0:15 — Intro.** Show the repo root and say: "This is a CMS-driven page renderer built with Next.js App Router and TypeScript."
2. **0:15–0:35 — Data.** Open `data/data.json`, point out `hero`, `pricing`, and the intentionally unsupported `slider`.
3. **0:35–1:10 — PageBuilder.** Open `components/PageBuilder.tsx`; show the registry and explain: only allowlisted types render; unknown types log a warning and return `null`.
4. **1:10–1:40 — Live app.** Run `npm run dev`, open <http://localhost:3000>, show the hero and pricing sections. Point out that the slider is in the data but not rendered. Show the terminal warning.
5. **1:40–2:10 — Tests.** Run `npm test -- --reporter=verbose`; show the four passing tests, especially "does not crash when the CMS requests an unknown component type".
6. **2:10–2:40 — Docker.** Run `docker compose up --build`; open <http://localhost:3000> again. (If Docker is not installed locally, show the CI Docker job instead.)
7. **2:40–2:55 — Close.** Show the CI badge / green run and say: "Known types render, unknown types fail closed, and the container is built and smoke-tested in CI."

Narration is optional; the important evidence is the live app, the unknown-type test, and the container running.
