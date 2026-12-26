# Sprint 2 (X2) — TODO

**Goal:** every PR to `master` passes lint, types, tests, secret scan and Trivy scans, locally and in CI. Docker builds from the lockfile. `master` blocks merges without green checks ([D-40](DECISION.md)).

**Branching:** feature branch per ticket, off `master`, PR, squash merge ([D-20](DECISION.md)).
**Per-ticket loop:** failing test first, least code, `make check`, PR. Baseline rules are tested in `tests/test_baseline.py`: plain reads of repo files, no new dependency ([D-42](DECISION.md)). Manual checks are listed per ticket.
**X1 history:** PRs #1 to #19 in git. Its open DoD items are X1-8.

**Next actions** (after the X2-1 PR merges)

1. `git switch master && git pull --ff-only`, then `git switch -c feature/x2-2-docker-baseline`.
2. Read `check_health` in `src/sqlwhisper/api.py` first: the healthcheck probe must pass when the API is up and Ollama is down. Then write the failing X2-2 tests.
3. Base image digest: a release at least 14 days old, like every other pin. Log that rule as a D-NN with X2-3 (D-45 cites it).

Order is strict.

---

## X2-0 — Markdown format

**Branch:** `feature/x2-0-md-format`

Tests first

- [x] Red: `make md` fails on the current `*.md` files
- [x] `tests/test_baseline.py`: the Makefile pins an exact `prettier@x.y.z`, `check` runs `md`, `.prettierignore` lists `docs/STRUCTURE.md`

Implement

- [x] `.prettierignore` only: no config file, the Prettier defaults already match the repo style
- [x] Makefile: `md` (check) and `md-fix` (write); `check` runs `md`
- [x] One formatting pass over `*.md`, committed apart from the tooling
- [x] `make tree` to refresh STRUCTURE.md; README says Node is needed for `make check`

**Done when:** `make check` is green on a clean clone with Node installed ([D-43](DECISION.md)).

---

## X1-8 — Retry metric

**Branch:** `feature/x1-8-retry-metric`

Tests first

- [x] Pure helper in `tests/benchcheck.py`: count questions that needed a retry and ended correct (no Ollama)

Implement

- [x] `_report` prints `retried_ok=n/m` next to `first_attempt` and `final`
- [x] Re-run `make bench MODEL=qwen2.5:3b`, record the numbers
- [x] No retried-and-correct sample: reword the PRD metric and DoD item in a new D-NN

**Done when:** the metric "hallucinated column fixed in 2 retries" is shown with numbers or reworded.

---

## X2-1 — Secret scan

**Branch:** `feature/x2-1-secret-scan`

Tests first

- [x] `.pre-commit-config.yaml` has gitleaks with a pinned `rev`
- [x] `.gitignore` ignores `.env` and keeps `!.env.example`

Implement

- [x] Config, and `make hooks` = `uvx pre-commit@4.7.0 run --all-files` ([D-45](DECISION.md))
- [x] Hygiene, pyproject-fmt, codespell, ruff, mypy, `uv lock --check`, Prettier, commit-msg format, pytest on pre-push, `no-commit-to-branch` (master); every `rev` a SHA, every `uv run` `--locked`
- [x] `make hooks-install`
- [x] First `make hooks` run: review the auto-fixes, commit them apart
- [x] Manual: gitleaks `v8.30.1` over the full git history: 30 commits scanned, no leaks

**Done when:** `make hooks` is green and the history scan is clean or handled.

---

## X2-2 — Docker baseline

**Branch:** `feature/x2-2-docker-baseline`

Tests first

- [x] Dockerfile has `uv sync --locked --no-dev`
- [x] `FROM` pins `@sha256:` ([D-46](DECISION.md))
- [x] Dockerfile keeps a non-root `USER`; `.dockerignore` lists `.env` and `backup`
- [x] Compose has a `healthcheck` on `api` and `ui`

Implement

- [x] Read `check_health` first: the probe must pass when the API is up and Ollama is down
- [x] Healthchecks use Python, since `slim` has no curl
- [x] Manual: `docker compose up -d --build`, both services healthy, UI usable in <60 s (UI answered in 2.0 s; API `/health` 200 with Ollama down)

**Done when:** tests green and both containers report healthy.

---

## X2-3 — CI

**Branch:** `feature/x2-3-ci`

Tests first

- [ ] `.github/workflows/ci.yml` triggers on `pull_request` and push to `master`
- [ ] Top-level `permissions: contents: read`
- [ ] Every `uses:` is pinned to a 40-hex SHA
- [ ] Installs with `uv sync --locked`
- [ ] Has Trivy fs, config and image steps

Implement

- [ ] Job `check`: ruff, mypy, `pytest -m "not ollama"`
- [ ] Job `security`: Trivy fs (vuln, secret, misconfig) and config, HIGH,CRITICAL, `--ignore-unfixed`
- [ ] Job `image`: build the Docker image, Trivy image scan
- [ ] Findings: bump the version, or `.trivyignore` with a reason and a date
- [ ] Manual: green run on the branch; a throwaway branch with a lint error goes red

**Done when:** CI green on the PR and red on the deliberate failure.

---

## X2-4 — Dependency updates

**Branch:** `feature/x2-4-dependabot`

Tests first

- [ ] `.github/dependabot.yml` covers `uv`, `github-actions` and `docker`, weekly, with a PR limit

Implement

- [ ] Check the current GitHub docs for the `uv` ecosystem contract before writing it

**Done when:** Dependabot shows the three ecosystems in the repo's dependency graph.

---

## X2-5 — SECURITY.md and CHANGELOG.md

**Branch:** `feature/x2-5-security-docs`

Tests first

- [ ] Both files exist at the repo root
- [ ] `SECURITY.md` names a private reporting route and states "no auth, loopback only"
- [ ] `CHANGELOG.md` has `## [Unreleased]`

Implement

- [ ] Add both to the CLAUDE.md doc map and link them from the README
- [ ] Manual: turn on private vulnerability reporting in the repo settings

**Done when:** tests green and the reporting link works.

---

## X2-6 — Ruff `S` rules (droppable)

**Branch:** `feature/x2-6-ruff-bandit`

- [ ] Size first: `uv run ruff check --select S src tests --statistics`. Over about 10 findings: move to X3
- [ ] Red: add `S` to `select`, lint fails
- [ ] Green: tests ignore `S101`; each real finding is fixed or gets a `# noqa: Sxxx` with a reason
- [ ] Correct the "S rules not enabled" line in CLAUDE.md

**Done when:** `make check` green with `S` on.

---

## X2-7 — Protect `master`, close the sprint

**Branch:** `feature/x2-7-protect-master`

- [ ] Manual: require a PR and the CI job names, no force-push, `enforce_admins` on
- [ ] Verify: `gh api repos/KarthikUdyawar/sqlwhisper/branches/master/protection` lists the checks; a direct push to `master` is rejected
- [ ] Correct the "free plan cannot enforce" line in CLAUDE.md
- [ ] Tick the sprint DoD, write the handoff note

---

## Definition of done (sprint)

- [ ] X1-8 and X2-1 to X2-7 merged (X2-6 may move to X3)
- [ ] CI green on `master`, red on a deliberate failure
- [ ] Full-history gitleaks scan clean or handled
- [ ] No unresolved HIGH/CRITICAL Trivy finding (fs, config, image); every ignore has a reason and a date
- [ ] `docker compose up`: api and ui healthy, UI usable in <60 s
- [ ] `master` protected, direct push rejected
- [ ] Docs match the code; D-40 to D-42 logged
- [ ] Skipped items listed

## Out of scope

Coverage gate, SBOM and signing, SonarQube, DAST, release workflow, `act`. Accuracy work (few-shot, sample values, multi-CSV) is X3.

## Parking lot

- `CsvSource` never disposes its engine; matters once sources can be removed.
- Validation runs against the selected table subset, so a model that uses a table outside it gets a retry.
- On a 500, uvicorn still prints its own traceback, message included. Kept on purpose for local debugging.
- First query after a cold model load can hit `OLLAMA_TIMEOUT_S` (`llm_unavailable`).
