---
name: sol-pi-codex
description: Apply SoL-Pi-inspired efficiency in a coding agent (written for Codex) when edits have known follow-up checks, or when builds, tests, and diagnostics produce long logs. Batch dependent actions, archive output with exact recall, and verify quoted evidence. An unofficial adaptation inspired by NVlabs/SoL-Pi (MIT); not affiliated with or endorsed by NVIDIA, and not NVIDIA's Pi extension.
---

# SoL-Pi mechanisms for coding agents

Use the helper at `scripts/sol_pi.py` inside this skill directory; the commands below are written relative to that directory, so resolve the path from wherever the skill is installed. It uses Python 3's standard library and runs through the agent's existing shell tool, inheriting its permissions. No background service, extra model provider, or credentials are configured.

## Edit and validate together

When an edit and its required check are already known, in Codex, use code mode (`functions.exec`) to await the native edit tool and then its validation in one execution. Run validation only after confirming the edit succeeded. Keep dependent operations sequential and inspect both results; use separate calls when success cannot be determined within that execution. This is workflow-level Action Fusion, not a replacement for the agent's tools. Agents without a code mode simply issue the edit and the validation as consecutive calls.

## Archive long observations

For an authorized foreground build, test, or diagnostic expected to produce long output, run:

```sh
python3 scripts/sol_pi.py run --timeout 120 -- npm test
```

Arguments after `--` are passed directly without a shell. For an actual shell expression, explicitly pass `bash -c '...'`. Ordinary short reads and commands should use native tools directly. Do not wrap interactive commands, background services, commands exposing credentials, or processes needing structured/binary stdout as their direct result. The helper archives combined stdout/stderr locally and returns bounded first/last previews, the real exit status, byte count, SHA-256, handle, and store path. `run` preserves command failure codes; timeout is 124 and interruption is non-success.

For an existing eligible log, use `pack /absolute/path/to/log`. Packing does not establish whether its producer succeeded. Files are snapshots; re-run or re-pack after changes rather than treating an old handle as fresh evidence.

Read omitted content with the returned handle and store (offsets are **bytes**, not characters or line numbers):

```sh
python3 scripts/sol_pi.py --store /returned/store recall HANDLE --offset 4096 --length 8192
```

Each recall checks the archived SHA-256 first. It reports `next_offset` and `eof`; continue as needed. Invalid UTF-8 or a page splitting a character also returns exact base64 bytes and marks the text inexact. Never base an exact quote on that replacement-decoded text. The default store is private and scoped to `CODEX_THREAD_ID`; pass the returned store explicitly to a permitted subagent, without searching other tasks' archives.

The preview is not a summary and does not prove omitted lines are irrelevant. Inspect relevant omitted ranges before conclusions, especially on failure. If archiving fails, the result is not validated: inspect available original output or run the authorized diagnostic directly. Do not repeat a mutation solely to obtain a log.

## Evidence-preserving receipts

When a long log warrants a separately authorized existing subagent, give it the handle, store, SHA-256, question, and read-only scope. Require a short answer plus exact supporting quotes with byte offsets. A receipt file has this shape:

```json
{"handle":"RETURNED_HANDLE","sha256":"RETURNED_SHA256","quotes":[{"offset":0,"text":"exact text from the archive"}]}
```

Verify it before relying on the quotes:

```sh
python3 scripts/sol_pi.py --store /returned/store verify /absolute/path/receipt.json
```

Invalid, empty, stale, or altered quotes fail with a nonzero exit. Verification proves **quotation integrity only**, not semantic correctness, completeness, causality, or task success. If it fails, read the archived evidence and repair the receipt or discard the summary. This helper never dispatches a model or sends logs over the network.

## Limits and provenance

This local implementation adapts mechanisms described in [NVIDIA SoL-Pi](https://github.com/NVlabs/SoL-Pi/tree/d7ecfc089944f0d04b80122a0a9a6ca0d786f3d0). It does not load or modify Pi and contains no copied upstream implementation.

- Observation packing applies only to commands/logs explicitly passed through the helper. It does not retroactively replace observations in Codex history.
- Receipt verification is available; automatic cheap-model reduction is not enabled.
- Pi's economic compaction scheduler and automatic continuation are not ported. Use Codex's existing compaction; do not change its thresholds or add a Stop hook for this skill.
- No benchmark establishes a token, cost, or quality improvement for this adaptation.
- Codex-specific store: the default store is `$CODEX_HOME/sol-pi-observations/<scope>` (`CODEX_HOME` defaults to `~/.codex`), where `<scope>` is a hash of `CODEX_THREAD_ID`. Outside Codex that variable is unset, so every session shares the scope `standalone` under `~/.codex`; pass `--store DIR` explicitly to scope archives per task.
- Raw archives persist locally under `~/.codex/sol-pi-observations/` until explicitly removed. Skill removal alone leaves evidence intact.
