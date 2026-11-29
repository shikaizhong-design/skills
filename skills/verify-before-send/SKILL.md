---
name: verify-before-send
description: >
  Mandatory verification gate before sending, packaging, forwarding, uploading,
  or delivering anything to anyone. Use whenever a task means "give X to someone",
  "find the file and send it", "zip this up", "forward the attachment", or "deliver
  this" (发文件、打包发送、转发附件、交付、找文件发给某人). If the file cannot be found,
  say so instead of substituting something that merely looks right; anything out
  of scope is excluded by default, so send less rather than more. Also applies
  whenever the agent locates files on the user's behalf.
---

# Verify Before Send

Why this exists: resolving a vague name to a file is the step most likely to
guess wrong, and a file sent to the wrong place cannot be recalled.

## Rule 1: not found means not found

- When asked to find a file, deliver only what was actually located from explicit
  clues, and report each file's real path and why it matched.
- If nothing matches, say "not found" and list where you looked. Never pad the
  result with "looks like it", "probably this one", or "similar name". A guess
  presented as a match is a false statement.

## Rule 2: mandatory manifest check before any send

Before packaging, sending, forwarding, or uploading anything to anyone:

1. **List an exact manifest**: the absolute path of every file, each confirmed to
   exist with `ls`.
2. **Check each file's ownership and scope** against the task as stated:
   - By person: does it belong to the recipient or to someone the task names?
   - By subject: does it belong to the project or topic the task names?
   - Anything out of scope is excluded. The default is to send less, not more.
3. **Respect context boundaries**: files from a private context unrelated to the
   task (family, personal accounts, other organizations) never leave the machine
   as part of this task. If ownership is uncertain, treat the file as out of scope.
4. **Show the manifest to the user before sending**: paths plus one line saying
   what each file is, and send only after the user confirms. No exceptions: the
   user named a description, not a file, and the mapping from description to file
   is the step most likely to be wrong.

## Rule 3: keep personal and work contexts separate

- If the user's own tools, configuration, or files have a problem, fix it or report
  it to the user. Do not propose pulling a colleague or third party into the user's
  personal matters.
- In reports, keep the user's personal matters and organizational work in separate
  lines, and do not mix them.

## Baseline

- Do not describe what you have not read, claim to have run what you have not
  run, or claim to have checked what you have not checked.
- If confidence is below roughly 90%, stop and verify: read the file, run the
  command, check the documentation. Thinking harder is not verification.
- "I'm not sure, let me check" is always cheaper than a plausible-sounding answer.
