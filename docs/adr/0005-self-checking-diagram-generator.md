# 0005. Make the diagram generator fail loudly when the output is wrong

- **Status:** Accepted (retrospective, inferred 2026-12-01)

## Context

An animated diagram can go wrong without anyone noticing: labels clipping or colliding during the turn, a visible jump where the loop restarts, a bloated file, or colours lost to GIF palette reduction. A code comment notes that "adaptive quantization of this drawing drops cyan, gold, and purple" because the field is almost all background.

## Decision

Before writing, `main()` checks every frame's layout for clipped or overlapping pills and exits if any are found. It checks that the step across the loop seam is within 0.75–1.25× a normal frame step. After writing, it re-opens the GIF and exits unless it has 48 frames, 160 ms duration and loop=0, is at most 2.5 MB, and still contains the cyan, gold and purple series colours. GIF frames use a fixed palette with those colours reserved, without dithering.

## Consequences

**Positive**

- Bad output stops the script instead of being committed silently.
- The stage colours survive quantization.

**Negative**

- These checks run only when someone runs the script; there is no CI or test suite in the repo.
- The thresholds (2.5 MB ceiling, 0.75–1.25 seam ratio, colour distance 24) are written into the code with no recorded reasoning.

## Alternatives considered

- Adaptive palette quantization (rejected in a code comment because it drops the series colours). No other alternatives recorded.

## Evidence

- `scripts/make_loop_gif.py` (`layout_problems`, `fixed_palette`, `mean_abs_diff`, `closest_channel_distance`, `main`)
- Commit 3def85b
