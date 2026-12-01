# Assumptions register

Assumptions made while writing the retrospective ADRs in [adr/](adr/README.md) on 2026-12-01 (from `main` at 3def85b).

| ID | Assumption | Why it was needed | Evidence / source | How to verify | Confidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| A-001 | Adding `docs/adr/` and `docs/assumptions.md` breaks no deploy or publish step. | The repo already uses `docs/` for content; needed to decide the ADRs can live there. | GitHub Pages API returned 404; no `.github/workflows/`; no build config | Check repo Settings → Pages and any external sync that reads `docs/` | high | open |
| A-002 | The README "Current ideas" table is kept up to date by hand. | ADR 0001 says the table and the idea files can drift. | No script or workflow in the repo writes `README.md` | Ask the maintainer, or watch whether a tool updates the table | medium | open |
| A-003 | The GIF and SVG are committed so GitHub readers see the diagram without running the script. | ADR 0004 gives a positive consequence; the repo does not say why. | `README.md` embeds `docs/idea-loop.gif`; `scripts/make_loop_gif.py` writes both | Ask the maintainer | medium | open |
| A-004 | A contributed issue is promoted into a `docs/ideas/` file and README row by the maintainer, starting at `inbox`. | ADR 0003 notes the intake-to-file path is not written down. | `.github/ISSUE_TEMPLATE/idea.md` (Status: inbox); `README.md` How to use | Ask the maintainer; watch the first outside issue | medium | open |
| A-005 | The "SW30 research-landscape GIF" the script copies its style from is in another sw30labs repo; which one was not identified. | ADR 0004 cites it as the style source. | Docstring of `scripts/make_loop_gif.py` | Search sw30labs repos for the landscape GIF and its generator | low | open |
| A-006 | The diagram was generated on Linux (likely the Cursor cloud agent's machine), and the script will not run on Pedro's Mac without a font from its Linux-only list. | ADR 0004 records the macOS limitation as a consequence. | `FONT_CANDIDATES` paths under `/usr/share/fonts/`; commit 3def85b co-authored by Cursor Agent | Run `python scripts/make_loop_gif.py` on the Mac | medium | open |
| A-007 | The content was written by a Cursor agent at Pedro's direction, pushed under the ai-agents-cybersecurity account even though the repo is in sw30labs. | Attribution in the ADRs; the README row says "Pedro scaffolded". | Commit 3def85b author and Co-authored-by trailers; `README.md` Notes column | Ask Pedro | high | open |
