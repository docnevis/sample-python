---
module: .github/
files: 2
source: d71c42da7bd3eb36
generated_by: DocNevis (claude-haiku-5-5)
---

# .github/

## Purpose

Defines the GitHub Actions workflow "Docs" that runs the docnevis action on pull requests and pushes to main. It checks docs on PRs and opens or updates a docs-fix PR after merges to main.

## Key files

- `.github/workflows/docs.yml`: Single workflow. Defines the "Docs" workflow, one job "docnevis" on ubuntu-latest. Runs actions/checkout@v7 with fetch-depth 0, then docnevis/docnevis@v0.1.1 with env ANTHROPIC_API_KEY, and inputs mode and fail-on. Also sets a concurrency group per ref.
- `.github/dependabot.yml`: Dependabot config with one `github-actions` update entry on a weekly schedule. It opens a PR when an Action this repo uses (such as docnevis) has a new release.

## Public surface

- Workflow name "Docs" and job id "docnevis"
- Repository secret ANTHROPIC_API_KEY (read via secrets.ANTHROPIC_API_KEY)
- Action inputs passed to docnevis/docnevis@v0.1.1: mode and fail-on
- Triggers: pull_request (no branch filter) and push to branch main
- Concurrency group docs-${{ github.ref }}, with cancel-in-progress enabled only for pull_request events

## How it works

The workflow runs on every pull_request and on pushes to main. It checks out the repo with fetch-depth 0 so the action can diff a PR against its base. On pull requests, mode is 'report' and fail-on is 'any', so the check fails when docs need attention. On pushes to main, mode is 'pr' and fail-on is 'never', so the action opens or updates a pull request with doc fixes instead of failing. Runs for the same ref share a concurrency group: a newer push waits and replaces an older waiting run, while a newer pull_request run cancels the one in progress. Permissions are contents: write and pull-requests: write, which the PR-creating path needs. This file does not set a docs target repository or token.

## Watch out for

- Keep fetch-depth: 0 on checkout. The comment says it is needed to compare a PR with its base, and a shallow clone breaks that comparison.
- The mode and fail-on values come from the event name. Changing the triggers or the event conditions changes whether the run reports, fails, or opens a PR.
- The concurrency settings are tied to the event name too. Changing cancel-in-progress or the group key changes whether PR runs get cancelled or pushes queue behind each other.
- The action is pinned to docnevis/docnevis@v0.1.1, an exact version tag rather than a commit SHA. Dependabot (`.github/dependabot.yml`) proposes weekly updates to Action versions, so the pin changes when those PRs are merged, not on its own.
- Both the PR and push paths need ANTHROPIC_API_KEY.
- The docs target repository and its token are not set in this file, and the file does not show where the action gets its target instead.
- Write permissions are broad (contents: write). Removing them can break the mode: pr path that opens a PR on main pushes.
- Pull requests from forks may not receive repository secrets, which would make ANTHROPIC_API_KEY unavailable in those runs. The file does not show how this case is handled.
