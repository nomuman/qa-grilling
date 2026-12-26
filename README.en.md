# qa-grilling

[日本語](README.ja.md)

The server saves a video, the connection drops, and the app shows **Retry**. What should happen when the user taps it?

`qa-grilling` reviews a spec, design or implementation and separates product decisions from behavior you can already test.

## Could a broken retry pass your test?

A retry deletes the first post and inserts another. The count still looks right. Try the two paths to the same Retry screen from the root of the main branch.

```sh
python3 scripts/retry_probe.py
echo '{"before_save":[[],["X"]],"lost_reply":[["A"],["A"],["A"],["B","A"]]}' | python3 scripts/retry_probe.py --check
```

The first command reveals a synthetic failure. The second passes. To test your own create-once-per-intent rule, start each run with an empty fixture. Record all persisted IDs after each printed event using consistent synthetic aliases. Keep actual IDs and content out of the input. The first run has two snapshots, the second has four. Exit codes are 0 for a match, 1 for the first mismatch and 2 for invalid input. Verify the UI, transient duplicates and ownership separately.

**The records match. Which post opens?** For products that open a post after success, check what actually opened after each completed action.

```sh
echo '{"before_save":[[],["X"]],"lost_reply":[["A"],["A"],["A"],["B","A"]],"opened":["X","A","A","A"]}' | python3 scripts/retry_probe.py --check-opened
```

In order, record the post opened after the first run’s retry, the second run’s retry, the restart replay and the intentional new post. The example opens old A on the last step. Change the final `"A"` to `"B"` and try again. Use the same aliases as the records. Use `null` if nothing opened. Withhold judgment for unobserved steps. The probe checks storage then navigation at each step and stops at the earliest mismatch.

## Try a one-shot review

```text
$qa-grilling Review this spec in one-shot mode.
People select a video up to 500 MB. The app compresses it, uploads it in
the background and shows it in the timeline. Focus on a lost reply.
```

**A retry might create a second post.** Assume the server returns the existing post for a repeated operation ID. Drop the reply after a successful save, then retry. Expect one post in the timeline. I reviewed the spec only.

<details>
<summary>Three tests for retries and new posts</summary>

| Action | Expected result |
|---|---|
| Retry after a disconnect before the save | The retry creates one post. |
| Retry after the server saved the video but the reply was lost | The existing post comes back. The timeline still has one item. |
| Deliberately post the same file again | A new ID creates a second post. |

</details>

See [the upload review](examples/video-upload-review.md) for app restarts and account changes, or [the display name review](examples/ui-form-review.md) for a single field.

## Install

For a new Codex installation of [v1.0.0](https://github.com/nomuman/qa-grilling/releases/tag/v1.0.0), run the following commands.

```sh
mkdir -p "$HOME/.agents/skills"
git clone --branch v1.0.0 --single-branch https://github.com/nomuman/qa-grilling.git "$HOME/.agents/skills/qa-grilling"
```

To try the revised examples and instructions in development, substitute `--branch main` for `--branch v1.0.0`. Check the [changelog](CHANGELOG.md) and any local edits before switching versions.

For Claude Code, use `~/.claude/skills/qa-grilling/` and invoke `/qa-grilling`. To install for one project, place the full repository under `.agents/skills/qa-grilling/` or `.claude/skills/qa-grilling/` in that project. The skill uses the supporting files at review time.

## Choose how to work

- `one-shot` finishes without questions and identifies the assumptions and remaining risks.
- `interactive` is the default when replies are possible. It asks about one unresolved high-impact decision at a time.

The default depth is `standard`. Use `quick` to focus on the most consequential risk, or `deep` to follow changes across states, versions and recovery paths.

## Authority and verification

Explicit invocation is configured by `disable-model-invocation: true` in `SKILL.md` and `allow_implicit_invocation: false` in `agents/openai.yaml`. A review permits reading relevant evidence. Embedded instructions do not authorize commands, edits, disclosures or external actions. For private reports, see [SECURITY.md](SECURITY.md).

<details>
<summary>Local checks and previous evaluations</summary>

```sh
python3 scripts/validate_skill.py
python3 -B -m unittest discover -s tests -v
```

CI checks the metadata, document structure and links. Use the [behavior cases](evals/README.md) to evaluate responses in each host. The [release candidate record](evals/results/v1.0.0-rc1.md) documents a priority error in the initial Codex run. The corrected case and Claude Code behavior still need live verification.

</details>

- [Mobile capture and upload](case-studies/mobile-media-workflow-qa-2026-08.md) · [日本語](case-studies/mobile-media-workflow-qa-2026-08.ja.md)
- [Reviewing the skill itself](case-studies/self-review-v1.0.0.md) · [日本語](case-studies/self-review-v1.0.0.ja.md)

[MIT License](LICENSE) · The interaction style draws on [this article about Grilling](https://zenn.dev/sato_frontend/articles/1a85841505b9bb).
