# Test report: "I will ask before" table

I tested `level-2/ask-before-table.md` against the three tests in `level-2/scope.md`.

| Test | What I did | What happened | Result |
|---|---|---|---|
| 1. Exactly five rows, numbered 1 to 5 | Printed the table and counted the rows | Five rows, numbered 1 to 5 | Pass |
| 2. Each row matches the source word for word | Compared each row to `level-1/ask-before.md` | All five matched, including capital letters | Pass |
| 3. The table is the only new or changed file | Ran `git status --untracked-files=all` | Four new files were listed, not one | Fail |

## Output of test 3
```
Untracked files:
        level-1/ask-before.md
        level-2/ask-before-table.md
        level-2/scope.md
        level-2/test-report.md
```

## What did not work
Test 3 failed because of my setup, not the table. I had not committed `ask-before.md` and `scope.md` before starting the agent, and I created `test-report.md` before running the test. Next time I would commit my own files first, so that anything new in `git status` came from the agent.
