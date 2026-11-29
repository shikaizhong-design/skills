# Independent PR review output

## Review identity

- Target repository:
- PR or diff:
- Base and head revisions:
- Evidence source:
- Independence status: `BLIND` or `CONTAMINATED`

## Verdict

Return exactly one: `APPROVE`, `NEEDS_CHANGES`, or `BLOCKED_EVIDENCE`.

Give a short evidence-calibrated rationale.

## Material findings

Order findings by severity: `P0`, `P1`, `P2`, then `P3`.

For each finding include:

- title;
- severity and confidence from 0 to 1;
- evidence label: `V`, `I`, or `U` (use `N/A` when evidence does not apply);
- file and smallest useful line range;
- failure scenario;
- impact;
- evidence inspected or reproduction performed;
- smallest practical fix direction;
- missing test or verification when applicable.

If there are no material findings, write `None`.

## Checks performed

List every command or check actually run and its result. Separately list checks
that were unavailable or skipped and why.

## Residual risks and evidence gaps

List inaccessible files, unresolved assumptions, partial diffs, unavailable
network data, or areas not exercised. Never hide an evidence gap behind an
approval verdict.
