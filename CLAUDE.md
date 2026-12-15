# CLAUDE.md

Rules for AI coding agents working in this repository.

- **No AI attribution.** Commits have no `Co-Authored-By` trailer for an AI tool, and commit messages and PR descriptions have no "Generated with" line, session link or "Requested by" line. Never present an AI tool as an author.
- **Enforced.** `governance/scripts/check_attribution.py --pr` runs in CI (`.github/workflows/no-ai-attribution.yml`) and fails a PR whose title, body or commits carry any of these.
- **Branches and PRs.** Branch names are `<type>/<short-kebab-description>` with type `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `ci` or `perf`. Never push to `main` directly, never force-push, never skip git hooks.
