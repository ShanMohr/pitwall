# Maintainer's guide

A practical reference for running PITWALL's GitHub workflow day to day.

## Mental model

```
main ──●──────────●───────────●──────▶   always releasable, protected
        \        / (merge PR)  \
feat/x   ●──●──●                ●──●     short-lived branch per issue
```

- `main` only changes through pull requests that pass CI.
- Each issue gets a branch, and each branch gets a PR. Small and focused beats big and clever.
- Releases are tags on `main` (`v0.1.0`), with notes taken from `CHANGELOG.md`.

## Everyday commands

| Goal | Command | What it does |
|---|---|---|
| Get the latest `main` | `git switch main && git pull` | Updates your local `main` from GitHub |
| Start work on an issue | `git switch -c feat/session-explorer` | Creates and switches to a new branch |
| See what changed | `git status` / `git diff` | Lists changed files and shows line-level changes |
| Stage changes | `git add path/to/file` (or `git add -p` to pick hunks) | Chooses what goes into the next commit |
| Commit | `git commit -m "feat(ui): add session picker"` | Records a snapshot with a message |
| Publish the branch | `git push -u origin feat/session-explorer` | Uploads it and links local ↔ remote |
| Update a branch with new `main` | `git fetch origin && git rebase origin/main` | Replays your commits on top of the latest `main` |
| Push after a rebase | `git push --force-with-lease` | Overwrites *your* branch safely (refuses if someone else pushed) |
| Undo the last commit, keep changes | `git reset --soft HEAD~1` | Moves the branch back. Files stay staged |
| Throw away local edits to a file | `git restore path/to/file` | Restores it to the last commit |
| Delete a merged branch | `git branch -d feat/session-explorer` | Removes the local branch |

## Commit messages (Conventional Commits)

```
<type>(<scope>): <summary in imperative mood>

<optional body: why, not what>

<optional footer: Closes #12, BREAKING CHANGE: …>
```

Types: `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore`.
They map onto versions: `fix` → patch, `feat` → minor, `!`/`BREAKING CHANGE` → major
(after 1.0).

Writing `Closes #12` in a PR description closes issue 12 automatically when the PR merges.

## Reviewing and merging a pull request

1. Read the description and the linked issue.
2. Check the **Checks** tab. All CI jobs must be green.
3. Review **Files changed**. Leave comments on lines, or approve.
4. Merge with **Squash and merge** for single-purpose PRs (one tidy commit on `main`), or
   **Create a merge commit** to keep a multi-step history. Pick one style and keep to it.
5. Delete the branch when GitHub offers.

To try a PR locally: `gh pr checkout 12` (GitHub CLI), or
`git fetch origin pull/12/head:pr-12 && git switch pr-12`.

## Releasing

1. Move the `Unreleased` entries in `CHANGELOG.md` under a new heading,
   `## [0.1.0] - YYYY-MM-DD`, and merge that change through a PR.
2. Tag the merge commit and push the tag:
   ```bash
   git switch main && git pull
   git tag -a v0.1.0 -m "PITWALL v0.1.0"
   git push origin v0.1.0
   ```
3. On GitHub: **Releases → Draft a new release**, choose the tag, paste the changelog
   section and publish.

## Real-data verification

1. **Actions → Real-data integration → Run workflow** (on `main`).
2. When it finishes, add a row to [`docs/VERIFICATION.md`](VERIFICATION.md) with the date,
   commit, result and a link to the run.
3. Only describe a real-data feature as verified once it has a passing row.

## Branch protection (recommended)

**Settings → Branches → Add rule** for `main`:
- Require a pull request before merging
- Require status checks to pass: `Backend (lint · types · tests)`, `Docker image builds`
  (add the frontend job once it exists)
- Do not allow bypassing the above settings (optional while you're the only maintainer)
