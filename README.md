# GLTA-Tech .github

**Problem:** Every GLTA-Tech repo needs the same contribution rules, templates, and main watch, and copies of them would drift.

**Solution:** This repo holds them once. GitHub shows its `CONTRIBUTING.md`, pull request template, and issue template in every org repo that has none of its own, and each repo calls its `main-watch` workflow.

| Path | What |
|---|---|
| `CONTRIBUTING.md` | The org's rules: roles, how a change goes in, working with AI, main watch |
| `pull_request_template.md` | The default pull request template |
| `.github/ISSUE_TEMPLATE/` | The default issue form (GitHub reads it only from this folder) |
| `.github/workflows/main-watch.yml` | Reusable workflow: opens an `unreviewed-on-main` issue when a non-maintainer pushes to `main` ([CONTRIBUTING.md](CONTRIBUTING.md#main-watch)) |
| `.github/workflows/test.yml` | Runs `tests/` on every push and pull request |
| `tests/` | Tests of the main watch script, run against the workflow file itself |

GitHub uses these defaults only while this repo is public, so it holds nothing private.

## Calling the Main Watch

A repo adds `.github/workflows/main-watch.yml`:

```yaml
name: main-watch
on:
  push:
    branches: [main]
  workflow_dispatch:
    inputs:
      as_user:
        description: Test only. Treat the push as made by this user
      before:
        description: Test only. The commit main was at before the push
jobs:
  watch:
    permissions:
      contents: read
      issues: write
    uses: GLTA-Tech/.github/.github/workflows/main-watch.yml@main
    with:
      as_user: ${{ inputs.as_user }}
      before: ${{ inputs.before }}
```

A run started by hand with `as_user` set to a volunteer's login shows what a real flag looks like. Close the test issue afterward.

Tests: `python3 -m unittest discover tests`.
