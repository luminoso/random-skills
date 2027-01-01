# Reader brief

Fill in every part. The reader knows only what is written here. "What I know already" and the numbered questions do most of the work: a brief without leads comes back with general advice.

```text
Read-only <structure | performance> audit of <area> in <absolute path> (<language and version, framework versions, commit>).
Change nothing in the repository: no formatter, no generator, no commit. Experiments go in <scratch path>.
The only other file you write is your report. Read <agent instructions file> first.

Goal: <the goal sentence from notes.md>. The owner will turn chosen items into one ticket for an implementer.

Your area:
- <folders, or one path through the system described step by step>
Other readers cover <their areas>.

What I know already:
- <scan results with names and numbers: "these 7 files changed together in 12 merges", "X.f is unreachable from the binaries">
- Scans: <paths>
- House design, not findings: <decisions the project made on purpose>

Questions to answer:
1. <a question that names files and asks for a mechanism, a count or a measurement>
2. Where have copies drifted? For each: concrete input, wrong result, and whether a test pins it.
3. ...

Already owned, only note overlap: <ticket or decision, with what it covers>

Rules:
- Every finding has file:line evidence and a concrete case: this input or situation leads to this wrong result, wait or extra edit. No case, no finding.
- Mark each claim measured, reproduced, read or inferred.
- Before calling something unused, search the whole tree: source, tests, config, queries, string and dynamic references.
- For library behaviour, read the installed source at <path>, not memory.
- Give the smallest change that works. Say honestly when a repeat is cheaper than an abstraction, and when something is already good.
- Public behaviour changes only to fix a named bug.
- You may run <targeted test or vet command>, never the whole suite. End each blocking command within 60 seconds.
- Send nothing about the project to outside services; search with library names only.

Write <notes folder>/audit-<area>.md: at most 12 findings ranked by <value | latency | cost>, each with evidence, case, change, what must be preserved, size (S/M/L), expected gain and its basis (line delta or time, counted or estimated), and the tests that protect it.
Then: drift bugs, what is already good, leads checked and rejected with the reason, and what you did not read.
Reply with at most 500 words: the ranked findings with their numbers, and every bug.
```

Extra questions that paid off:

- Tests: "Prove the recommended change on two or three packages in the scratch copy, and give compile time and lines before and after."
- Runtime: "List every step between <start> and <first output> with its fixed delay. Which can run in parallel, be prepared earlier, or move after the first output?"
- Dead code: "Check the git log and open plans for a coming user before calling it dead."
