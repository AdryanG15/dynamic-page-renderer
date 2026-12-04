# Prompt Log

**Tooling:** AI coding agent (OpenCode) used as a pair; the prompts are tool-agnostic and can be replayed in Cursor, Claude, or ChatGPT.
**Stack:** Next.js 16 App Router + TypeScript
**Approach:** one small task per prompt, review the diff, run tests after each step.

---

## 1. Project setup

> Set up a minimal Next.js App Router project with TypeScript in this empty folder. No Tailwind, no extra libraries. I only need a home page, a components folder, and a data folder. Keep the config as small as possible.

**Result:** `package.json`, `tsconfig.json`, `next.config.ts`, `app/layout.tsx`, `app/page.tsx`, and a plain `app/globals.css`. No unnecessary dependencies.

---

## 2. The CMS data

> Create `data/data.json` to mimic a headless CMS response. It should be an array of `{ type, props }` objects. Add a hero, a pricing section, and one component we do not support yet (`slider`) so we can test the failure case.

**Result:** Three entries: `hero`, `pricing`, and `slider`. The slider is intentional and is used by the test suite.

---

## 3. The two real components

> Build `Hero` and `Pricing` as simple typed React components. Hero takes eyebrow, title, subtitle, and cta. Pricing takes a title and a list of plans (name, price, description, features). Plain semantic HTML, no libraries.

**Result:** `components/Hero.tsx` and `components/Pricing.tsx` with exported prop types.

---

## 4. PageBuilder and the unknown-type fallback

> Create `components/PageBuilder.tsx`. It receives the sections array, maps each `type` to a component through a registry object, and renders it. Only allowlisted types may render. If a type is not in the registry, log a warning and return `null` — the page must not crash and the other sections must still render. Do not use dynamic `import()` with values from the data.

**Result:** A `registry` object (`hero`, `pricing`) plus a guard that warns and skips unknown types. `app/page.tsx` passes the JSON to `PageBuilder`.

---

## 5. Unit tests for the failure case

> Write a Vitest + Testing Library suite for PageBuilder. Cover: known sections render; an unknown `slider` alone does not crash and renders nothing; an unknown section mixed with a known one still renders the known one; and the real `data.json` renders correctly. Assert the warning is emitted. Keep it to one small test file.

**Result:** `tests/PageBuilder.test.tsx` with four tests. All pass with `npm test`.

---

## 6. Security review

> Act as a security reviewer for a CMS-driven renderer. Threat model the page: what could a malicious or malformed CMS payload do? Only recommend changes that matter for this scope; do not over-engineer.

**Result:** The key risk is component injection — mapping a CMS string directly to an arbitrary module or markup. The registry allowlist already prevents that, and there is no `dangerouslySetInnerHTML`, so no HTML/script injection surface. Unknown types fail closed (skip + warn). The only remaining gap is runtime validation of `props` for a fully untrusted CMS; it is documented as a next step rather than implemented, to keep the exercise small.

---

## 7. Docker

> Add a multi-stage Dockerfile and a docker-compose file. Use Next.js standalone output. The final image should only contain the built server, not the source or dev dependencies. Run as non-root and add a healthcheck.

**Result:** `next.config.ts` sets `output: "standalone"`; the Dockerfile has `deps`, `builder`, and `runner` stages on `node:24-alpine`, a non-root `nextjs` user, and a `HEALTHCHECK`. `docker-compose.yml` exposes port 3000 with `no-new-privileges` and all capabilities dropped.

---

## 8. CI

> Add GitHub Actions CI. Run the unit tests and production build on Node 22 and 24. Add a second job that builds the Docker image, starts the container, and fails unless the rendered HTML contains the hero title.

**Result:** `.github/workflows/ci.yml` with a `test` matrix and a `docker` job that builds and smoke-tests the container.

---

## 9. Demo video

> Generate a short demo video from the real local output: the test run, the production build, the live HTTP checks, and a real screenshot of the page. Do not fake the results. Keep it under ~90 seconds and commit it to the repo.

**Result:** `scripts/demo.sh` captures the live run into `docs/demo_transcript.txt`; `scripts/capture_ui.sh` takes a real headless-Chrome screenshot; `scripts/render_demo_video.py` renders `docs/demo.mp4`. The transcript includes the actual `unknown component type "slider" skipped` warning.

---

## 10. Final review and deployment

> Review the project against the assignment checklist: data.json, PageBuilder, unknown-type tests, Docker, video, Prompt Log. Remove anything that is not needed. Initialize git, create the GitHub repository, push, and confirm CI is green.

**Result:** All checklist items are present. Repository: <https://github.com/AdryanG15/dynamic-page-renderer>. CI runs the Node 22/24 test matrix plus the Docker smoke test.

---

## Verification

```text
$ npm test
Test Files  1 passed (1)
     Tests  4 passed (4)

$ npm run build
✓ Compiled successfully
PageBuilder: unknown component type "slider" skipped.
```

The deployed container serves the hero and pricing sections; the `slider` block exists in `data.json` but is not rendered.
