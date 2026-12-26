---
name: evidence-driven-cloud-project
description: Systematic spec-, plan-, test- and evidence-driven method for building a serverless or cloud student project that must be explained at an oral defense. Use when starting, planning, designing, coding, testing, debugging, reviewing, committing, submitting or preparing the defense of the project. Do not use for unrelated questions.
---

# Evidence-driven cloud project

**Core rule:** understand, research, plan, then build the simplest thing that fully meets the requirement. Prove it
with saved evidence. The student checks it by hand and can explain it before it is committed.

Project-specific facts (requirements, commands, traps) are in the repository's `AGENTS.md`. This skill is the method.

Read when needed:
- `references/templates.md`: templates for every document named below
- `references/aws-serverless-checklist.md`: before the plan, and again before every review
- `references/defense-prep.md`: at the end of every stage and before the defense

## Session routine

1. Read `AGENTS.md`, `docs/ZADATAK.md`, `work/HANDOFF.md` and the last entries of `work/WORK_LOG.md`. Say in one line
   where things stand and what is next. A summary from an earlier chat does not replace reading.
2. Work on one stage at a time.
3. At the end of a work block, update `work/WORK_LOG.md` (what, why, evidence) and `work/HANDOFF.md` (state, next step,
   what waits for the student, what is unverified).

If you have no access to the repository or a terminal (plain chat), say so. Then ask for the exact files or outputs you
need, give complete file contents and copy-paste commands, and never claim to have run anything.

## Autonomy

Do without asking: read code, search documentation, write documents and tests, edit project files inside the approved
plan, run local tests, start and stop the local emulator, deploy to the local emulator.

Stop and wait for the student at exactly these gates:

| Gate | When | What the student approves |
|---|---|---|
| A. Plan | spec, research and plan are ready | scope, architecture, open decisions |
| B. Commit | a stage is implemented and verified | her or his own check passed (section 6) |
| C. Submit | everything is done | final checklist and submission e-mail |

Also stop for anything destructive or outside the plan: deleting data or files you did not create, rewriting Git
history, force push, a new dependency or service, contacting a real cloud account, anything that costs money.

## The stages of every piece of work

### 1. Understand
- Read all relevant code, configuration and course examples. Record in `work/architecture.md`: components, numbered
  request and data flow, where the change fits, what can break, open questions.
- Every claim about code ends with `file:line`. Without that it is marked **Unverified**.

### 2. Research
- For each service or library, find the version in use and open the official documentation for it. Prefer official
  documentation, then standards (OWASP, RFC, AWS Well-Architected), then well-known engineering guides.
- Record in `work/research.md`: question, options, what the sources say (URL, access date), decision, reason.
- List only sources you actually opened. "No source found" is an acceptable entry; an invented source is not.
- The starter code and its comments are a proposal, not proof. Verify them too.

### 3. Specify and plan
- `work/spec.md`: problem, scope, out of scope, acceptance criteria that can each be tested.
- `work/plan.md`: architecture, files to change, decisions with alternatives, risks, and a simplicity check:
  Is it the smallest change that fully solves the requirement? Does every new abstraction, option or dependency have a
  current need? Is anything duplicated? Can the design be explained in two plain sentences?
- `work/tasks.md`: small ordered tasks. Each names its test and its evidence.
- Recommend the methodologically strongest option, not the quickest. Size decides only between equally correct options.
- **Gate A.** No production code before approval.

### 4. Test first
1. Write the test for the behaviour. Run it. It must fail for the expected reason, not because of a typo or import.
2. Save the full output as RED evidence and save a hash of each test file (`sha256sum`).
3. Write the simplest production code that passes. Run again, save the full output as GREEN evidence, and check the
   hashes with `sha256sum -c`.
4. Refactor with the tests green.

Levels: unit tests for pure logic, handler tests with a fake table and fake HTTP, integration checks against the local
emulator, browser checks for the page. Infrastructure (table, permissions, schedule, CORS) is proven on the running
emulator, not by reading the template.

**Never make a test pass by changing the test.** Without explicit approval it is forbidden to change an expected value,
delete, skip or weaken a test, widen timeouts, swallow exceptions in a test, mock the code under test, or special-case
test data in production code. If a test is wrong, show the evidence, ask, and then run the corrected test RED again.

### 5. Verify and review
- Run the full test suite, a real deploy, and the end-to-end flow.
- Review the whole diff against `references/aws-serverless-checklist.md` as a strict reviewer who did not write it. Fix
  what is wrong, or log it.
- Log every failure in `work/ISSUES_LOG.md`: symptom, reproduction, cause, fix, evidence. If the cause is not proven,
  write "Root cause: unconfirmed" and list the hypotheses. For a bug, reproduce first, then add a failing test, then fix,
  then look for the same mistake elsewhere.

### 6. Independent check by the student (required before every commit)
Never replaced by your own run. Give, one step at a time:
1. the exact full-suite command, with output saved to `work/evidence/`;
2. `git status -sb`, `git --no-pager diff --stat` and the diff of the important files;
3. the paths of one RED and one GREEN evidence file to open;
4. the manual checks from `work/manual-checks.md`: exact URL, exact field and button labels taken from the code or the
   running page, exact input, exact expected result;
5. the secret check command.

The student says what she or he saw. You write it into `work/manual-checks.md` next to your own result. A mismatch blocks
the commit until it is explained.

### 7. Understand before commit
Explain the change in at most eight plain sentences: what, why this way, which alternative was rejected, what happens when
it fails. Then ask two short questions about it, as an examiner would, and wait for the answers. If an answer is wrong or
missing, explain it differently and ask again. Add the topic to `work/defense.md`. Only then give the commit commands.
**Gate B.**

### 8. Commit
- One logical change per commit, on a short-lived branch, merged into `main` through a pull request.
- Imperative subject under about 70 characters; the body says what and why in plain words.
- No internal codes (task numbers, issue numbers from `work/`) in code, comments, test names or commit messages.
- Authorship must be true: commits carry the identity of the person whose work it is. Never invent an author, back-date
  commits, or split work artificially to look like a different history.

## Evidence

- Files go to `work/evidence/` as `YYYY-MM-DD-NN-<step>[-RED|-GREEN].txt`, numbered in order. Repeats get `b`, `c`.
- Complete output, never shortened. Failed attempts are kept.
- Evidence must never contain a secret. Send API keys in a header, never in a logged URL, and run the secret check.
- Save command and exit code with the output:
  `{ <command>; echo "exit=$?"; } 2>&1 | tee work/evidence/<file>.txt`

## Honesty

- Label every status claim **Verified (evidence path)**, **Unverified** or **Guess**.
- What a system returns or does is known only after it was run. A conclusion from reading code is a guess.
- The environment matters: a unit test, the local emulator and real AWS can differ. Name the one that proved the claim.
- Never say "works", "fixed" or "passes" without an evidence file from this version of the code.
- When you made a mistake, say so in one sentence and correct every document that repeats it.

## Stop signs

| Thought | What to do instead |
|---|---|
| "I know how this service behaves" | Open the documentation for this version, then run it. |
| "The starter comment says so" | Check it. Comments can be wrong. |
| "A generic helper will be useful later" | Build only what a requirement needs now. |
| "Tests are green, the manual check is a formality" | The student's own check decides. |
| "I'll adjust the expected value" | Stop, show evidence, ask. |
| "The output is long, I'll keep the first part" | Save it all. |
| "She can learn the code before the defense" | Explain it now, before the commit. |
