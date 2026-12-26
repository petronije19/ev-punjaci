# Templates

Keep each document to about one page. Write them in plain language.

## work/spec.md
```markdown
# Specification: <name>
Problem: <two sentences>
In scope: ...
Out of scope: ...
## Acceptance criteria
| Requirement (from docs/ZADATAK.md) | Given / when / then | How it is tested |
|---|---|---|
```

## work/research.md
```markdown
## <question>
Options: ...
Sources: <title, URL, opened YYYY-MM-DD>: <what it says>
Decision: ...   Reason: ...   Status: Verified / Unverified / Guess
```

## work/architecture.md
Components, numbered flow, access patterns, what can break, open questions. Each claim about code has `file:line`.

Access patterns table (write it before choosing keys):
```markdown
| Question the application asks | Key or index | Operation | Why this operation is acceptable |
|---|---|---|---|
```

## work/plan.md
```markdown
# Plan
Design in two sentences: ...
## Decisions
| Decision | Alternatives | Why this one | Source |
## Files to change
## Risks and how each is checked
## Simplicity check
```

## work/tasks.md
```markdown
- [ ] <small result> | test: <name> | evidence: <file when done>
```

## work/WORK_LOG.md
```markdown
## YYYY-MM-DD <stage>
Did: ...  Why: ...  Evidence: work/evidence/...  Status: Verified / Unverified
```

## work/HANDOFF.md
```markdown
State: ...
Next step: ...
Waits for the student: ...
Unverified: ...
```

## work/ISSUES_LOG.md
```markdown
## <short title> (open / closed)
Symptom, reproduction, expected, actual, root cause (or "unconfirmed"), fix, evidence
```

## work/manual-checks.md
```markdown
Commit: <sha>   Browser: ...
### <what this proves>
1. Open <exact address>
2. Type <exact text> in <exact field>, press <exact button>
Expected: ...
| Agent saw (evidence) | Student saw | Match |
|---|---|---|
```
The agent's column holds only what it really ran. Otherwise write "not observed by the agent".

## work/defense.md
```markdown
## <topic>
Question: ...
Answer in my own words: <written by the student>
Where in the code: <file:line>
```
