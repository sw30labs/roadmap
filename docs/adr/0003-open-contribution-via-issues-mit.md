# 0003. Take contributions through GitHub issues and pull requests, under the MIT licence

- **Status:** Accepted (retrospective, inferred 2026-12-01)

## Context

The README wants other people to contribute ideas, point at prior art, or propose collaborations.

## Decision

Contributions come in through an "Idea" GitHub issue template ("Contribute an idea, point at prior art, or propose a collaboration") or through a fork and pull request. The repository is licensed MIT, "Copyright (c) 2026 SW3.0 Labs", from its initial commit.

## Consequences

**Positive**

- Low barrier: anyone with a GitHub account can open an issue.
- MIT makes reuse of the ideas and the diagram script clear.

**Negative**

- The repo does not say how an issue becomes a file under `docs/ideas/` or who promotes it (see A-004).
- No CONTRIBUTING or code of conduct file exists.

## Alternatives considered

- Email or private intake. Not recorded in the repo.

## Evidence

- `.github/ISSUE_TEMPLATE/idea.md`
- `README.md` (Purpose, Contribute)
- `LICENSE`
- Commit 0c38fb1 (Initial commit, LICENSE only)
- Commit 3def85b
