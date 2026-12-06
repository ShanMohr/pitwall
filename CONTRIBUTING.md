# Contributing to PITWALL

Thanks for your interest! Bug reports, data-accuracy reports, documentation fixes and
code are all welcome. Please read the [Code of Conduct](CODE_OF_CONDUCT.md) first.

## Ground rules

1. **Accuracy over features.** Every number PITWALL shows must trace back to a real data
   source, or be clearly labelled synthetic. Never fill missing data with guesses.
2. **Measured vs. interpreted.** Analysis that infers *why* (driving style, strategy) must
   be labelled as interpretation, with its uncertainty stated.
3. **No real F1 data in the repository.** Test fixtures are synthetic and labelled as such.
   Real data is fetched at runtime and cached locally (git-ignored).
4. **Respect upstream services.** Cache aggressively and avoid unnecessary requests to
   FastF1, Jolpica-F1 and OpenF1. They are community-run.

## Development setup

Prerequisites: Python 3.12+, [uv](https://docs.astral.sh/uv/), Node.js 22+.

```bash
git clone https://github.com/ShanMohr/pitwall.git
cd pitwall/backend
uv sync                                   # install Python deps into .venv
uv run pytest                             # run the test-suite (offline)
PITWALL_DATA_MODE=synthetic uv run uvicorn pitwall.main:create_app --factory --reload
```

The API docs are then at <http://localhost:8000/docs>. Use `PITWALL_DATA_MODE=open` (the
default) for genuine data. That needs internet access to the data sources.

## Workflow

1. **Open or pick an issue** so work isn't duplicated. Small typo fixes can skip this.
2. **Branch from `main`** using a prefix: `feat/`, `fix/`, `docs/`, `test/`, `refactor/`,
   `chore/`, `ci/`. Example: `feat/telemetry-delta`.
3. **Commit with [Conventional Commits](https://www.conventionalcommits.org/):**
   `feat(api): add lap telemetry endpoint`, `fix(transform): keep NaT as null`.
   Breaking changes add `!` (e.g. `feat(api)!: ...`) and a `BREAKING CHANGE:` footer.
4. **Run the checks locally** before pushing:
   ```bash
   cd backend && uv run ruff format --check . && uv run ruff check . && uv run mypy src tests && uv run pytest
   ```
5. **Open a pull request** against `main` and fill in the template. CI must pass.
   A maintainer reviews every PR before merging.

## Versioning and releases

PITWALL follows [Semantic Versioning](https://semver.org/). While the version is `0.x`,
minor versions may contain breaking API changes, which are listed in
[CHANGELOG.md](CHANGELOG.md). Every user-visible change adds a line under `Unreleased`.

## Reporting data problems

If PITWALL shows a number that disagrees with an official classification, please open a
**Data accuracy** issue with the season, event, session and what you expected. These are
treated as bugs.
