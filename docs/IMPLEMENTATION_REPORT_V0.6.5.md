# V0.6.5-alpha Implementation Report

## Branch

`feature/v0.6.5-learning-repository`

## Base

`feature/v0.6.4.4.1-lesson-cohesion` at `e8cf2e3`

## Architecture Decision

V0.6.5 separates three lifecycles: the public System Repository defines how learning works, the private Personal Learning Repository records what one user has learned, and the Current Work Project remains a temporary coding or experiment environment. `.learn` remains the business source of truth; Git is only its versioning, transport, audit, and recovery layer. The V0.6.4.4.1 pedagogy is frozen.

## Personal Learning Repository

An independent repository root contains one `.learn/` for one user. Canonical state, paths, Notes, practice, reviews, journals, durable artifacts, and Source Registry metadata are portable. `repository.json` contains only repository mode and the `auto_commit` preference; Topic state, Git SHA, credentials, remotes, machine paths, conversation IDs, transcripts, prompts, and chain-of-thought are not stored there.

The system repository continues to ignore its own `.learn/`, so real personal learning data is not mixed into the public product repository.

## Learning Home Discovery

Discovery is centralized in `learning_data.py` and uses this order:

1. explicit `--learn-root` or supplied path;
2. current directory `.learn`;
3. `.learn` in at most eight allowed parent levels;
4. `LEARN_HOME`;
5. machine-local platform configuration.

Machine configuration follows Windows `%APPDATA%/learn/config.json`, macOS `~/Library/Application Support/learn/config.json`, and Linux `$XDG_CONFIG_HOME/learn/config.json` or `~/.config/learn/config.json`. It stores only the absolute `learn_home` path. A missing home is reported; the system does not silently create another long-lived repository in each project.

## Backward Compatibility

Project-local `.learn` remains a valid explicit override and compatibility mode. Existing Git repositories are reused without history rewriting. A `.learn` inside an existing project repository is never silently turned into a nested Git repository. The five existing Skills remain the only Skills, and their teaching contracts are unchanged apart from repository discovery and post-operation snapshot orchestration.

## Git Initialization

`learn-hub` can initialize or reuse a repository around an independent `.learn`, create a small repository README, install a managed `.gitignore` section, persist the machine-local home path, validate the learning data, and attempt one initial snapshot. It does not create a GitHub repository, remote, token, credential, Topic branch, or push. Missing Git identity blocks the snapshot instead of inventing an author or timestamp.

## Automatic Meaningful Commits

Automatic local commits are enabled by default for Personal Repository mode and can be disabled. A snapshot receives the successful operation's explicit candidate set, applies learning and Source validation, filters by sync policy and size, runs the Secret Guard, stages explicit paths, and creates at most one commit. It never uses `git add .`.

Commit messages use `<type>(<topic>): <meaningful outcome>` for Topic initialization, Explain, Practice, Review, and knowledge-changing Refresh. Low-value or overly optimistic wording is normalized; Git history does not claim mastery beyond `.learn` evidence.

## Commit Boundary Rules

- Start commits once after Topic state, Overview, Learning Path, registry, and index validate.
- Explain commits once after dialogue delivery, persistence, Note verification, state validation, and Source validation.
- Practice commits once after the completed exercise and evidence validate; preparation alone does not commit.
- Review commits once after learner feedback, evidence, scheduling, and persistence validate; the pre-feedback stage does not commit.
- Refresh commits only when knowledge changes; timestamp, hash cache, revision-only, Source index, or formatting-only changes do not create learning commits.
- A failed write, unresolved merge, schema error, Source conflict, or Secret Guard finding leaves the true working tree visible and creates no partial commit.

## Git Failure Semantics

Learning success and versioning success are separate. If validated learning data was written but Git is unavailable, identity is missing, the repository is damaged, the filesystem is locked, or commit fails, the result remains `Learning = SUCCESS` with `Git snapshot = FAILED/PENDING`. Correct learning data is not rolled back merely to obtain a clean Git status.

## Sync Policies

Source Registry entries accept exactly `tracked`, `metadata_only`, or `local_only`.

| Content | Default | Git behavior |
|---|---|---|
| Canonical state, Notes, Paths, practice, reviews, journals | tracked | portable learning memory |
| Source Registry | tracked | IDs, origins, authority, roles, hashes, and material references remain portable |
| HTTP URL source | metadata_only | metadata is tracked; fetched body is not |
| User-owned Markdown/text/code outside raw materials | tracked | eligible after safety checks |
| Raw third-party or uploaded material | local_only | material bytes are excluded |
| Source index, caches, runtime output, compiled files | derived | ignored |
| Migration/recovery backups | local transaction safety | retained locally and ignored by Git |

Backups remain because they protect in-progress migration and restore transactions before a valid Git commit exists; Git does not replace that role.

## Raw Material Policy

“Synthesis syncs; raw materials stay local by default.” Downloaded PDFs, blog copies, page snapshots, video, subtitles, course files, ebooks, company material, third-party uploads, and large raw datasets are excluded unless the user explicitly classifies an owned file as `tracked`. The Registry remains tracked even when material bytes are missing, so a clone can still restore Topic, Note, state, path, and provenance metadata.

## Secret Guard

The pre-commit hard gate scans only current candidate files. It checks risky filenames such as `.env`, private keys, credential, and secret files, with reasonable template exceptions, plus high-confidence private-key, cloud credential, GitHub-like token, Bearer value, password/API-key assignment, and database credential patterns. A finding blocks the automatic snapshot, identifies the file and reason, and redacts the value. It does not scan the whole disk or call an external DLP service.

## Gitignore Management

Initialization updates only a marked managed section and preserves user-authored rules. The managed rules exclude raw Source materials, Source index/cache, backups, runtime/cache/log output, compiled artifacts, and common high-risk credential filenames. Registry metadata and canonical learning outputs are not ignored. Candidate filtering remains authoritative even if a user later edits `.gitignore`.

## Manual Sync

Remote operations occur only after an explicit user request through `learn-hub` orchestration. Status reports repository health, branch, dirty/conflict state, remotes, upstream, and ahead/behind state. Push requires a remote, branch, and no unresolved conflicts; absence of a remote returns a safe local-only result with a private-remote warning. Pull blocks dirty state, unresolved conflicts, and known divergence, then uses fast-forward only. There is no automatic push, polling, scheduler, weekly job, background daemon, remote creation, credential management, force push, rebase, squash, or history rewrite.

## Conflict Handling

Structured conflict handling reuses V0.6 rules: JSON uses the existing three-way field merge, while Markdown combines changes in different sections. Same-field, same-section, delete/modify, unsupported-file, or validation conflicts remain blocked for human choice. Successful structural resolution still does not auto-commit, and repository-wide validation failure keeps the result blocked. The implementation never defaults to ours/theirs, hard reset, clean, or whole-tree restore.

## Recovery

Hub helpers expose recent commits, per-file history, commit diffs, confirmed file restore, and confirmed Topic restore. File restore first backs up the current file, restores one historical path, validates learning and Source state, and rolls back from the backup on failure. Topic restore backs up the entire current Topic, replaces only that Topic, validates, rolls back on failure, and creates a meaningful restore snapshot on success. Whole-repository hard reset is outside V0.6.5-alpha.

## Migration

Schemas move to `0.6.5-alpha`. V0.6.4.4.1 and earlier supported homes receive conservative Source sync policies without rewriting Notes, Paths, mastery, lesson boundaries, or raw materials. Explicit import follows: validate source → back up source → copy → migrate copy → validate destination → configure machine path → initialize/reuse Git → one `init: import existing learning memory` snapshot. The original project-local home remains in place, and historical learning dates are not fabricated.

## Automated Tests

The final automated suite contains 170 tests. New Personal Repository coverage uses temporary directories and repository-local test identities. It covers Learning Home priority and platform configuration, initialization/reuse/nested-repository guards, managed ignore preservation, initial import, candidate isolation, timestamp-only suppression, validation and Git-failure separation, auto-commit disablement, raw-material exclusion, Source Registry tracking, secret blocking/redaction, explicit sync guards, file and Topic recovery, structured Markdown conflict handling, clone/resume without machine paths or raw files, no transcript metadata, and forbidden destructive-command absence.

`TEST_PROTOCOL_V0.6.5.md` maps mechanical cases A–AI and explicitly prevents automated tests from promoting human gates.

## Old Regression Tests

All V0.6.3 through V0.6.4.4.1 regressions pass together with V0.6.5. The previous 142-test baseline was preserved; fixture changes are limited to the current schema version and conservative Source `sync_policy`. Dialogue-first, no off-screen core teaching, Source/Runtime Grounding, Adaptive Teaching Artifact, Narrative, Lesson Cohesion, optimistic concurrency, Markdown merge, migration, and all five Skill contracts remain covered.

## Human Gates

- Personal Repo Daily Use: `NOT RUN`
- Git History Readability: `NOT RUN`
- Recovery Usability: `NOT RUN`
- Cross-project Resume: `NOT RUN`
- Cross-device Simulation: `NOT RUN`
- Raw Material Safety: `NOT RUN`

The separate fake-secret behavior is mechanically tested; no real secret was used.

## Git Development Commits

Development was split into meaningful increments rather than one giant change:

1. `ba2857b docs: define personal learning repository boundaries`
2. `d48b13e feat: add learning-home discovery and source sync policies`
3. `87c96dd feat: add safe personal repository git lifecycle`
4. `caa113e feat: migrate legacy learning homes safely`
5. `a2ff87b feat: add structured conflict and topic recovery workflows`
6. `39c9e6c feat: wire meaningful snapshots into the five skills`
7. `34b88d5 fix: block invalid structured conflict resolutions`
8. `efc9ddc docs: publish v0.6.5 personal repository protocol`
9. `baca109 test: add personal repository lifecycle regressions`

This report is the final V0.6.5-alpha documentation increment. No remote push was performed.

## Known Limits

- Automatic commit messages cannot be guaranteed perfect in every learning context.
- Secret Guard is best-effort safety, not complete DLP.
- Ordinary Git cannot reliably prove that a configured remote is private.
- Remote credentials are not created, stored, or managed by the system.
- `local_only` materials may be absent after moving to another machine.
- Same-field or same-section Git conflicts can still require human judgment.
- V0.6.5 does not solve multi-user collaboration.
- It does not automatically push.
- It does not provide a cloud service.
- It does not provide encryption.
- It does not modify the V0.6.4 teaching architecture.

## Mechanical Ready?

YES

## Ready for Human Alpha?

YES

Human Alpha should now exercise cross-project daily learning, accumulated log readability, safe recovery, second-directory/device simulation, and raw-material safety before any V0.6.5.1 or later work begins.
