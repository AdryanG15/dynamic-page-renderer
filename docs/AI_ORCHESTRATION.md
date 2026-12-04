# AI orchestration notes

The brief asks how AI was directed, not just whether it was used. This page records the workflow, the prompts that drove it, and how each claim is verified.

> **Tooling:** an AI coding agent (OpenCode) acted as the pair. The prompt pack is tool-agnostic and can be replayed in Cursor, Claude, or ChatGPT.

---

## 1. Strategy

```
Human brief
   │
   ├─▶ Pass 1 — Data contract + component boundaries
   │      data.json shape → Section type → registry
   │
   ├─▶ Pass 2 — One component per prompt
   │      Hero → Pricing → PageBuilder
   │
   ├─▶ Pass 3 — Adversarial test design
   │      "What if the CMS asks for a component that does not exist?"
   │
   ├─▶ Pass 4 — Security review
   │      component injection, fail-closed behaviour, XSS surface
   │
   ├─▶ Pass 5 — Packaging
   │      Docker, CI, real demo video
   │
   └─▶ Pass 6 — Acceptance gate
          tests + build + container smoke test
```

Rules used throughout:

1. **One concern per prompt.** The data contract, the registry, the fallback, and the tests were separate steps.
2. **AI proposes, tests decide.** The unknown-type behaviour is not accepted until a test fails without the guard.
3. **Red-team the output.** The renderer was reviewed as if the CMS payload were hostile.
4. **No secrets in prompts.** There are no secrets in this project.

---

## 2. Master prompt

```text
Build a minimal Dynamic Page Renderer with Next.js App Router and TypeScript.

- data.json mimics a headless CMS: [{ type, props }] with hero and pricing.
- PageBuilder iterates the array and renders the matching component.
- Use an explicit registry; only registered types may render.
- If a type is unknown (e.g. slider), log a warning and render nothing.
  The page must not crash and the remaining sections must still render.
- Add Vitest + Testing Library tests for the unknown-type case.
- Add a multi-stage Dockerfile and docker-compose.
- Keep the code small, typed, and dependency-light.

Before writing code, list the invariants and the failure modes you will test.
```

The resulting invariants:

- I1: only components in the registry can render.
- I2: an unknown type never throws during render.
- I3: known sections still render when an unknown section is present.
- I4: the CMS payload cannot inject raw HTML or script.
- I5: the production build and container start successfully.

---

## 3. Security-specific prompts and outcomes

### 3.1 Component injection

```text
Review the renderer as a security reviewer. The CMS payload is data, not code.
What happens if `type` is "../../evil", "script", or an arbitrary module name?
Can the payload make the app import or execute anything?
```

Outcome: `type` is only used as a key into a local `registry` object. There is no dynamic import, no `require`, and no HTML injection path. Unknown keys are ignored.

### 3.2 Failure behaviour

```text
Design the unknown-type path so it fails closed. It must warn, render nothing,
and leave the rest of the page intact. Write a test that would fail if the guard
were removed.
```

Outcome: `if (!Component) { console.warn(...); return null; }`, covered by four tests including a mixed known/unknown payload and the real `data.json`.

### 3.3 XSS surface

```text
List every place where CMS-provided strings reach the DOM. Is any of them
rendered as HTML instead of text? Is `dangerouslySetInnerHTML` used anywhere?
```

Outcome: all props are rendered as React text nodes. `dangerouslySetInnerHTML` is not used. The remaining hardening step for a fully untrusted CMS is runtime `props` validation (e.g. Zod), documented but intentionally out of scope.

### 3.4 Container review

```text
Harden the runtime image: multi-stage build, standalone output, non-root user,
healthcheck. Keep only the built server in the final stage.
```

Outcome: `Dockerfile` with `deps`/`builder`/`runner`, `nextjs` user, `HEALTHCHECK`; compose drops capabilities and sets `no-new-privileges`.

---

## 4. Human / AI division of labour

| Activity | AI | Human |
|---|---|---|
| Data contract and registry design | ✅ | reviewed |
| Component implementation | ✅ | reviewed per step |
| Unknown-type test design | ✅ | acceptance criteria |
| Security review | ✅ | prompted and reviewed |
| Running tests/build | ✅ | observed |
| Scope and trade-offs | suggested | ✅ decided |
| Recording / approving the demo | rendered from real output | ✅ approved |

---

## 5. Evidence

- Prompt log: [`PROMPT_LOG.md`](../PROMPT_LOG.md)
- Tests: `npm test` → 4 passed
- Production build: `npm run build`
- CI: <https://github.com/AdryanG15/dynamic-page-renderer/actions>
- Video: [`docs/demo.mp4`](demo.mp4)
- Real UI screenshot: [`docs/ui.png`](ui.png)

Add screenshots of the actual AI session here before submitting if the reviewer requires tool-specific evidence.
