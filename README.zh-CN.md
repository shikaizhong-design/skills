# skills

一组 `SKILL.md` 格式的 agent skill，可用于 Claude Code、Codex、pi 以及其他读取 skill 目录的 agent。

| Skill | 用途 |
|---|---|
| [`independent-pr-review`](skills/independent-pr-review) | 对 PR 或 diff 做盲审、只读评审。评审会第 1 阶段。 |
| [`anonymous-peer-review`](skills/anonymous-peer-review) | 对两份独立分析做匿名互评。评审会第 2 阶段。 |
| [`task-review`](skills/task-review) | 对已完成的 agent 工作做核验（可选盲审交叉验证）。评审会第 3 阶段。 |
| [`china-global-research`](skills/china-global-research) | 中文平台与国际公开网络的只读对照研究，带证据台账和明确的访问缺口。 |
| [`scope-guard`](skills/scope-guard) | 让限定范围的改动不越出授权，并审计最终 diff。 |
| [`verify-before-send`](skills/verify-before-send) | 发送或交付文件前的核验门：精确清单、归属核对、用户确认。 |
| [`sol-pi-codex`](skills/sol-pi-codex) | 长命令输出留档、精确回读并核验引用。非官方改编，见下。 |

## 评审会（review council）

三个评审 skill 是同一流程的三个阶段，由编排者（人或主导 agent，称「主席」）拿到两份独立答案并加以核验。

1. **独立评审。** 主席封存任务（对象、约束、证据），分别交给两个 agent，各自产出第一轮结果，互相看不到。代码评审用 `independent-pr-review`，给出结论（`APPROVE`、`NEEDS_CHANGES`、`BLOCKED_EVIDENCE`）和带标签的发现；分析或方案类任务各自出报告，也可用盲审模式的 `task-review` 作为独立分析。
2. **匿名互评。** 主席把两份结果改称 `Response A` 和 `Response B`，交给运行 `anonymous-peer-review` 的评审者。输出：评分表、逐条主张矩阵、各自最强贡献与最大盲点、共同盲点、给主席的处置指令（`[ADOPT]`、`[REVISE]`、`[REJECT]`、`[VERIFY]`、`[DEFER]`）。它不写最终答案。
3. **主席综合（v2）。** 由主席而不是评审者写出整合结果，保留有依据的分歧。
4. **核验。** 评审者以核验模式运行 `task-review`，对照原始请求检查 v2。输出：唯一一行 `ALLOW: <原因>`，或带详情的 `BLOCK: <原因>`。

三个 skill 共用证据标签：`V` 本次评审中已核实，`I` 基于已检视证据的推断但未确认，`U` 未核实或无法访问，`N/A` 不适用。`I`、`U` 不得升级为 `V`，两个 agent 意见一致不算证据。

这些 skill 刻意设置 `disable-model-invocation: true`：盲审是否成立取决于编排者控制的提示词，所以不应由 agent 在任务途中自行调用。请显式调用（例如在 Codex 里用 `$independent-pr-review`，或在编排提示词里直接点名）。

## 安装

CLI 方式需要 Node.js 22.20 或更高版本。语法依据 [`skills` CLI](https://github.com/vercel-labs/skills)，它会在仓库中发现 `skills/<name>/SKILL.md`。

```bash
# 全部 skill，交互选择 agent（项目级）
npx skills add shikaizhong-design/skills

# 单个 skill、指定 agent、跨项目可用
npx skills add shikaizhong-design/skills --skill scope-guard -a claude-code -g
```

手动安装：复制需要的 skill 目录，保持目录完整。

```bash
cp -R skills/scope-guard ~/.claude/skills/     # Claude Code
cp -R skills/scope-guard ~/.codex/skills/      # Codex（旧目录）
cp -R skills/scope-guard ~/.agents/skills/     # Codex、pi 及其他读取 .agents/skills 的 agent
```

## 说明

- `sol-pi-codex` 是受 [NVlabs/SoL-Pi](https://github.com/NVlabs/SoL-Pi)（MIT）启发的非官方改编，与 NVIDIA 无关联、未获其认可，也不包含上游代码。默认的留档位置和按任务分区依赖 Codex 环境变量（`CODEX_HOME`、`CODEX_THREAD_ID`）；其他环境请用 `--store`。测试：`python3 skills/sol-pi-codex/scripts/test_sol_pi.py`。
- 部分 `agents/openai.yaml` 提供 Codex 界面元数据，其他 agent 会忽略。

## 许可

MIT，见 [LICENSE](LICENSE)。
