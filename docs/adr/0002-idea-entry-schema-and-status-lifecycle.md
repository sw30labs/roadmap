# 0002. Use one fixed entry schema with a five-state status

- **Status:** Accepted (retrospective, inferred 2026-12-01)

## Context

Each idea needs enough structure to be compared and moved forward later, but capture must stay quick (the README describes ideas being filed when someone says "put it in the to-do" during a conversation).

## Decision

Every idea uses the same headings: Title, then Date, Origin and Status fields, then Hypothesis, Why it matters, Related repos / links, and Next step. Status is one of `inbox`, `exploring`, `active`, `parked` or `done`. The schema lives in `docs/idea-template.md` and is duplicated in the GitHub issue template, whose Status field defaults to `inbox`.

## Consequences

**Positive**

- Entries are uniform and easy to scan; the README table can show status at a glance.
- A new idea has a clear starting state (`inbox`).

**Negative**

- The template exists twice (`docs/idea-template.md` and `.github/ISSUE_TEMPLATE/idea.md`), and the two can drift.
- Status values are free text; nothing validates them.
- Entries may add headings of their own: the first entry adds Experience, Collapse and Question sections, so the schema is a floor, not a strict format.

## Alternatives considered

- Free-form notes with no template. Not recorded in the repo.

## Evidence

- `docs/idea-template.md`
- `.github/ISSUE_TEMPLATE/idea.md`
- `README.md` (How to use: status list)
- `docs/ideas/2026-11-30-git-for-agents.md`
- Commit 3def85b
