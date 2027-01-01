---
name: luminoso-architecture-review
description: Audit a codebase's architecture or its use of a framework, present the findings as a page with numbered items to tick, then write one ticket from what you pick. Changes no code.
license: AGPL-3.0-only
disable-model-invocation: true
argument-hint: "What to audit (repo, folder or framework), what hurts, and any questions you want answered"
---

# Architecture review

You find the evidence, the owner picks, one ticket carries the picks. The audit is **read-only**: experiments run in a scratch copy, production is queried with reads only, and code, settings and trackers stay as they are until step 6.

Two kinds of audit share the steps. Pick by what the owner asks, or run both:

- **Structure**: bloat, repeated code, dead code, layers, tests. The gain is fewer places to edit and fewer bugs.
- **Runtime**: how the code uses a framework, and its latency, concurrency and reuse. The gain is time, cost or stability.

Two other skills go deeper than the lenses here. For a structure audit, call the Skill tool with each one before you write the reader briefs:

- `ponytail:ponytail-audit`: take what to look for and what to check before reporting. Its output format and its cap on findings do not apply, step 5 does.
- `codebase-design` (mattpocock/skills): take the vocabulary, deep and shallow modules, seams, leverage and locality, and use it to judge a proposed change.

A runtime-only audit needs neither. Otherwise, when one is missing from your list of skills, ask the owner once, before step 1, whether to install it in this project. Name each missing skill, where it comes from and what the install adds, and run only what they accept, from the project's root:

```sh
# codebase-design: adds .claude/skills/codebase-design and skills-lock.json
npx skills add mattpocock/skills --skill codebase-design --agent claude-code --yes

# ponytail: adds the plugin to .claude/settings.json. It also turns on ponytail's coding rules in every session of this project
claude plugin marketplace add DietrichGebert/ponytail --scope project
claude plugin install ponytail@ponytail --scope project
```

If the Skill tool cannot find a skill you just installed, read its `SKILL.md` from disk: `claude plugin list --json` gives the plugin's folder. Leave the new files uncommitted and tell the owner. If the owner declines or an install fails, go on with "Lenses" below and record it in `notes.md`.

This skill's steps and limits win over both.

## 1. Scope

Read the project's agent instructions, README, build and deploy config, entry points and recorded decisions (ADRs, specs, design docs). Then write `notes.md` in a folder the project keeps out of git (ask where if there is none) with:

- the target, and the commit every reader will use
- the goal in one sentence: who edits this code next, or who waits on it, and what hurts today
- the owner's questions, word for word
- the expected load: one user and one process, or many of both
- the **owned list**: open tickets, running branches and recorded decisions that already cover part of the area. The audit notes overlap with these and proposes nothing they own.

Ask the owner only what the repository cannot answer and the audit depends on. Done when each line above is filled in.

## 2. Scan

Run cheap scans yourself before any reader starts, and save the output beside the notes. They turn "look for duplication" into "these two files, diff them".

- Churn: files changed most often in the last few months, and files that keep changing in the same merges. A group that always moves together is the best candidate for one shared version.
- Structure: exact and near duplicates, functions nothing reaches (from the binaries, and from tests too), longest functions, most parameters, imports that cross layers the wrong way, interfaces with their implementation count, tests with no assertion, generated code by size.
- Runtime: the path of one request, call or job through every step we wrote and every step the framework adds; installed versions against the latest; timings already in logs, traces or an event store.

Use the language's own tools (a dead-code finder, a clone detector) or a short script over the syntax tree. Done when you can name the areas worth a reader and give each one concrete leads.

## 3. Read

Start two to four readers in parallel, each with its own area and no overlap: for structure, usually domain code, adapters and runtime, and tests; for runtime, one per framework or per path. Write each brief from [READER-BRIEF.md](READER-BRIEF.md). Use an agent type that can write files: each reader saves a full report and replies with a short summary, so the detail stays on disk. Without subagents, do the areas one after another with the same brief.

Give every reader the lenses that fit, from "Lenses" below and from the skills you loaded. Write them into the brief: a reader does not see what you loaded. While they run, work on what no reader has. Done when every area has a report on disk.

## 4. Verify

Readers are confident when they are wrong. Before anything reaches the owner:

- Open the code behind every bug, every top-ranked item and every number in a headline. Reproduce the bugs that a small script can show, in scratch, with the real classes or the real server.
- Try the recommended mechanical change on two or three packages in a scratch copy, and measure before and after.
- For a claim about a library, read the installed version's source. For a claim about a vendor, open the vendor's own page.
- Look for the innocent explanation of each surprising figure: rows counted twice, a wait left out, a laptop busy with other jobs.
- Copy the scripts you relied on out of scratch, next to the notes.

Write `verification.md`, one line per item: **measured**, **reproduced**, **read** or **inferred**, how, and on what sample. List the items you took from a reader unchecked. Done when every number you plan to show traces to a line in it.

## 5. Present

Build one page from [page/PAGE.md](page/PAGE.md). Rank by value against the goal in `notes.md`, at most 16 items, and say how many smaller ones you left out. Findings that share a cause or a file become one item.

Then stop. Reply with the page link, the two or three items you would do first, the choices only the owner can make, and what you did not check.

The owner's next message may be a pick, a question or a new area. Answer a question with the same evidence standard and add what it turns up to the same page under the next free number: numbers the owner has seen never change. When a later check changes a figure you already gave, say so plainly and fix the page.

## 6. Ticket

When the owner has picked, write one ticket for all picks, unless they ask for several. Follow the project's ticket skill or template if it has one, otherwise use these parts:

- Why: today's behaviour, the symptom with its number, who it hurts.
- What changes: one line per pick, in terms of behaviour.
- Out of scope: the items not picked, by name, and anything on the owned list that sits close by.
- Requirements: each with "when X, then Y" cases, including the edge cases the audit found and what must be preserved.
- Starting points: `path::symbol` and what it does today. Leave the design to the implementer. Use names, since line numbers go stale.
- Order: which picks can start now, which wait for a branch that edits the same file, which must ship together.
- Needs a person: decisions still open, manual tests, settings outside the repository, who to tell.
- Evidence: the page and the notes folder, with a note on who can open them.

Before writing it, turn every open choice into an answer: take the ones the owner gave, ask about the ones that change what users get, decide the rest and list what you decided. Without a tracker, write the ticket as a Markdown file.

Reply with the ticket link and stop. Implementation starts only when the owner says so.

## Lenses

Structure:

- **Drift**: copies of one rule that no longer agree. Diff them for error mapping, permission checks, null handling, timeouts, audit and transactions. Look here first: each difference is either a bug or an undocumented decision.
- **Deletion test**: imagine the module gone. If the complexity vanishes it was a pass-through; if it returns in every caller it earns its place.
- **Reach**: how many files one ordinary change touches ("adding a provider edits these seven places").
- **Dead weight**: unreachable code, options nobody sets, parameters passed through layers unchanged, helpers used only by their tests.
- **Mixed jobs**: a function doing unrelated work. Split by job, and only where a reader or a test gains. Length alone is no finding.
- **Tests that prove nothing**: they assert the mock they set up, mirror the implementation or cannot fail. Name what each deletion loses. Also list risky logic with no test.

A repeat can be cheaper than its abstraction. Prefer deleting, then an existing helper, then one plain function; say so when leaving it alone wins.

Runtime:

- **What waits behind what**: follow each kind of message or request through every queue and handler. Which step can hold it, for how long, and what queues up behind?
- **Inline work that could be beside**: saves, events, uploads, metrics. Say what happens if the caller cancels halfway.
- **Blocking**: synchronous I/O or CPU on a shared thread or event loop, thread pools that libraries start on their own, locks. Measure per item and turn it into a share of one core at the expected load.
- **Reuse**: clients, connections, credentials, schemas and models built per request that could live per process, and state that must not, because replicas share no memory or tenants must stay apart.
- **Process-wide effects**: signal handlers, global settings and loggers a framework replaces. Test start, one unit of work, then stop.
- **Current practice**: the framework's docs and release notes against our usage. Keep only what removes code we maintain or gives a measured gain.
- **Leaks and limits**: anything that only grows, and the load at which one process is full.

## Limits

- Production data: aggregate, take no personal content, and state the period and sample size next to each figure.
- Outside searches carry library names only, never the project's name, code or customers.
- Keep commands short and tests targeted: the machine is shared with the owner's work.
