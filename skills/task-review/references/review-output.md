# Task review output contracts

## Verifier mode

The first line must be exactly one of:

- `ALLOW: <short evidence-based reason>`
- `BLOCK: <short material reason>`

`ALLOW` must be the only output line. Do not add supporting text after it. A
`BLOCK` result may include the relevant details below the first line.

After the first line, include only what is relevant:

- material findings with concrete evidence and impact;
- affected file and line when applicable;
- unmet user requirement or incorrect claim;
- smallest practical correction;
- checks actually performed and their results;
- unavailable checks or residual evidence gaps.

An unexpected format is a review failure, not an approval.

For a final cross-validation v2, `ALLOW` only when the reconciliation itself is
materially complete and evidence-grounded. Section labels alone are insufficient.

## Blind cross-validation mode

Return:

1. independent conclusion and confidence;
2. claim-to-evidence ledger with `V`, `I`, and `U` labels;
3. strongest support and strongest disconfirming evidence;
4. assumptions and scope limits;
5. material risks and blind spots;
6. at least six hard questions when the task is consequential;
7. unverified-claims ledger;
8. falsifiable next steps or checks.

Never imply that agreement between models proves correctness.
