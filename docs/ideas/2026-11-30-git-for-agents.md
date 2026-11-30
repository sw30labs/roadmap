# Git for agents

- **Date:** 2026-11-30
- **Origin:** A commute conversation about auto-research agents, after running them at home. Talked it through with Grok.
- **Status:** inbox

## Experience

I ran Karpathy-style auto-research projects at home. They worked well, then collapsed.

## Collapse

The agent committed every few minutes. The repo piled up so many commits I could not open the Git history in VS Code.

That is a tooling ceiling, not a me problem. Git was built for human-scale collaboration, not machine-speed committing.

## Question

What if there were a more efficient equivalent of Git, built for agents? Something that can hold the full history of an auto-research run without breaking, so future runs build on everything already tried instead of reinventing the wheel or re-breaking fixes that worked.

## Hypothesis

Auto-research at scale needs its own version control. Probably closer to a time-series database than linear Git: a structured experiment log with a diff, a metric, and a hypothesis per run.

The mode is in ideas. The insight is the artifact.

## Why it matters

If the history will not open, the next run cannot use it.

## Related repos / links

-

## Next step

Survey prior art.
