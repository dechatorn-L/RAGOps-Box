# AGENTS.md

RAGOps Box: hybrid RAG over Thai/English PDFs (Thai BM25 + `pgvector` + reranker, answers cite page numbers), with an evaluation gate in GitHub Actions and Grafana dashboards. The brief is project 2 in `knowledge-profile/05-selected-project-ideas.md`, and section 2 of that file is the DevOps checklist it must meet.

The user communicates in Thai; reply in Thai unless asked otherwise. The user is also learning DevOps here, so say why, not only what.

## Status

Phase 1 is done: the Labour Protection Act, vector search, and answers from Gemini with checked Citations. The stack is decided in `docs/adr/`, the terms are in `GLOSSARY.md`, and the spec is in Notion. Next step: `/to-tickets` for phase 2, in a fresh session.

## Commands

Everything runs in Docker, on Windows too, because `pdftotext` is only in the image (ADR 0005). CI runs the same commands on every pull request.

| To | Run |
|---|---|
| Start the stack on http://localhost:8100 | `docker compose up --build --wait` |
| Search the law | `POST /search` with `{"question": "..."}`, or try it at http://localhost:8100/docs |
| Get a written answer | `POST /ask` with the same body and `Authorization: Bearer <Gemini key>`. The user enters the key at http://localhost:8100/docs, never an agent |
| Rebuild the test image after a change | `docker compose build test` |
| Print one section of the law | `docker compose run --rm --no-deps test python -m app.passages corpus/labour-protection-act.pdf 41` |
| Test, with a real PostgreSQL | `docker compose run --rm test` |
| Lint | `docker compose run --rm --no-deps test ruff check .` |
| Check formatting | `docker compose run --rm --no-deps test ruff format --check .` |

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

When part of the work fits "Handing work to agy" below, add `ส่ง agy ได้: <ส่วนไหน> - <ทำไมเหมาะ>` and wait for the user's answer about that part only.

Naming a skill is not using it. Call each one with the Skill tool before the work it covers, and announce again when the kind of work changes. If a skill and this file disagree, this file wins.

End the task by telling the user which skills ran, what was checked, and what was updated from "Keep everything in step" below.

## Workflow

[mattpocock/skills](https://github.com/mattpocock/skills) runs the project. The user types the steps marked `/`: suggest the next one, do not start it yourself.

**Plan, once per feature**

1. `/grill-with-docs`: questions until every decision is settled. Terms go to `GLOSSARY.md`, hard-to-reverse choices to `docs/adr/`.
2. `/to-spec`: turns the conversation into a spec in Notion.
3. `scrutinize`: reviews the spec before it is split. Is there a simpler way, and does the flow hold end to end?
4. `/to-tickets`: splits it into small tickets that each work end to end.

**Build, one ticket per fresh session**

Work in the main checkout, not a worktree: `.env`, `docs/agents/` and `.claude/skills/` are git-ignored, so a worktree has no Notion access and no project skills. Work for agy is the exception, on purpose: see "Handing work to agy".

The user types `/implement` with the ticket title. Then, in this order:

1. In Notion, close any earlier ticket whose PR has been merged, then claim this one. No skill: the steps are in `docs/agents/issue-tracker.md`.
2. Branch from an up-to-date `main`. `/implement` commits to the current branch, so never start it on `main`.
3. Build with the skills in the table below. The test points in the spec are already agreed, so `tdd` asks again only about a new one.
4. Run the checks. If retrieval, chunking, prompts or models changed, run the evaluation too and compare with the baseline.
5. Built-in `code-review` on the diff, then fix what is real.
6. Update what the change touched: see "Keep everything in step".
7. Stop and report. When the user says so, push and open the PR. `pr` writes the body, with eval numbers before and after. Name the ticket by its title and never link to Notion: the repo is public.
8. The user merges once the gate is green, or tells you to. Then close the ticket in Notion with the PR link and the result.

**In the last ticket of a phase**: also update Status above, in the same PR, and report what was measured. After the merge, tick the phase on the project card in Notion and suggest `/to-tickets` for the next phase.

## Handing work to agy

`agy` is the Antigravity CLI, a second coding agent that also reads this file. Claude suggests a handoff and prepares it only after the user says yes.

| Hand over | Keep in Claude |
|---|---|
| Work that a command can prove: tests for known cases, a refactor under existing tests, Docker, CI or Grafana config, a load test script | Anything that needs Notion, a key or `knowledge-profile/`: agy must not see them |
| Research from primary sources, saved as a cited note | Tuning of search, chunking, prompt or model: one change at a time, in one log |
| | The Golden Dataset, ADRs, `GLOSSARY.md` and any choice the user has not made yet |

**Claude prepares**

1. `git worktree add --no-track -b <branch> ../RAGOps-Box-<slug> origin/main`. Start from the current branch instead if the work builds on it. The new folder has no git-ignored files, so no key, no Notion IDs and no `knowledge-profile/`, and the two agents never edit the same files.
2. Write `HANDOFF.md` in the root of that folder, in English. It is git-ignored. It has to make sense without the chat and without Notion, so copy what matters and never link to Notion:
   - **Goal**: what and why, in two sentences, with the ticket title
   - **Read first**: the files that matter
   - **Scope**: what to change, and what not to touch
   - **Done when**: each criterion with the command that proves it and the output to expect
   - **Result**: left empty for agy
3. If it belongs to a ticket, comment there that agy has it. Do not touch the same files until it is back.
4. Give the user the two commands: `cd` to the folder, then `agy -i "Read HANDOFF.md and do what it says"`. The user starts agy, never Claude, and never with `--dangerously-skip-permissions`: its questions are for the user. If the work needs the stack running, the main one has to stop first, because both use port 8100.

**agy, when there is a `HANDOFF.md`**

- It replaces "Say which skills before starting" and "Workflow". No Notion, no push, no PR, no merge, and no files outside this folder. Everything else here applies.
- If something is unclear or missing, write the question under Result and stop. Do not guess.
- Commit to the branch you are on. Under Result, write what changed, each command from "Done when" with its real output, and what is not done.

**Claude takes it back**, when the user says that agy is done

1. Read `HANDOFF.md`. An open question goes to the user, and the work stays there until it is answered.
2. In that folder: `docker compose --profile test down -v --rmi local`. Then, from the main checkout: `git worktree remove ../RAGOps-Box-<slug>`. Git refuses when something is not committed: look at it, do not force it.
3. Switch to the branch in the main checkout, or merge it into yours when it is one part of the ticket you are building.
4. Read the whole diff and run every command from "Done when" again. Result is a claim, not proof. Then carry on from step 5 of Build, and say in the report which part agy did.

## Keep everything in step

Do this in the same task as the change, not later.

| When this changes | Update |
|---|---|
| A ticket is claimed, meets a criterion, gets a PR, gets stuck or is merged | The ticket in Notion |
| What gets built, or how | After the user agrees: the spec in Notion and every open ticket it affects |
| A hard-to-reverse choice, or one that contradicts an ADR | After the user agrees: an ADR, through `domain-modeling` |
| The meaning of a term, or a new one | `GLOSSARY.md`, through `domain-modeling` |
| A command to start, test or check | `README.md` and this file |
| A tuning run | `docs/experiments.md`, created with the first run |
| Work that does not belong to the ticket | Nothing in the code. Suggest a new ticket to the user |

## Skill for each kind of work

`ponytail` (full) applies to every code change: the smallest complete change, reusing what exists.

| Work | Use, and for what | Do not use, and why |
|---|---|---|
| Reviewing a spec, a plan or these rules | `scrutinize`: is there a simpler way, and does it hold end to end? | Built-in `code-review`: it reads code diffs |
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
