# skills

A small collection of agent skills in the `SKILL.md` format, usable by Claude Code, Codex, pi and other agents that read skill directories.

| Skill | Purpose |
|---|---|
| [`independent-pr-review`](skills/independent-pr-review) | Blind, read-only review of a PR or diff. Council stage 1. |
| [`anonymous-peer-review`](skills/anonymous-peer-review) | Anonymous comparison of two independent analyses. Council stage 2. |
| [`task-review`](skills/task-review) | Verifier (and optional blind cross-check) for completed agent work. Council stage 3. |
| [`china-global-research`](skills/china-global-research) | Read-only research across Chinese-language platforms and the international web, with an evidence ledger and explicit access gaps. |
| [`scope-guard`](skills/scope-guard) | Keeps bounded edits inside the authorized scope and audits the final diff. |
| [`verify-before-send`](skills/verify-before-send) | Gate before sending or delivering files: exact manifest, ownership check, user confirmation. |
| [`sol-pi-codex`](skills/sol-pi-codex) | Archives long command output with exact recall and verifies quoted evidence. Unofficial adaptation, see below. |

## Review council

The three review skills are stages of one process in which an orchestrator (a human or a lead agent, the "chair") gets two independent answers and checks them.

1. **Independent reviews.** The chair seals the task (target, constraints, evidence) and gives it to two agents separately. Each produces a first-round result with no access to the other's work. For code, each runs `independent-pr-review` and returns a verdict (`APPROVE`, `NEEDS_CHANGES`, `BLOCKED_EVIDENCE`) with labeled findings. For analysis or plans, each returns its own report; `task-review` in blind mode can serve as the independent analysis.
2. **Anonymous peer review.** The chair relabels the two results `Response A` and `Response B` and gives both to a reviewer running `anonymous-peer-review`. Output: scorecard, claim-level matrix, strongest contribution and largest blind spot of each, shared blind spots, and instructions to the chair (`[ADOPT]`, `[REVISE]`, `[REJECT]`, `[VERIFY]`, `[DEFER]`). It does not write the final answer.
3. **Chair synthesis (v2).** The chair, not a reviewer, writes the reconciled result, preserving supported disagreement.
4. **Verifier.** A reviewer runs `task-review` in verifier mode on the v2 against the original request. Output: `ALLOW: <reason>` as the only line, or `BLOCK: <reason>` with details.

Evidence labels are shared across all three skills: `V` verified in this review, `I` inferred from inspected evidence but not confirmed, `U` unverified or inaccessible, `N/A` not applicable. `I` and `U` are never upgraded to `V`, and agreement between agents is not evidence.

These skills set `disable-model-invocation: true` on purpose. Their blindness depends on the prompt the orchestrator controls, so an agent should not pull them in on its own mid-task. Invoke them explicitly (for example `$independent-pr-review` in Codex, or by name in the orchestration prompt).

## Install

Requires Node.js 22.20 or later for the CLI route. Syntax follows the [`skills` CLI](https://github.com/vercel-labs/skills), which discovers `skills/<name>/SKILL.md` in a repository.

```bash
# all skills, choose agents interactively (project-level)
npx skills add shikaizhong-design/skills

# one skill, one agent, available across projects
npx skills add shikaizhong-design/skills --skill scope-guard -a claude-code -g
```

Manual install: copy the skill folders you want, keeping each folder intact.

```bash
cp -R skills/scope-guard ~/.claude/skills/     # Claude Code
cp -R skills/scope-guard ~/.codex/skills/      # Codex (older layout)
cp -R skills/scope-guard ~/.agents/skills/     # Codex, pi and other agents reading .agents/skills
```

## Notes

- `sol-pi-codex` is an unofficial adaptation inspired by [NVlabs/SoL-Pi](https://github.com/NVlabs/SoL-Pi) (MIT). It is not affiliated with or endorsed by NVIDIA and contains no upstream code. Its default archive location and per-task scoping rely on Codex environment variables (`CODEX_HOME`, `CODEX_THREAD_ID`); elsewhere, pass `--store`. Tests: `python3 skills/sol-pi-codex/scripts/test_sol_pi.py`.
- Some `agents/openai.yaml` files provide Codex UI metadata; other agents ignore them.

## License

MIT, see [LICENSE](LICENSE).
