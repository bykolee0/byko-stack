```
██████╗ ██╗   ██╗██╗  ██╗ ██████╗     ███████╗████████╗ █████╗  ██████╗██╗  ██╗
██╔══██╗╚██╗ ██╔╝██║ ██╔╝██╔═══██╗    ██╔════╝╚══██╔══╝██╔══██╗██╔════╝██║ ██╔╝
██████╔╝ ╚████╔╝ █████╔╝ ██║   ██║    ███████╗   ██║   ███████║██║     █████╔╝ 
██╔══██╗  ╚██╔╝  ██╔═██╗ ██║   ██║    ╚════██║   ██║   ██╔══██║██║     ██╔═██╗ 
██████╔╝   ██║   ██║  ██╗╚██████╔╝    ███████║   ██║   ██║  ██║╚██████╗██║  ██╗
╚═════╝    ╚═╝   ╚═╝  ╚═╝ ╚═════╝     ╚══════╝   ╚═╝   ╚═╝  ╚═╝ ╚══════╝╚═╝  ╚═╝
 :: byko-plugins ::                                          (Claude Code/Codex)
```

> A minimalist harness that runs on skills and subagents — no extra framework required.

> Korean version: [README.md](./README.md)

## Structure

```
byko-plugins/
├── .agents/plugins/marketplace.json   # Codex marketplace (plugin list)
├── .claude-plugin/marketplace.json    # Claude Code marketplace (plugin list)
├── plugins/
│   ├── byko-stack/        # Claude Code work loop: goal → research → design → implement → verify (skills + agents)
│   ├── byko-stack-codex/  # Codex-native port of the above
│   ├── byko-goal/         # Claude Code workflow for long goals across repeated sessions
│   ├── byko-goal-codex/   # Codex port using native goals and subagents
│   └── byko-harness/      # Build and maintain a repository harness (shared by Claude Code and Codex)
└── README.md
```

Internal structure of each plugin (only the parts that apply):

```
plugins/<plugin>/
├── .claude-plugin/plugin.json   # Claude Code manifest (Codex: .codex-plugin/plugin.json)
├── skills/                       # Skills (each <skill>/SKILL.md)
├── agents/                       # Subagent definitions
├── shared/                       # Cross-skill conventions and templates
└── scripts/                      # Tools skills invoke
```

## Installation

### Claude Code

#### 1. Register the marketplace

Inside a Claude Code session, register this repository as a marketplace:

```
/plugin marketplace add bykolee0/byko-stack
```

If you have cloned the repo locally, a local path also works:

```
/plugin marketplace add /path/to/byko-plugins
```

#### 2. Install a plugin

Install any plugin from the registered marketplace:

```
/plugin install byko-stack@byko-plugins
```

The repository harness builder installs separately with `/plugin install byko-harness@byko-plugins`. After installation, run `/plugin` to verify it is active.

#### 3. Update

Pull the latest changes from the upstream repository:

```
/plugin marketplace update byko-plugins
```

### Codex

This repository also includes Codex plugin metadata.

- Marketplace metadata: `.agents/plugins/marketplace.json`
- Harness plugin manifest: `plugins/byko-harness/.codex-plugin/plugin.json` (the same plugin Claude Code uses)
- Codex-native port manifest: `plugins/byko-stack-codex/.codex-plugin/plugin.json`
- Long-goal port manifest: `plugins/byko-goal-codex/.codex-plugin/plugin.json`
- Harness skill directory: `plugins/byko-harness/skills/`
- Codex-native skill directory: `plugins/byko-stack-codex/skills/`
- Codex goal skill directory: `plugins/byko-goal-codex/skills/`

For local use, place this repository where Codex can read `.agents/plugins/marketplace.json`, or register this repository as a local marketplace in your Codex plugin marketplace configuration.

If you enabled byko-stack in Codex before, update the marketplace, remove the old plugin, and install byko-harness. Otherwise the old `agent-harness-builder` left in the cache keeps loading alongside the new skill. The remove command works even when byko-stack no longer appears in the list.

```
codex plugin remove byko-stack@byko-plugins
codex plugin add byko-harness@byko-plugins
```

## Plugins

### byko-stack

**0.6.0 — a Claude Code work loop that carries one request from goal to verification and returns to the stage that caused a problem.** Feature work, fixes, refactors, review follow-ups, cause/impact questions about a report or alert, and resuming such work all enter through the `work` skill, which owns the whole request. Research that spends hours on a problem whose answer or method is unknown goes to `research`. Explanation-only questions and general conversation are left alone.

```
request ─▶ work ─▶ restore goal → trace links → design + checks → implement → verify → hand off
                       ▲                                                                   │
                       └───────────── reopen the items of the stage that caused it ────────┘
```

- **Paths.** The result the request wants picks one path: diagnosis (event, cause, impact), change (feature, fix), or composed (comparisons, plan-only, other work). The path's items are copied into the work record; a skipped item stays with its reason.
- **Three ordering gates.** No method before the current state (as-is) is seen. Verification criteria are written before implementation. Nothing is done until the final target commit has an independent verdict.
- **Weight comes from research.** The default is "normal"; "light" needs evidence from research. Sensitive axes (money, permissions, data, policy) add the matching review perspectives and preservation checks instead of being handed to a person.
- **What goes to a person.** Two kinds, in a form that can be decided. First, choices that the evidence (the request and agreements, policy and contracts, existing implementations) cannot settle even after research and whose outcome differs widely by option: conflicts or gaps in policy or intent, major design decisions, and trade-offs with no clear winner. Second, changes the request did not ask for to an existing public contract, stored data, or externally visible behavior, large structural changes, and irreversible, shared-environment, or production actions that were not allowed. Every other design choice is decided from the evidence; those that affect users or differ from the request are reported with their reason under "decided". There are no per-stage approval waits.

**Work record** — `.byko/work/<date-name>/` in the target repository. `.byko/.gitignore` (a single `*`) keeps it out of git, so it never lands in a PR.

| File | Holds | Written / read by |
| --- | --- | --- |
| `brief.md` | Definition of the work: where the request lives, a 5W1H goal, scope and non-goals, repo context sources, judgments and the links they rest on, verification criteria written before implementation. No author conclusions | Written by the main session; every worker reads it first, and a first reviewer reads only this |
| `record.md` | Progress: path, weight, composition, open items, running delegations, decisions and changes, review results and dispositions | Main session only; work resumes from here after compaction or in a new session |
| `answer.md` (research only) | Current conclusion, supporting claims and evidence, counter-evidence, unknowns | Main session only; the reviewer that tries to refute the conclusion reads it |
| Research, candidate, and review result files | Each subagent's own output | That subagent |

**Skills**

| Skill | Role |
| --- | --- |
| `work` | Entry skill. Owns the request and picks the next action from the open items in the work record. Also callable as `/byko-stack:work`. |
| `research` | Digs into a problem whose answer or method is unknown over several hours. From the start it hands genuinely different approaches to subagents that build and measure them, compares the measured results, and continues from the best. Open questions stay in the record and are revised after each answer, and an independent review tries to refute the conclusion before the end. It switches on when the user calls it or hands over hours of research. It is not used for short investigations, where it only adds time. |
| `design` | Method choice and pre-implementation verification criteria; compares candidates when genuinely different approaches exist. Also usable alone for design- or plan-only requests. |
| `review` | Composes multi-perspective independent review, standalone branch/PR review, and judging external PR findings (review bots, CI). |
| `review-run` | Hands one blocking independent review to the reviewer and waits for the result. Called by `work`, `design`, and `review`. |

**Subagents** (`agents/`)

| Agent | Role | Model · effort |
| --- | --- | --- |
| `code-explorer` | Separate research that follows the links a judgment rests on; returns evidence, confidence level, and places searched in a result file. | opus-5-6 · high |
| `implementer` | Implementation unit with a separate write scope; derives tests from the criteria and reports DONE, BLOCKED, or BOUNCE_BACK. | opus-5-6 · high |
| `proposer` | Writes one design candidate for one direction; does not read other candidates or judge. | opus-5-6 · high |
| `reviewer` | Independent review from two stances, criteria check and problem fit; verdict is pass, needs changes, or unverified. | opus-5-6 · high |

Subagents have no Skill or Agent tool, so they cannot call the orchestration skills back or delegate again.

**Effort.** `work` and `research` run the turn they are invoked in at high. `review` and `design` invoked on their own follow the session effort, because the main's brief and review lenses decided review accuracy. If the session is at xhigh or max, only that turn runs at high, and the session level returns with the next prompt. Opus 5.5 thinks much longer per call at xhigh and max, and in same-case evaluations most of this loop's time came from that output (measurements in the [report](docs/reports/byko-stack-0.5.md)). In interactive sessions, turns opened by a delegation notification run at the session effort again, so the effect is limited to the invoking turn. To run at a higher effort, set the `CLAUDE_CODE_EFFORT_LEVEL` environment variable. It takes precedence over skill and subagent settings, so every subagent, the reviewer included, runs at that level too.

**Changes from 0.4.0.** The spec-driven stage skills (`spec-designer`, `spec-dev`, `eval-gate`, the old `review`) are replaced by `work`, `design`, `review`, and `review-run`, and `codex-eval` is removed. `evaluator` is merged into `reviewer`. The HTML document system (`shared/`, `scripts/byko-doc.py`, `assets/`, `examples/`) is gone. 0.4.0 artifacts left in a target repository (`docs/specs/…`) are read as source material when relevant and are neither migrated nor deleted. `agent-harness-builder` moved to `codex/skills/`, which only Codex sees, and in 0.5.2 it moved to the standalone plugin [byko-harness](#byko-harness). byko-stack is no longer in the Codex marketplace. If you already installed it in Codex, remove it as described in the [Codex section](#codex).

### byko-stack-codex

**0.7.0 — goal-driven playbooks for Codex.** `byko-work` coordinates diagnosis, research, changes, and other work. Diagnosis-only requests stop at an evidence-backed explanation. Specialists remain independently usable.

| Skill | Responsibility |
| --- | --- |
| `byko-work` | Own the request, goal, agreements, execution path, and outcome. |
| `byko-research` | Trace conflicting evidence or test alternative solutions. This opens the same [research playbook](plugins/byko-stack-codex/playbooks/research.md) as `byko-work`. |
| `byko-design` | Establish the goal, preservation and verification criteria, then orchestrate proposals and independent review. |
| `byko-review` | Coordinate independent document, code, and viewer reviews and validate findings. |
| `byko-propose` | Produce a bounded design proposal without recursive orchestration. |
| `byko-analyze`, `byko-implement` | Investigate or implement an assigned scope. |
| `byko-review-document`, `byko-review-code`, `byko-review-viewer` | Perform the assigned review. |
| `byko-build-viewer` | Show how paths branch, outcomes change, and quantities compare. HTML is the default. Preserve exact fields and examples for lookup. |

Start explicitly with `$byko-work` when reliable selection matters. Natural-language discovery depends on the host and model. [Codex CLI 0.176.0 and later](https://learn.chatgpt.com/docs/build-skills#skill-descriptions-in-codex-cli) list only skill names and locations by default. Recheck the goal and valid agreements when accepting results, changing direction, and finishing.

**Research examples**

- `$byko-work Trace why these two benchmarks disagree and recommend an option for our workload. Leave the product unchanged.`
- `$byko-research Find ways to reduce search latency while preserving accuracy. Apply and verify a solution only if it is at least 20% faster on the same inputs.`

Use research when early findings determine what to investigate or test next. The lead checks source claims and conditions, tries competing approaches in separate copies, and remeasures promising results. When delegation is unavailable, it continues directly and discloses the missing independent review. Only requested changes that meet the constraints move into the change workflow.

Ordinary development and performance improvements start in the change workflow even when the user leaves the implementation open. Research applies when the request calls for tracing evidence or testing alternatives, or when a specific question needs further investigation. Incident diagnosis and routine comparisons keep their existing paths.

Reuse and update existing shared work artifacts. New persistent work starts at `docs/work/<task>/index.md`; split analysis, design, and verification only when independently reading or updating them is useful. No mandatory per-stage or per-agent document set. Handoffs connect goals and primary evidence to the actual target; a summary is not proof of complete context.

When the solution is open and the budget allows parallel work, the lead and an independent researcher run separate experiments. The lead compares eligible candidates on common inputs and keeps the strongest result while testing the next hypothesis. When results vary across attempts, the lead includes earlier solutions in the comparison and verifies the selection on separate inputs. Parallel work can increase model usage.

For a long study with a time limit, the default is to compare results at one third, test a different assumption and compare again at two thirds, then reserve the last sixth for verification and reporting. User deadlines and the time required to verify results take priority. The [time calculator](plugins/byko-stack-codex/scripts/research_clock.py) reports the current phase and remaining time when invoked. It does not run work while the session is closed.

Six roles cover analysis, proposals, implementation, independent research, review, and viewer production. The [role guide](plugins/byko-stack-codex/agents/README.md) explains configuration and host limitations. The helper prepares spawn arguments. It does not register or execute agents or enforce permissions.

**Migration from 0.5:** `codex-spec-dev` → `byko-work`, `codex-spec-designer` → `byko-design`, `codex-review` → `byko-review`. The plugin identity stays unchanged. Old-name wrappers are not retained. Existing task documents are reused, and historical reports keep their original names.

See the [0.6 implementation report](docs/reports/byko-stack-codex-0.6.md) and the [design decision comparison](docs/reports/byko-stack-codex-design-decisions/README.md) for the test conditions and observed behavior.

### byko-goal

A workflow that autonomously completes long-running goals across **repeated fresh sessions**. It breaks a goal too large for one session into session-sized checklist items and completes them one at a time. Domain-agnostic — code, writing, planning, research; the "done" criteria are defined as data in the goal's documents, not hardcoded.

The core is a split between a **driver (long-lived, lightweight) / worker (disposable, heavy) / disk state**. The long-lived driver never does the work itself — it spawns one worker per task and receives a single-line result, so it never bloats. Each disposable worker finishes implementation, evaluation, and revision inside its own context, then dies. The only memory is the documents under `docs/goals/<slug>/`, so progress survives context compaction and session termination losslessly.

Regression and plan drift are caught in three layers — each task's evaluator also re-checks the prior tasks it touched (targeted), an `auditor` runs every `checkpoint_every` tasks to check global regression and whether the remaining checklist still holds (periodic), and a final eval inspects the whole at the end. **The goal and completion conditions are fixed**; the checklist is re-planned by the auditor as work proceeds (destructive changes are capped by a budget).

Since 0.3 the harness also has a **model of cost and time**, derived from measurements across nine goals run with this plugin. ① The source of truth for verdicts and attempts is the `eval/NN-<ts>.md` file; the driver cross-checks the worker's claim against file counts and the verdict line — the party being capped never counts itself. ② The documents read on every iteration (goal · knowledge · ownership · run-state) have a read contract (who reads what, every time) and a write criterion ("will the next worker need this every time?"), and at each checkpoint the auditor moves whatever does not belong there into area files or archive/ — contract files and the append-only log (`history.md`) are never mixed. Size is not the criterion; location, form, and relevance are, and the signal is the trend of real per-task time and tokens. ③ Completion conditions must be closable by one evaluator in one attempt (only as many as needed, folded into a single entry point where one exists, predicates with a fixed point), and harness bookkeeping is never a condition. ④ The driver measures active time and stalls; the auditor watches the per-task cost trend — measured where the cost is actually paid.

**Skills**

| Skill | Role |
| --- | --- |
| `goal-design` | Designs a long goal with the user and produces the document set (goal.md, run-state.md, knowledge.md). Decomposes the goal into session-sized tasks and sets completion conditions and caps (iterations/time). |
| `goal-run` | The fire-and-forget driver. Spawns a worker per task until the checklist is complete or a cap is hit, and cross-checks each result against disk (eval files, attempt counts). Re-reads disk each iteration for lossless resume; records per-task time/tokens and detects stalls. |

**Subagents** (`agents/`)

| Subagent | Role |
| --- | --- |
| `worker` | A disposable executor that completes one task end to end. Writes the completion conditions, does the work, and gets independent verification from a single evaluator, revising until it passes (the verdict is read from the eval file). Fans out to explorer/general subagents for large tasks. |
| `evaluator` | Independently verifies a task's completion conditions in an isolated context. Distrusts the caller's claims; judges PASS/FAIL against the on-disk source of truth and direct inspection. Writes the report first (PENDING) and updates it, so an attempt survives even if the agent dies. |
| `auditor` | Runs global regression, checklist re-validation, and document tidying (cost trend, moving what does not belong in the every-iteration read set, retiring unfounded operating notes) at periodic checkpoints. Writes details to audit/ and returns only a concise delta to the driver. |
| `explorer` | Read-only investigation (code analysis, web research). Reports only evidence-backed facts. |

All four subagents run on opus-5-6 at xhigh effort.

#### Default workflow

```
/goal-design               →  design the goal + decompose tasks (creates docs/goals/<slug>/)
claude --dangerously-skip-permissions   →  switch to a prompt-free session
/goal-run <slug>           →  autonomous run (repeats until done or cap; re-invoke to resume)
```

Autonomous runs assume a prompt-free (auto-approval) session — `goal-design` ends by guiding the recommended permission setup and the launch command. Shared conventions live in `plugins/byko-goal/shared/`.

### byko-goal-codex

A Codex-native port of the central `byko-goal` ideas: a **fixed goal contract, dynamic task plan, file-backed memory, and independent verification**. It uses the Codex native goal lifecycle instead of requiring blanket auto-approval, keeping autonomous progress separate from action authorization.

Each `docs/goals/<slug>/` stores the fixed contract (`goal.md`), mutable task graph (`plan.md`), machine state (`state.json`), curated knowledge (`knowledge.md`), and append-only history (`journal.md`). Tasks are preserved as `superseded` instead of being deleted, so auditor-driven add/split/refine/reorder changes retain their rationale and history.

Only the main session updates authoritative state. Workers perform assigned tasks, fresh evaluators judge disk truth and direct evidence without receiving worker claims, and auditors check regressions and remaining plan validity at checkpoints. Write workers run in parallel only when their ownership is genuinely disjoint.

**Skills**

| Skill | Role |
| --- | --- |
| `codex-goal-design` | Defines the objective, DoD, scope, authorization boundary, and task acceptance criteria, then creates the durable goal artifact set. |
| `codex-goal-run` | Creates or resumes the native goal and orchestrates worker/evaluator/auditor subagents until completion or a safe stop. |

#### Default workflow

```text
$byko-goal-codex:codex-goal-design <long-running objective>
$byko-goal-codex:codex-goal-run <slug>
```

If a run stops at a cap, approval boundary, or repeated blocker, invoke the same run skill again to resume from `state.json` and the journal. Shared contracts live in `plugins/byko-goal-codex/shared/`.

### byko-harness

**0.2.0 — builds and maintains a harness for coding agents in a repository.** Claude Code and Codex use the same plugin. It has one skill, `agent-harness-builder`.

The goal is that people stop repeating the same explanations to agents working in a repository. The repository's own goals, policies, domain, structure, and operating knowledge go where agents actually read and follow them.

```
<repo>/
├── AGENTS.md          Center: overview and goals, area index (when to open), how to find, code rules, document format, commands, open decisions, upkeep rules
├── CLAUDE.md          @AGENTS.md
└── docs/
    ├── wiki/          Final definitions (SSOT), with policies at the core. Frontmatter required; the first section is "## 정의" (Definition); definition lines end with their evidence
    │   ├── policies/  Policies + index.md (status: confirmed / from-code)
    │   └── domain.md · architecture.md · infrastructure.md · deploy.md · testing.md
    ├── records/       Decision and work records (a log), no upkeep duty
    └── references/    Reference material + index.md
Checks: harness format checks inside the repository's test tool + enforcement checks for must-keep policies
```

| Case | What it does |
| --- | --- |
| New development repository | Collects decisions, writes pages only for what is decided, and adds the format checks |
| Existing development repository | Reads code and docs (parallel per-area analysis for large repositories) and turns only consistently supported facts into definitions. Fills gaps by default; on request, aligns existing docs into this layout |
| Harness upkeep | Re-checks only the scope that changed since each page's `verified` commit, ingests new records, and fixes the format |
| Non-development repository | Same layers; pages are chosen by questions (final definitions, rules, what gets rediscovered, how results are checked) |

```text
/byko-harness:agent-harness-builder set up a harness for this repository
/byko-harness:agent-harness-builder check the harness and bring it up to date
$agent-harness-builder set up a harness for this repository          # Codex
```

A policy whose evidence conflicts is not written; it goes to the "open decisions" section of AGENTS.md and is asked about when a person is in the conversation. The design rationale and verification are in the [report](docs/reports/byko-harness-0.1.md).

**Changes in 0.2.0.** Agents now find the wiki by searching. AGENTS.md gets a "how to find" section (index, then content search, then policy scope, then the definition and its evidence); each definition line states one rule, carries the term's other names, and ends with its evidence as `(근거: path)` (`(Source: path)` in English repositories). For a harness made by 0.1, asking for a harness check upgrades it: the upkeep run adds the section and the new checks. Lines without an evidence tag do not fail; they get one when they are re-checked. Details are in the [0.2 report](docs/reports/byko-harness-0.2.md) (Korean).

## Adding a new plugin

To add another plugin to this marketplace:

1. Create a `plugins/<plugin-name>/` directory.
2. Place the required `skills/`, `commands/`, `agents/`, `hooks/`, etc. inside it.
3. Add `plugins/<plugin-name>/.claude-plugin/plugin.json` for Claude Code or `plugins/<plugin-name>/.codex-plugin/plugin.json` for Codex.
4. Append an entry to the `plugins` array in `.claude-plugin/marketplace.json` for Claude Code or `.agents/plugins/marketplace.json` for Codex.

Claude Code:
```json
{
  "name": "<plugin-name>",
  "source": "./plugins/<plugin-name>"
}
```

Codex:
```json
{
  "name": "<plugin-name>",
  "source": {
    "source": "local",
    "path": "./plugins/<plugin-name>"
  },
  "policy": {
    "installation": "AVAILABLE",
    "authentication": "ON_INSTALL"
  },
  "category": "Productivity"
}
```
