# AGENTS.md

RAGOps Box: hybrid RAG over Thai/English PDFs (Thai BM25 + `pgvector` + reranker, answers cite page numbers), with an evaluation gate in GitHub Actions and Grafana dashboards. The brief is project 2 in `knowledge-profile/05-selected-project-ideas.md`, and section 2 of that file is the DevOps checklist it must meet.

The user communicates in Thai; reply in Thai unless asked otherwise. The user is also learning DevOps here, so say why, not only what.

## Status

Planned, no code yet. The stack is decided in `docs/adr/`, the terms are in `GLOSSARY.md`, and the spec and the phase 1 tickets are in Notion. Next step: `/implement` on the first ready ticket, in a fresh session. Later phases get their tickets with `/to-tickets` when the phase before is done.

## Rules that do not bend

- The GitHub repo is public. `.env`, `knowledge-profile/` (student ID, internship) and `docs/agents/` (Notion IDs) stay git-ignored. Never print a key.
- Nothing from the internship goes into code, test data or docs.
- Push, open a PR or merge only when the user says so.
- Report only numbers that were measured, with the command that produced them.

## Say which skills before starting

Before any task bigger than a question or a one-line fix, tell the user in Thai:

```
ใช้: <skill> - <ใช้ทำอะไรในงานนี้>
ไม่ใช้: <skill ที่ดูเกี่ยวแต่ไม่ใช้> - <เหตุผลสั้นๆ>
แผน: <ขั้นตอน> -> <เช็กยังไงว่าเสร็จ>
```

When no skill fits, write `ไม่ใช้ skill: <เหตุผล>` instead of the first two lines. Then carry on, unless the task is ambiguous or hard to undo: in that case ask first.

## Workflow

[mattpocock/skills](https://github.com/mattpocock/skills) runs the project. The user types the steps marked `/`: suggest the next one, do not start it yourself.

**Plan, once per feature**

1. `/grill-with-docs`: questions until every decision is settled. Terms go to `GLOSSARY.md`, hard-to-reverse choices to `docs/adr/`.
2. `/to-spec`: turns the conversation into a spec in Notion.
3. `scrutinize`: reviews the spec before it is split. Is there a simpler way, and does the flow hold end to end?
4. `/to-tickets`: splits it into small tickets that each work end to end.

**Build, one ticket per fresh session**

1. Take the next ready ticket from Notion and claim it. No skill: the steps are in `docs/agents/issue-tracker.md`.
2. Branch from `main`, then `/implement` with the skills in the table below.
3. Run the checks. If retrieval, chunking, prompts or models changed, run the evaluation too and compare with the baseline.
4. Built-in `code-review` on the diff, then fix what is real.
5. `pr` writes the PR body, with eval numbers before and after. The user merges once the gate is green.
6. Set the ticket to Done in Notion with the PR link and the result.

## Skill for each kind of work

`ponytail` (full) applies to every code change: the smallest complete change, reusing what exists.

| Work | Use, and for what | Do not use, and why |
|---|---|---|
| PDF extraction, Thai tokenizer, chunker, page citations | `tdd`: the failing PDF or sentence becomes a permanent test | |
| Metric formulas (`Recall@K`, `MRR`) | `tdd`: expected values worked out by hand | |
| API, database schema, module boundaries | `tdd` at the API; `codebase-design` when a boundary is unclear | `codebase-design` on small changes: nothing to design |
| Tuning chunk size, search weights, reranker or prompt | No skill. Read `docs/experiments.md` first so nothing is tried twice. Change one thing, run the evaluation, compare with the baseline, then add a row even when it got worse: date, change, scores before and after, command, kept or dropped and why | `tdd`: quality is a score, not pass or fail |
| Golden dataset | No skill. The user approves every question, answer and page | Any skill: an agent must not write and grade its own exam |
| Choosing a model, library or cloud service | `research`: primary sources, saved as a cited note. Then an ADR through `domain-modeling` | |
| Docker, Compose, GitHub Actions, Prometheus, Grafana, Terraform | `ponytail` only. Prove it by running it | `tdd`: config is checked by running it, not by unit tests |
| Bug, failing gate, slower latency | `diagnosing-bugs`: reproduce first, then fix with a regression test | For an error that already names its cause: just fix it |
| Web UI | `impeccable` leads; `ui-ux-pro-max` to look up one UX question | `frontend-design`: one design lead is enough |
| Load test and cost report | No skill. Run it and write down what was measured | |
| README and reports | `humanizer` last, on English text | On Thai text: it is written for English |
| Questions, typos, config values, Notion updates | No skill: the instructions would be longer than the work | |

## Skills left out

| Skill | Why |
|---|---|
| superpowers | A second process next to mattpocock. It also builds a whole plan without stopping, and the user wants to steer and learn |
| `wayfinder`, `prototype` | Not needed yet. Add them if grilling cannot finish in one session or decisions wait on experiments |
| `implement-spec` | Builds all tickets in parallel. One at a time is easier to follow and learn from |
| mattpocock `code-review` | A project skill with that name replaces the built-in one |
| `debug-mantra` | Same job as `diagnosing-bugs` |
| `karpathy-guidelines` | Covered by `ponytail`, `tdd` and the announcement above |
| `caveman` | Changes only the reply style |

Do not install or bring back a skill without asking the user.

## Agent skills

### Issue tracker

Notion, in the task database shared with the user's other projects. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root, created when the first term or decision is settled. Use the glossary's terms, and say so when something contradicts an ADR.

### Skill files

Skills live in `.agents/skills/`. Claude Code sees only the ones linked in `.claude/skills/`, which is git-ignored. On a fresh clone, link each folder again with `mklink /J .claude\skills\<name> .agents\skills\<name>` (cmd). `skills-lock.json` pins the mattpocock skills to one commit.
