# Contributing to GLTA-Tech

**Problem:** GLTA's tech is built by volunteers, mostly with AI, on GitHub's Free plan, which enforces no branch rules or deploy approvals on private repos. So an unreviewed change, a misunderstood request, or an AI acting on its own could reach the live site.

**Solution:** Volunteers commit to branches and open pull requests, and only maintainers merge, deploy, and hold production keys. A watcher flags anything that reaches `main` any other way, and deploys stop until a maintainer has looked at it.

A repo's own `CONTRIBUTING.md`, when it has one, adds that repo's rules to these.

## Roles

| Role | GitHub access on the repo | Does |
|---|---|---|
| **Maintainer** | Admin or Maintain | Marks issues `ready`, reviews and merges pull requests, deploys to production, holds the production keys |
| **Volunteer** | Write | Picks up `ready` issues, works on branches, opens pull requests, checks changes on staging |

The org's `maintainers` and `volunteers` teams grant these roles on each repo, and the repo's `CODEOWNERS` file names who reviews what.

## How a Change Goes In

1. **Issue:** every change starts as an issue that says the problem, what "done" looks like, and what's out of scope. A maintainer adds the `ready` label once it's clear. A change that sets direction (a data model, a rule, how members are emailed or charged, anything hard to undo) gets a short proposal in the issue, agreed before any code.
2. **Branch:** work on a branch named `yourname/short-topic`, never on `main`.
3. **Pull request:** fill in its template, including how you saw the change working. The repo's checks run on it.
4. **Review:** a maintainer reviews it and merges it. Volunteers don't merge, even their own approved pull requests.
5. **Staging, then production:** the change is checked on staging, then a maintainer deploys it.

## Working With AI

AI tools are welcome. These rules keep their output useful:

- **You own what you submit.** Whoever opens the pull request answers for it, whoever or whatever wrote the code.
- **Show it working.** A screenshot or real output from your own run or from staging. "Tests pass" is not enough on its own.
- **Small and on topic.** One issue per pull request; nothing the issue didn't ask for.
- **Your agent reads the repo's `AGENTS.md`** (Claude Code reads `CLAUDE.md`, which imports it): how to test, what never to touch.
- **Agents never push to `main` or force-push, and deploy only on a maintainer's yes.** The yes comes from the maintainer the agent works for, and covers that one deploy. A volunteer's agent never deploys. Each repo's shared `.claude/settings.json` makes Claude Code ask before a push to `main` and refuse a force-push. Other tools rely on `AGENTS.md`.

## Main Watch

GitHub can't stop a push to `main` on our plan, so each repo runs the `main-watch` workflow on every push to `main`. If whoever pushed is not a maintainer (a direct push, or a volunteer merging a pull request), it opens an issue labeled `unreviewed-on-main` listing the commits.

While such an issue is open, deploys refuse to run. A maintainer reviews the commits, fixes or reverts what needs it, and closes the issue.

## Production Is Gated

- **Production keys live only on maintainers' machines:** server access, mail and payment service keys, and cloud accounts
- **Never in GitHub:** no production key goes into a repo or into GitHub Actions secrets, where anyone with Write access can reach it through a workflow
- **Staging is a sealed copy:** fake data, and mail goes only to the maintainers

## No Secrets or Real Data

Never commit a password, key, licence file, or anything about real players or members: names, emails, results, or payments. Test data uses fictional names and `@example.com` addresses.

## Exceptions

- **`knowledge`:** a notes vault that syncs straight to `main` from Obsidian, with its own rules in its `README.md`. It runs no main watch and has nothing to deploy.
