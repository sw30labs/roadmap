# 0001. Keep the idea inbox as Markdown files in a public GitHub repo

- **Status:** Accepted (retrospective, inferred 2026-12-01)

## Context

Ideas arrive faster than they can be built, and the README says the inbox exists "to keep them from evaporating". The README also states the philosophy that "the mode is in ideas: the insight is the artifact, and code just carries it".

## Decision

Ideas are stored as plain Markdown in a public repository: one dated file per idea under `docs/ideas/` named `YYYY-MM-DD-<slug>.md`, plus a "Current ideas" table in `README.md` (date, linked idea, status, notes) that acts as the index. The README gives the reason for being public: "other people can find the prior art and the accelerators."

## Consequences

**Positive**

- No tooling beyond Git and GitHub is needed to add or read an idea.
- Date-prefixed filenames sort in capture order and avoid name clashes.
- Public visibility lets outsiders see ideas and contribute prior art, as the README intends.

**Negative**

- The README table and the idea files are two copies of the same facts (title, date, status), kept in sync by hand; nothing checks that they agree (see A-002).
- Ideas are public as soon as they are captured, so anything sensitive must be kept out by the author.

## Alternatives considered

- An issue tracker or project board only, or a private notes tool. Not recorded in the repo; these are listed only as obvious options, not as alternatives the authors are known to have weighed.

## Evidence

- `README.md` (Purpose, How to use, Current ideas table, Contribute)
- `docs/ideas/2026-11-30-git-for-agents.md` (first entry)
- GitHub repo metadata: visibility PUBLIC, description "Idea inbox: hypotheses captured from commutes and conversations"
- Commit 3def85b (PR #1, "Add the idea inbox and the Git-for-agents entry")
