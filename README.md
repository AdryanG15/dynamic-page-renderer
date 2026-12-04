# Dynamic Page Renderer

[![CI](https://github.com/AdryanG15/dynamic-page-renderer/actions/workflows/ci.yml/badge.svg)](https://github.com/AdryanG15/dynamic-page-renderer/actions/workflows/ci.yml)

A **CMS-driven page builder** built with **Next.js 16 (App Router)**, **TypeScript**, and **Vitest**. It renders a page from a hardcoded headless-CMS payload and safely skips component types it does not know about.

[![Watch the demo](docs/ui.png)](docs/demo.mp4)

**▶ [Watch the short demo](docs/demo.mp4)** · **📝 [Prompt log](PROMPT_LOG.md)** · **🧠 [AI orchestration notes](docs/AI_ORCHESTRATION.md)**

## What it demonstrates

- `data/data.json` mimics a headless-CMS response: an array of `{ type, props }` blocks.
- `PageBuilder` maps each `type` to a React component through an explicit **registry allowlist**.
- The demo payload includes a `slider` block that has **no component**; it is logged and skipped, and the page keeps rendering.
- Four unit tests prove the unknown-type behavior with Vitest + Testing Library.
- A multi-stage Docker image and a GitHub Actions CI that builds the image and smoke-tests the running container.

## Quick start

Requires Node.js **22.12+** (Docker image uses Node 24).

```bash
npm install
npm run dev        # http://localhost:3000
```

Production mode:

```bash
npm run build
npm start
```

## Tests

```bash
npm test
```

```
✓ tests/PageBuilder.test.tsx (4 tests)
  ✓ renders the components listed in the CMS data
  ✓ does not crash when the CMS requests an unknown component type
  ✓ renders nothing for an unknown component type
  ✓ handles the real data.json file, including its unsupported slider

Test Files  1 passed (1)
     Tests  4 passed (4)
```

## Docker

```bash
docker compose up --build
# http://localhost:3000
```

Or without Compose:

```bash
docker build -t dynamic-page-renderer .
docker run --rm -p 3000:3000 dynamic-page-renderer
```

The image is a multi-stage build using Next.js `output: "standalone"`, runs as a non-root user, and includes a healthcheck. CI builds the image and verifies the rendered page from inside the container.

## How it works

```
data/data.json
      │
      ▼
app/page.tsx  ── sections ──▶  components/PageBuilder.tsx
                                      │
                                      ▼
                         registry = { hero, pricing }
                                      │
                       known type ────┴──── unknown type
                           │                    │
                           ▼                    ▼
                   <Hero /> / <Pricing />   console.warn + skip
```

- `components/Hero.tsx` and `components/Pricing.tsx` are the only registered blocks.
- `components/PageBuilder.tsx` owns the registry and the unknown-type fallback.
- `tests/PageBuilder.test.tsx` is the acceptance gate for the failure mode.

### Unknown types and security

The registry is an explicit **allowlist**. A CMS payload can only select components registered in code; it cannot reference arbitrary modules, inject markup, or execute code. The app never uses `dangerouslySetInnerHTML`, and unknown types **fail closed** (warning + `null`) instead of crashing the page.

For a fully untrusted CMS, the next step would be runtime validation of `props` (for example with Zod) before rendering. It was intentionally left out to keep this exercise small.

## Project structure

```
app/                    Next.js App Router entry point
components/             PageBuilder + Hero + Pricing
data/data.json          Hardcoded CMS payload (includes an unknown slider)
tests/                  Vitest unit tests
scripts/                Demo, UI capture, and video renderer
docs/                   UI screenshot, transcript, demo video, AI notes
.github/workflows/      CI: Node 22/24 tests + Docker smoke test
Dockerfile              Multi-stage production image
docker-compose.yml      One-command local container
PROMPT_LOG.md           Task-by-task AI prompt log
```

## Demo video

The video is generated from **real local output**, not hand-written animation:

- `docs/demo_transcript.txt` — captured from `NO_COLOR=1 ./scripts/demo.sh` (tests, build, live HTTP checks).
- `docs/ui.png` — real screenshot of the running app taken with headless Chrome.
- `docs/demo.mp4` — rendered from those two inputs, ~45 seconds.

Regenerate it:

```bash
NO_COLOR=1 ./scripts/demo.sh > docs/demo_transcript.txt 2>&1
./scripts/capture_ui.sh
python3 -m venv .venv-demo
.venv-demo/bin/pip install -r requirements-demo.txt
.venv-demo/bin/python scripts/render_demo_video.py
```

`docs/DEMO.md` contains a recording/narration script if you prefer a live screen recording.

## AI prompt log

The full task-by-task log is in [`PROMPT_LOG.md`](PROMPT_LOG.md). The security reasoning and orchestration strategy are expanded in [`docs/AI_ORCHESTRATION.md`](docs/AI_ORCHESTRATION.md).

## License

MIT — see [LICENSE](LICENSE).
