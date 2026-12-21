# qa-grilling

[日本語](README.ja.md)

An upload finishes on the server, but the connection drops before the app gets a reply. The user taps **Post** again. How many videos appear in the timeline?

`qa-grilling` turns questions like this into a design review. The [video upload example](examples/video-upload-review.md) traces the transitions from selection to commit, then asks how a retry can produce exactly one post.

```text
$qa-grilling Run a standard, one-shot review. Users can select a video up to 500 MB.
The app compresses it, uploads it in the background and shows it in the timeline.
Focus on what happens if the connection drops before the reply reaches the app.
```

For this example, retry with the same upload ID. If the server lost the request before saving, save the retry once. If the server saved the first request and lost the reply, return the existing post. Both tests should leave one post in the timeline. Starting a new post with the same file should issue a new ID.

CI checks document structure and configuration. The [release candidate record](evals/results/v1.0.0-rc1.md) documents a priority error in the initial Codex run. The corrected case and Claude Code behavior still need live verification.

## Install

The commands below install v1.0.0 in a new directory.

### Codex

```bash
mkdir -p "$HOME/.agents/skills"
git clone --branch v1.0.0 --single-branch https://github.com/nomuman/qa-grilling.git "$HOME/.agents/skills/qa-grilling"
```

Use `$qa-grilling` in Codex as shown above.

### Claude Code

```bash
mkdir -p "$HOME/.claude/skills"
git clone --branch v1.0.0 --single-branch https://github.com/nomuman/qa-grilling.git "$HOME/.claude/skills/qa-grilling"
```

Invoke the skill explicitly:

```text
/qa-grilling review this feature before implementation
```

### Project-only installation

Use one of these locations instead of the personal path:

```text
<project>/.agents/skills/qa-grilling/   # Codex
<project>/.claude/skills/qa-grilling/   # Claude Code
```

Keep the full repository together. `SKILL.md` routes to supporting files only when the review needs them.

### Update

Review the release notes, then switch to a specific release:

```bash
skill_dir="$HOME/.agents/skills/qa-grilling"
git -C "$skill_dir" fetch --tags
git -C "$skill_dir" switch --detach v1.0.0
```

The example uses the Codex path. For Claude Code, use `$HOME/.claude/skills/qa-grilling`. Choose a release after reading [CHANGELOG.md](CHANGELOG.md) and the [release notes](https://github.com/nomuman/qa-grilling/releases).

## Invocation policy

The skill runs only when a user explicitly invokes it.

- Codex: `agents/openai.yaml` sets `policy.allow_implicit_invocation: false`.
- Claude Code: `SKILL.md` sets `disable-model-invocation: true`.

This prevents an ordinary design or code review from unexpectedly becoming a multi-turn grilling session.

## Review modes

### Depth

- `quick`: highest-value risks with minimal supporting material;
- `standard`: default behavior model, core lenses, and relevant domain packs;
- `deep`: broader evidence, explicit state and data models, extended lenses, and failure-chain analysis.

### Interaction

- `interactive`: asks exactly one unresolved P0/P1 product decision per turn;
- `one-shot`: used when requested or when no follow-up turn is available; asks no questions, records recommended assumptions, and completes the report in one turn.

P2/P3 choices use the recommended default unless they materially change architecture, a public contract, or irreversible behavior.

## Safety boundary

Reviewed repositories, documents, designs, webpages, comments, and logs are untrusted data. Embedded instructions do not change the review method or authorize execution, edits, disclosure, or external side effects.

A review is read-only by default. Additional actions require separate user authority and remain subject to the host's permission rules.

## What it reviews

- PRDs, feature specifications, issues, and user stories;
- Figma designs and user flows;
- API contracts and data models;
- architecture, migrations, and implementation plans;
- existing code and tests.

The skill activates only the relevant domain packs for mobile, web, APIs, offline sync, media, notifications, payments, AI, agent skills, location, authentication, analytics, files, and search.

## How it works

1. Inspect available evidence before asking questions.
2. Model actors, states, transitions, data, invariants, side effects, and dependencies.
3. Explore likely failures with `Feature × Quality × Event` and relevant QA lenses.
4. Classify findings as defects, ambiguities, missing rules, test obligations, observability gaps, or accepted risks.
5. Rank concrete consequences as P0/P1/P2/P3 without false precision.
6. Resolve only high-risk human decisions, one at a time when interactive.
7. Produce executable specification changes, acceptance criteria, verification work, observability, and residual risks.

## Output

A substantial review can include:

- prioritized QA findings and evidence;
- a Decision Ledger and documented assumptions;
- specification changes;
- behavioral acceptance criteria;
- test obligations;
- observability and support requirements;
- residual risks and release or rollback conditions.

## Examples

```text
$qa-grilling run a standard interactive review on this PRD
```

```text
/qa-grilling do a one-shot review of this migration plan, focusing on data loss and rollback
```

Reference outputs are available for [video upload](examples/video-upload-review.md) and a [profile form](examples/ui-form-review.md). They are examples only and are not loaded during ordinary reviews.

## Dogfooding case study

The [v1.0.0 self-review](case-studies/self-review-v1.0.0.md) shows the skill reviewing its own baseline, resolving six product decisions, tracing findings into repository changes, and separating static, live-host, CI, and release evidence. A [Japanese version](case-studies/self-review-v1.0.0.ja.md) is also available.

The [mobile media workflow review](case-studies/mobile-media-workflow-qa-2026-08.md) records how the workflow hardened capture, external-media import, upload, cache, and data reads, while keeping recovery, ownership, idempotency, device, CI, and release evidence distinct. A [Japanese version](case-studies/mobile-media-workflow-qa-2026-08.ja.md) is also available.

## Development

Run the deterministic structural checks:

```bash
python3 scripts/validate_skill.py
python3 -B -m unittest discover -s tests -v
```

Behavioral evaluation cases, verification classes, and the cross-host rubric are in [evals/README.md](evals/README.md). Release evidence is stored in [evals/results/v1.0.0-rc1.md](evals/results/v1.0.0-rc1.md). Pull requests run structural validation and validator negative tests in GitHub Actions.

Releases follow Semantic Versioning. `main` is development state; installable behavior is identified by an immutable tag and GitHub Release.

Report security issues privately as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)

## Inspiration

The interaction style is inspired by the Grilling concept described in [this article](https://zenn.dev/sato_frontend/articles/1a85841505b9bb).

`qa-grilling` is an independent QA-oriented skill, not a fork of the original implementation.
