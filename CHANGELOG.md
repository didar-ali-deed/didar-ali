# Design changelog

- **Tokens:** Consolidated fluid type, 4px spacing, neutral and semantic colors, radius, shadow, z-index, and motion values. The initial theme follows `prefers-color-scheme`; the existing HttpOnly theme cookie remains authoritative after selection.
- **Layout:** Rewrote the hero around a role and value proposition, selected the AI/ML CV, and set home page featured work and skill groups from `content.json`.
- **Components:** Replaced the auto-scrolling project carousel with three outcome-led cards, added section-aware navigation, stronger focus indicators, and clearer sentiment model loading/error feedback. Self-hosted the Transformers.js runtime and ONNX WebAssembly assets to remove the runtime CDN dependency.
- **Polish:** Kept contact form CSRF/HTMX handling, project filtering and link fallback, CSP nonce use, and existing page structure. Added regression coverage for the new content fields and system theme default.

## Lighthouse (local Chrome lab run)

Scores are Performance / Accessibility / Best Practices / SEO. The baseline is the repository `HEAD` before these edits. Results are local measurements and can vary on Vercel with network and cache conditions.

| Viewport | Before | After |
|---|---:|---:|
| Mobile Lighthouse default | 96 / 100 / 100 / 100 | 99 / 100 / 100 / 100 |
| 360px mobile | — | 99 / 100 / 100 / 100 |
| Desktop | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
