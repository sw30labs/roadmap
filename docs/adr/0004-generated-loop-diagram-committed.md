# 0004. Generate the idea-loop diagram from a script and commit both outputs

- **Status:** Accepted (retrospective, inferred 2026-12-01)

## Context

The README opens with a picture of the idea-capture loop (commute conversation → idea → captured → prioritized → researched → open-sourced → contributed to by others, and back). The script's docstring says the look follows "the SW30 research-landscape GIF": a fixed oblique camera, one full turn, upright pill labels, the same dark field (#0c1320) and series colours.

## Decision

`scripts/make_loop_gif.py` (Pillow) draws the loop and writes `docs/idea-loop.gif` (48 frames, 160 ms each, looping) and a static `docs/idea-loop.svg`. Both outputs are committed. The README shows the GIF and links it to the SVG as the full diagram. Frames are drawn at 2× and scaled down for soft edges.

## Consequences

**Positive**

- The diagram can be regenerated and restyled from code instead of hand editing.
- Readers see the image on GitHub without running anything.
- The SVG uses `textLength` so labels stay inside their pills when Inter is not installed.

**Negative**

- The GIF is a 657,844-byte binary in Git; every regeneration adds another copy to history.
- Generated files can drift from the script if someone edits one without rerunning the other.
- The font search only looks under `/usr/share/fonts/...` (Inter, Liberation Sans, DejaVu), so on a stock macOS install the script exits with "No sans font found" (see A-006).

## Alternatives considered

- A hand-drawn diagram, or Mermaid in the README. Not recorded in the repo.

## Evidence

- `scripts/make_loop_gif.py` (docstring, constants, `FONT_CANDIDATES`, `write_gif`, `write_svg`, `main`)
- `docs/idea-loop.gif`, `docs/idea-loop.svg`
- `README.md` (image link)
- Commit 3def85b
