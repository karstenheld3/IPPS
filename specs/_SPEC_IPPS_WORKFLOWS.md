# SPEC: IPPS Workflows

**Doc ID**: IPPSWFLW-SP01
**Feature**: ipps-workflow-standard
**Goal**: Define the standard every IPPS workflow is written and validated against - structure, modes and defaults, guards and workflow scripts, reasoning score and tool-call budget, GRUC (Guides, Rules, Checks) consumption, references - plus the runner and prompt-sequence rules it depends on, so IPPS workflows are robust, effective and deterministic and need reasoning only where the task needs judgement
**Timeline**: Created 2026-09-12, Updated 11 times (2026-09-12 to 2026-11-24)
**Target file(s)**:
- Standard (Sections 4.1-4.5, 13): every workflow in `[PROMPTSYSTEM_FOLDER]/workflows/`
- Target state (Sections 4.6-4.9, 14):
  - `[PROMPTSYSTEM_FOLDER]/skills/write-documents/WORKFLOW_RULES.md`, `WORKFLOW_TEMPLATE.md`, `WORKFLOW_GUIDES.md`, `WORKFLOW_CHECKS.md`
  - `[PROMPTSYSTEM_FOLDER]/skills/write-documents/PROMPTS_RULES.md`, `PROMPTS_GUIDES.md`, `PROMPTS_ROBUSTNESS_GUIDES.md`, `PROMPTS_CHECKS.md`, `PROMPTS_TEMPLATE.md`, `PROMPTS_EXAMPLE_01-SelfContainedSequence.md`, `STRUT_TEMPLATE.md`
  - `[PROMPTSYSTEM_FOLDER]/skills/terminal-robustness/run-supervised.ps1`, `TERMINAL_ROBUSTNESS_GUIDES.md`, `DevinCascade/TERMINAL_ROBUSTNESS_GUIDES.md`
  - `[PROMPTSYSTEM_FOLDER]/rules/agent-behavior.md` (Terminal Hang Prevention steps 2, 3, 5-8 and closing line), `promptsystem-core.md` (STRUT Execution gate sentence)
  - Workspace `NOTES.md` (Workflow-Skill Separation), workspace `FAILS.md` (`GLOB-FL-044` status)
  - `[PROMPTSYSTEM_FOLDER]/workflows/transcribe.md`, `translate.md`, `cleanup.md`, `render.md`, `prime.md`, `sync.md`, `commit.md`, `improve.md`, `write-strut.md`, `write-prompts.md` and the 11 workflows with a Mandatory Re-read section
  - New or extended scripts: `skills/llm-tools/transcription/transcribe-image-to-markdown.py` (extended), `skills/write-documents/translation.py`, `skills/write-documents/prompt-protocol.py`, `skills/promptsystem/cleanup.ps1`

**Depends on:**
- `docs/_INFO_GRUC_GUIDES_RULES_CHECKS.md [GRUC-IN01]` and `specs/_SPEC_GRUC_STANDARD.md [GRUC-SP01]` for GRUC file types and consumer mapping (GRUC-IG-01 to GRUC-IG-03)
- `[PROMPTSYSTEM_FOLDER]/skills/write-documents/WORKFLOW_RULES.md` for workflow document rules (WF-* IDs)
- `specs/_SPEC_IPPS_SKILLS.md [IPPSSKLS-SP01]` for skill GRUC file structure
- `specs/_SPEC_AGENT_TERMINAL_ROBUSTNESS.md [AGENTTERMINAL-SP01]` for the runner contract that the runner change extends
- Session research in `_PrivateSessions_gitignore/_2026-11-24_OptimizeWorkflowReasoningEffort/` (not published):
  - `_INFO_CURRENT_IPPS_WORKFLOW_REASONING_ANALYSIS.md [WFREASONING-IN01]` for measured scores, patterns P1-P6 and root causes in `WORKFLOW_RULES.md`
  - `_INFO_HOW_WRITE_DETERMINISTIC_EXECUTABLE_WORKFLOWS.md [WFREASONING-IN02]` for proposals WFDE-01 to WFDE-12, WFTC-01 to WFTC-07, PRDE-01 to PRDE-09, runner change and guard contract

**Does not depend on:**
- Individual workflow files (this SPEC defines the standard, not specific workflows; Section 4.8 names target-state changes to specific workflows)
- `specs/_SPEC_AGENT_CREATED_FOLDERS.md [AGNTFOLDERS-SP01]` (folder roles are used as they are; this SPEC adds no folder role)

## MUST-NOT-FORGET

- Validate workflows with Section 13; rules apply to new and rewritten workflows, untouched workflows are improvement candidates (IPPSWFLW-DD-08)
- No question as fallback: `Default: [X]` with at most one exception condition (FR-09)
- Judgement output gets `/verify`; facts are checked by guard lines (FR-14)
- One GRUC type per workflow; CHECKS invisible during execution (FR-23, FR-26)
- Edit `[PROMPTSYSTEM_FOLDER]` only; `[AGENT_FOLDER]` and `.claude/` receive changes through sync at the end
- `agent-behavior.md` (12,296 bytes) and `promptsystem-core.md` (11,763 bytes) never grow
- No new rule files; new rules go into existing rule files (IPPSWFLW-DD-10)
- Every guard compares with an independent source (IPPSWFLW-IG-02)
- Runner change is backward compatible: calls with `-Script -Expected -Topic` behave as before, plus `START` line, echo and ` OVERRUN` suffix (IPPSWFLW-IG-01); script flags never reuse runner or common parameter names (FR-34)
- Rule and skill files are general-purpose: examples use generic values
- Net check for every script: score and tool-call count before and after, both recorded

## Table of Contents

1. [Scenario](#1-scenario)
2. [Context](#2-context)
3. [Domain Objects](#3-domain-objects)
4. [Functional Requirements](#4-functional-requirements)
5. [Non-Functional Requirements](#5-non-functional-requirements)
6. [Design Decisions](#6-design-decisions)
7. [Implementation Guarantees](#7-implementation-guarantees)
8. [Key Mechanisms](#8-key-mechanisms)
9. [Action Flow](#9-action-flow)
10. [Data Structures](#10-data-structures)
11. [Logging Requirements](#11-logging-requirements)
12. [Technical Constraints](#12-technical-constraints)
13. [Acceptance Criteria](#13-acceptance-criteria)
14. [Implementation Verification Checklist](#14-implementation-verification-checklist)
15. [Document History](#15-document-history)

## 1. Scenario

**Scope:** Sections 4.1-4.5 and 13 are the standard every workflow is validated against. Sections 4.6-4.9 define the target state of the runner, workflow scripts, named workflows and prompt sequences that the standard relies on. Until FR-27 to FR-30 are implemented, `WORKFLOW_RULES.md` and its companion files lag behind this SPEC; where they differ, this SPEC applies.

**Summary:**
- A workflow is a repeatable process for one task type: frontmatter, Goal/Why/Scope, Trigger, MUST-NOT-FORGET, Parameters, Mode Branching (independent procedures), Context Branching (object types with their rules), On Guard Failure, Report (Section 4.1)
- Deterministic steps are executed, not reasoned: placeholders have sources and defaults, open choices have a default, checks are guard facts with one failure action, `Judgement:` labels mark model work
- Every workflow main path has a reasoning score and a tool-call count; at 8+ points or a recurring 3-point step a workflow script takes the deterministic work (Sections 4.2, 8.1, 8.2)
- Workflow scripts follow one guard contract and run through the supervised runner in one tool call per phase (Sections 4.6, 4.7, 8.3)
- Each workflow consumes one GRUC type; CHECKS stay invisible during execution; rules are referenced by ID, never copied (Section 4.3)
- Validation of a workflow against this SPEC: Section 13

**Problem:** IPPS needs workflows that are robust, effective and deterministic and require less reasoning:
- **Robust** - a run reaches the correct result or stops with a stated reason, also on unexpected input
- **Effective** - a run produces the intended deliverable with few tool calls and little context
- **Deterministic** - the same input leads to the same steps, checks and outcome
- **Less reasoning** - the agent reasons only where the task needs judgement, not to reconstruct what the workflow left open

Today's workflows miss these goals:
- **Robustness**: checks are prose the agent interprets; a `/transcribe` run skipped the stitch step; the `/sync` confirmation rule failed 4 times while it lived only in prose
- **Determinism**: routes, placeholder values, defaults and fallbacks are left open; each run derives them again; "ask user" fallbacks stop autonomous runs
- **Reasoning**: deterministic steps cost reasoning; `transcribe` (15 points), `translate` (14) and `cleanup` (16, Section 2.3) make the agent write or adapt code on every run
- **Effectiveness**: fixed overhead outweighs the task; a script run costs 3 tool calls; prompt sequences add 14-23 tool calls per implementation prompt and 7 boilerplate constraint lines that compete with the task items
- **Validation**: the 2026-09-12 standard checked which sections exist, not whether a workflow runs deterministically; no measure separated a robust workflow from a fragile one

**Solution:**
- One standard for every workflow: fixed anatomy, Parameters with sources and defaults, Mode Branching for independent procedures, Context Branching for object types, defaults instead of questions, `Judgement:` labels for model work (Section 4.1)
- Guards are facts with one failure action instead of prose checks; `/verify` only for judgement output (FR-13, FR-14)
- Reasoning score and tool-call count per main path decide between no change, runbook rewrite and script (Sections 4.2, 8.1, 8.2)
- Workflow scripts with one guard contract take the deterministic work of high-scoring workflows; the runner starts them with arguments and echoes their guard lines, so a script run costs 1 tool call (Sections 4.6, 4.7, 8.3)
- Prompt sequences: start and end protocols become one script call each; standing constraints move into card 00 (Section 4.9)
- Judgement work (transcribing, translating, reviewing, grouping commits) stays with the model and is marked as such
- Acceptance criteria make every workflow checkable against these goals (Section 13)

**What we don't want:**
- Behavior rules only ("execute without narration"): did not prevent `PRECONFIRM-FL-0001` from repeating as `PRECONFIRM-FL-0002`
- A script for every workflow: code, tests and maintenance cost more than the reasoning they save below the threshold
- Scripts that replace judgement (translation quality, commit grouping)
- Guards that compare a value with itself (the `transcribe.md` byte check)
- New rule files, new skill folders, or growth of always-loaded rule files above the 11,800-byte cap
- Hooks as enforcement: IPPS workflows run on several agents with different hook mechanisms
- Breaking changes to the runner call form used by existing prompts and workflows

### Architecture (BEFORE)

```
Workflow text ──> Agent reads workflow + skill files (2-4 reads)
                  ├─> writes .tmp_ wrapper script per command ──> runner ──> _out.txt
                  ├─> reads _out.txt, decides next step (reasoning turn)
                  ├─> writes checks itself (3-point steps)
                  └─> narrates each step
Prompt ──> 7 start steps (8-13 calls) ──> task ──> 6 end steps (6-10 calls)
```

### Architecture (AFTER)

```
Workflow text (Modes, Parameters, linear steps, Judgement: steps)
├─> Agent ──> runner -Script [skill script] -LogFolder [working]/_agentwork [script args]
│             └─> skill script ──> MODE / GUARD / DATA / RESULT lines on stdout
│                 └─> runner echoes them after the end line (1 tool call)
├─> Judgement: step (model work, instruction file named)
└─> On Guard Failure table ──> retry once | fallback | stop and report
Prompt ──> prompt-protocol start (1 call) ──> task ──> findings edit (0-1) ──> prompt-protocol end (1 call)
```

## 2. Context

### 2.1 Sources

- Scores, patterns P1-P6 and rule root causes: `WFREASONING-IN01`
- Score procedure, design rules, tool-call budget, prompt root causes P7-P16, guard contract, worked examples: `WFREASONING-IN02`
- Confirmed decisions: `WFREASONING-DD-01` (scripts plus thin linear workflows) and `WFREASONING-DD-02` (text-based score, threshold 8+ or recurring 3-point step), session `NOTES.md`

### 2.2 Current Facts (as of 2026-11-24)

- `run-supervised.ps1` parameters: `-Script` (mandatory), `-Expected`, `-AliveSeconds` (default 30), `-Topic`, `-ProcessKit`. No script arguments. Log, output, error, stop and kill files are written beside the script. `.py` scripts start with the shared venv Python, `.ps1` scripts with the same `pwsh`. The end line `DONE|KILLED exit=[N] elapsed=[N]s` goes to the log and, with `log=[path]`, to stdout. Exit 124 = killed by stop file, 2 = runner error
- `transcribe-image-to-markdown.py` has a flag CLI (`--input-file`, `--input-folder`, `--output-file`, `--output-folder`, `--model`, `--workers`, `--keys-file`, ...), no subcommands. PDF conversion lives in `skills/pdf-tools/convert-pdf-to-jpg.py`
- `skills/write-documents/` has no script for translation or prompt protocols; `skills/promptsystem/` has no scripts
- Rule file sizes in `[PROMPTSYSTEM_FOLDER]/rules/`: `agent-behavior.md` 12,296 bytes, `promptsystem-core.md` 11,763 bytes, `core-conventions.md` 13,464 bytes (cap 11,800, workspace `NOTES.md` MUST-NOT-FORGET)
- `promptsystem-core.md` File Naming Conventions already states: documents the user creates via `/write-strut` are deliverables (no `__`). The conflict sits in `write-strut.md` Step 2 and `STRUT_TEMPLATE.md`, which default to `_agentwork/__STRUT_[TOPIC].md`
- `WORKFLOW_RULES.md` rule index: HD-01..04, ST-01..07, RF-01..05, CT-01..09, EX-01, BR-01..04. The Mandatory Re-read section has no rule ID
- `PROMPTS_RULES.md` rule index: FT-01..10, ST-01..05, SQ-01..05, CT-01..14, SC-01..08, EX-01..03, HS-01..11, RB-01..08, NM-01..04

### 2.3 Cleanup Score (measured 2026-11-24)

Main path: `/cleanup` without arguments, folder scope. Read in full on 2026-11-24 (676 lines). Score 16, corrects the estimate of about 11 in `WFREASONING-IN01`:
- Read `NOTES.md` for placeholders - 1
- Resolve scope from 6 scopes and 8 resolution rules; "suggest workflow scope" leaves the action open - 2
- Route: categories defined twice (Auto-Delete Categories, File Cleanup); EXECUTION steps refer back to CONTEXT-SPECIFIC - 2
- Assemble the scan script from 8 snippets with `[SCOPE]` and `[MCP_CONFIG_DIR]` (Model Context Protocol (MCP) config folder) - 3 (recurring)
- Resolve `[MCP_CONFIG_DIR]` from a section of another skill file - 2
- "Filter out protected locations from results" without code - 3 (recurring)
- Fails card carry-out - judgement, 0
- Preview from template - 0
- Delete "through the same temp-script pattern when more than a few items" - 3 (recurring; agent writes code, threshold undefined)
- Report - 0

Defects found:
- Category 6 prose lists legacy `_TASKS_*.md` as scaffolding to delete; `promptsystem-core.md` makes single-`_` TASKS files deliverables; the scan snippet does not match them
- Category 6 prose matches legacy `STRUT_*.md` and in the same paragraph protects `STRUT_[TOPIC].md` from `/write-strut`; both names match `^STRUT_`

Tool calls today, main path: about 10 (workflow 1, `NOTES.md` 1, MCP section 1, 2 commands x 3, carry-out edit 1) [ASSUMED: counted from text].

### 2.4 Byte Budget (measured 2026-11-24)

- `agent-behavior.md`: steps 2, 3, 5-8 and the closing line of Terminal Hang Prevention change (FR-38). The OVERRUN flag removes the runtime arithmetic of step 6; the direct skill-script call skips the wrapper instruction of step 1; the `START` line names the stop file of step 5. Target: at or below 11,800 bytes; hard limit: not above 12,296 bytes. Measured with the IMPL text (2026-11-24, replacement script): 12,280 bytes for the draft wording, about 12,276 for the final wording; the target is not reached (`WFREASONING-PR-0006`)
- `promptsystem-core.md`: STRUT placement needs no change (Section 2.2: the rule already exists); the STRUT Execution gate sentence is rewritten with no byte growth (FR-51); measured 11,763 → 11,761 bytes
- `core-conventions.md` is above the cap but not in scope of this SPEC

## 3. Domain Objects

### Workflow

A **Workflow** is a markdown file in `[AGENT_FOLDER]/workflows/` (source: `[PROMPTSYSTEM_FOLDER]/workflows/`) that defines a repeatable process for one task type, invoked as `/[name]`.
- `class` - one of the Workflow Classes below
- `main_path` - the Main Path its score and tool-call count apply to

### Workflow Class

A **Workflow Class** decides which acceptance criteria apply (Section 13):
- `script-backed` - deterministic work of the main path runs in a Workflow Script; the workflow holds calls, `Judgement:` steps and the On Guard Failure list
- `runbook` - no script; linear steps whose checks are written guard conditions
- `judgement-dominant` - the main work is model judgement (review, writing, analysis); scripts only where FR-17 allows

### Mode Branching

**Mode Branching** separates different procedures that are independent of each other. A **Mode** is one linear path through the workflow, selected by input facts listed in the `Modes` section; one mode is the default. A workflow with a single procedure has `## Steps` instead of Modes.

### Context Branching

**Context Branching** separates different object types that share one procedure but need a different context (object or rules). A **Context** is one entry in `# CONTEXT-SPECIFIC` with the lines Detect, Read and Check; a mode step selects it by the Detect lines; the default context is `Other`.

### Main Path

A **Main Path** is the invocation used in most runs of a workflow (e.g. "one local PDF, API keys present"). Score, tool-call count and targets apply to it; rare modes are scored as their own path only when they run often.

### Judgement Step

A **Judgement Step** is a workflow step whose content is the purpose of the workflow and needs the model. Labeled `Judgement:` in the workflow text.
- `input` - file or folder the step reads
- `output` - file or folder the step writes
- `instruction` - file that holds the instructions (e.g. a prompt file or `TRANSLATION_RULES.md`)

### Reasoning Score

A **Reasoning Score** is the sum of points (0-3) over the non-judgement steps of a main path, computed from the workflow text. Points table and threshold: Section 8.1.
- `score` - integer sum
- `recurring_3` - true when a 3-point step runs on every invocation
- `treatment` - `none` (0-3), `runbook` (4-7), `script_candidate` (8+ or `recurring_3`)

### Tool-Call Count

A **Tool-Call Count** (TC) is the number of tool calls on the main path outside judgement steps, counted from the text: `TC = R + c x C + E + L` (Section 8.2).

### Guard

A **Guard** is a check whose result is a fact: `PASS` or `FAIL` plus the measured and expected values. The expected value comes from a source independent of the value measured.
- `name` - snake_case, unique per script
- `result` - `PASS` or `FAIL`
- `values` - `key=value` pairs, at least `expected` and `actual` where a count or size is compared
- `failure_action` - one of `retry once`, `fallback to [MODE]`, `stop and report` (in the workflow's On Guard Failure list)

### Workflow Script

A **Workflow Script** is a skill script (any script inside a skill folder) that owns the deterministic sequence of one workflow's main path. One script per workflow, inside the skill that owns the domain; phases selected by subcommand, or by `--phase` when the script already has a flag CLI.
- `phases` - `prepare`, `run`, `finish`, `check`, `scan`, `delete`, `start`, `end` (only those the workflow needs)
- `output` - lines per the guard contract (Section 8.3)
- `exit_code` - 0 all guards pass, 1 a guard failed, 2 setup or argument error before the first guard

### Runner Call

A **Runner Call** is one start of `run-supervised.ps1`. After the change it takes the script, its arguments and a log folder, and returns the end line plus the script's contract lines in its stdout.
- `script`, `arguments`, `log_folder`, `expected`, `topic`
- `end_line` - `DONE`, `KILLED` or `ERROR`, with `OVERRUN` when elapsed is above both 3x expected and expected + 30 s

### Prompt Protocol

A **Prompt Protocol** is the fixed work before and after the task of an implementation prompt. After the change it is two calls of `prompt-protocol.py`: `start` (checks) and `end` (records and commits).

### Standing Constraints

**Standing Constraints** are the mechanical constraint lines that today repeat in every implementation prompt (working folder, idempotency, hang safety, runtime check, agent tool limits). After the change they live once in card 00 section "Standing constraints".

## 4. Functional Requirements

### 4.1 Workflow Anatomy and Required Sections

Section order of a workflow file (single-path workflows replace `Modes` and the mode sections with `## Steps`):

```
[workflow-name].md
  ---
  description: [when to apply this workflow]
  auto_execution_mode: [optional]
  ---
  # [Workflow Name]
  Goal, Why, Scope                       FR-02, FR-03
  ## Trigger                             FR-04
  ## Required Skills                     FR-32 (when skills are used)
  ## MUST-NOT-FORGET                     FR-05
  ## Mandatory Re-read                   FR-06 (only main-path file inputs)
  ## Parameters                          FR-07 (when placeholders are used)
  ## Modes                               FR-08, FR-09 (Mode Branching)
  ## GLOBAL-RULES                        optional, knowledge for all modes (FR-08)
  ## Mode A: [name]                      FR-10, FR-11, FR-12
  ## Mode B: [name]
  # CONTEXT-SPECIFIC                     optional, Context Branching (FR-08)
    ## [Context]                         Detect, Read, Check
    ## Other                             default context (FR-09)
  ## On Guard Failure                    FR-13 (script-backed workflows)
  ## Quality Gate                        FR-14 (when output is judgement output)
  ## Report                              FR-15
```

Script-backed skeleton: Section 8.5.

**IPPSWFLW-FR-01: Frontmatter** (WF-HD-01)
- YAML frontmatter with a `description` field stating when to apply the workflow; optional `auto_execution_mode`

**IPPSWFLW-FR-02: Goal and Why** (WF-HD-02, APAPL-ST-01)
- After the title: Goal (expected outcome) and Why (problem solved); the reader knows WHY before HOW

**IPPSWFLW-FR-03: Scope boundary** (WF-HD-04)
- One line stating what the workflow does NOT do and which workflow does it instead

**IPPSWFLW-FR-04: Trigger** (WF-BR-04)
- Invocation patterns `/[name] [args]`; each pattern maps to a mode or to the default mode

**IPPSWFLW-FR-05: MUST-NOT-FORGET** (WF-ST-03, WF-CT-10)
- Simple list of 3-10 items, no subheadings, ordered by impact
- Only items the agent would violate without the reminder; each item points to the step that holds the rule (FR-19)

**IPPSWFLW-FR-06: WF-ST-10 Mandatory Re-read lists only main-path inputs** (WFTC-07)
- The section lists only files whose content a main-path step uses; `FAILS.md` is read by `/prime` and at session start, not per invocation
- The section gets this rule ID; its GOOD example changes accordingly

**IPPSWFLW-FR-07: WF-ST-08 Parameters block** (WFDE-03, WFDE-04)
- Every placeholder used in the workflow appears in a `Parameters` list with its source and default
- Precedence stated once: invocation argument → session `NOTES.md` → workspace `NOTES.md` → default
- Values in commands are written as placeholders with defaults (`--workers [WORKERS]`, default 48), never as hardcoded numbers next to a user-given value

**IPPSWFLW-FR-08: WF-ST-01 changed: Mode Branching and Context Branching** (WFDE-01, WF-BR-01)
- Mode Branching (different procedures, independent of each other): a `Modes` list maps input facts to modes with one default; each mode is a numbered sequence from start to final output; no "jump to", no "return here"
- Context Branching (different object types, same procedure, different object or rules): `# CONTEXT-SPECIFIC` holds one H2 entry per context with the lines Detect, Read, Check; one mode step detects the context (Detect lines in listed order, first match wins) and the following steps apply its entry; an entry holds no steps and never routes back into a mode
- Both combine: a mode may use Context Branching; a context never selects a mode
- GLOBAL-RULES holds knowledge for all modes and contexts, no steps
- Duplicated steps across modes are allowed; in a script-backed workflow a shared sequence of 5+ deterministic steps moves into the script, a runbook keeps the duplicate

**IPPSWFLW-FR-09: WF-BR-02 changed: Default instead of question** (WFDE-02)
- The fallback is `Default: [X]` with at most one exception condition
- Context Branching ends with the default context `Other` instead of a "No Context Match" section
- "Ask user" only for the `agent-behavior.md` exception (destructive, irreversible, materially different outcomes)
- The GOOD example of the CONTEXT-SPECIFIC section ("No Context Match: Ask user for clarification") and the Stuck Detection GOOD example ("Ask user for guidance") are replaced by the default pattern

**IPPSWFLW-FR-10: Steps and enumeration** (WF-ST-02, WF-ST-07)
- Steps are numbered and actionable: verb + object + success criterion
- Phases and top-level steps start at 1 with no gaps; sub-numbering numeric only (`1.1`, `1.2`, never `1a`)

**IPPSWFLW-FR-11: WF-ST-09 Judgement steps labeled** (WFDE-07)
- Steps that need the model start with `Judgement:` and name input, output and instruction file
- Unlabeled steps are deterministic; the agent executes them without deliberation

**IPPSWFLW-FR-12: Gate checks** (WF-BR-03)
- Transitions between phases use checkbox items plus one line `Pass: [next action] | Fail: [action]`
- Each item is a fact (guard line, file exists, test result) or a named judgement check

**IPPSWFLW-FR-13: WF-EX-04 Guards are facts with one failure action** (WFDE-05, WFDE-09)
- A guard names what is measured, the expected value and its source, and the action on failure
- Failure actions from the closed set `retry once`, `fallback to [MODE]`, `stop and report`; a `retry once` that fails again → `stop and report`; the same guard failing in 3 runs of the workflow → `stop and report` plus a `PROBLEMS.md` entry
- Exit code 2 has its own entry: run the script's `--help` once, correct the arguments to the documented flags, retry once; second exit 2 → stop and report the stderr line, no other workaround (FR-18)
- Script-backed workflows list one line per guard in an `On Guard Failure` section; runbook guards state their action inline

**IPPSWFLW-FR-14: WF-ST-04 changed: Verification by kind of output** (WFDE-12, WFTC-05)
- Facts (files exist, counts, sizes, states) are verified by guard lines; the agent does not open deliverables to confirm facts the guards report
- Judgement output (transcribed, translated or written text, reviewed code, specifications) gets `/verify`, whether or not a script produced it
- Exception: judgement output scored by a judge model inside the script counts as verified when the score is reported as a guard (`quality_scored`, FR-40)
- A workflow whose output is only facts (e.g. `/cleanup` normal mode) has no `/verify` step
- A workflow with judgement output ends with a Quality Gate (WF-ST-06): checkbox items for its most common failures, last item the `/verify` call
- Quality workflows (`/verify`, `/critique`, `/fact-check`, `/reconcile`, `/drift-detect`, `/improve`) do not run `/verify` on their own findings

**IPPSWFLW-FR-15: WF-EX-05 Report, don't narrate** (WFDE-11)
- Between steps the agent outputs only failed guard lines; the final message follows the workflow's fixed report template (deliverables, guard summary, next step)
- An interpretation statement appears once before Step 1, only when the mode came from an exception condition
- The Report section shows the output format inline (WF-ST-05): show the structure, never only describe it

### 4.2 Execution Rules

Source proposal in brackets. 19 proposals (WFDE-01 to WFDE-12, WFTC-01 to WFTC-07) map to 11 new rule IDs, 4 changed rule IDs and one changed section (IPPSWFLW-DD-09).

**IPPSWFLW-FR-16: WF-EX-02 Reasoning score and tool-call count** (score procedure, WFTC count)
- Every new or rewritten workflow names its main path as the default mode in `Modes`; score and TC per Sections 8.1 and 8.2 are recorded in the review output (`/verify`, `/improve`), not in the workflow file
- Treatment: 0-3 no structural change; 4-7 linear runbook; 8+ or recurring 3-point step script candidate, decided by the net check (FR-17)
- Exception: a 3-point prose guard in a workflow whose deterministic work already runs in a script is rewritten as one factual condition, no new script
- The rule body holds the points table with one generic example per point value

**IPPSWFLW-FR-17: WF-EX-03 Script at the threshold** (WFDE-06, WFTC-03, WFTC-04, net check)
- A script candidate gets a workflow script only when `score_after < score_before` and `TC_after <= TC_before`; both pairs are written in the review output
- One script per workflow, inside the skill that owns the domain; a new phase in an existing script of that skill comes before a new script file
- One script call per phase: all deterministic steps between two judgement steps run in one call
- The script follows the guard contract (Section 8.3)
- Not scripted even above the threshold: judgement-dominant workflows, workflows whose every branch needs a judgement as input, workflows run a few times per year

**IPPSWFLW-FR-18: WF-EX-06 Self-contained main path; run, never read** (WFTC-01, WFTC-02)
- The workflow file is the only instruction file read on the main path; a skill file is read only as instruction file of a `Judgement:` step or on a failure branch
- The workflow states the exact command; on the main path the agent reads neither the script source nor `--help`
- Error branch: exit code 2 or a usage error on stderr → run `[script] --help` once, correct the arguments to the documented flags, retry once (the workflow command and the script flags can drift apart); second exit 2 → stop and report

**IPPSWFLW-FR-19: WF-CT-10 Each rule once** (WFDE-08)
- A rule appears in one place in the workflow; MUST-NOT-FORGET lists only items the agent would violate without the reminder and points to the step that holds them

**IPPSWFLW-FR-20: WF-BR-05 Named handoffs** (WFDE-10)
- Input that belongs to another workflow triggers a handoff by a guard fact: `[guard] FAIL → run /[workflow] [args], then continue at Step [N] with [file]`

**IPPSWFLW-FR-21: WF-EX-07 Batch writes** (WFTC-06)
- One edit per file per run; tracking files are updated once at the end of the run

**IPPSWFLW-FR-22: Autonomous Execution section aligned**
- "Ambiguous (confirmation required)" becomes: ambiguous → default with one exception condition, interpretation stated once (FR-09, FR-15)
- "Destructive (confirmation required)" becomes: confirmation only before deleting or overwriting content that is lost for good, i.e. content neither committed in git nor marked rebuildable or scaffolding by its name (`.tmp_` prefix, `__` prefix, `_agentwork/` folder per `promptsystem-core.md` File Naming Conventions), and before sending external messages (emails, posts)
- `/cleanup` deletions of `.tmp_*`, `__*` and `_agentwork/` content therefore need no confirmation, although git does not track them
- WF-EX-01 keeps its ID; its index line is unchanged

### 4.3 GRUC Consumption

**IPPSWFLW-FR-23: Single GRUC type per workflow** (GRUC-IG-01)
- Each workflow consumes one GRUC file type as primary source: `/verify` reads `*_RULES.md` and `*_TEMPLATE.md` (if a template exists), `/critique` reads `*_GUIDES.md` and links EXAMPLE files, `/drift-detect` reads `*_CHECKS.md` PD items, `/improve` reads `*_CHECKS.md` QI items

**IPPSWFLW-FR-24: No content replication from GRUC files** (GRUC-IG-02, WF-RF-05)
- Workflows reference GRUC content by file and rule ID; they never copy rule descriptions, examples or checklists (FR-19)

**IPPSWFLW-FR-25: GRUC file discovery**
- Quality workflows (`/verify`, `/critique`, `/drift-detect`, `/improve`) find GRUC files by the name pattern `[DOCUMENT_TYPE]_[GRUCTYPE].md` in the skill named under Required Skills
- Other workflows read a skill file only as the instruction file of a `Judgement:` step or on a failure branch (FR-18)

**IPPSWFLW-FR-26: CHECKS invisible during execution** (GRUC-IG-03)
- No step the working agent executes references a `*_CHECKS.md` file; CHECKS are read only by `/drift-detect` and `/improve` after execution

### 4.4 Workflow Creation Files

All four files live in `@skills:write-documents` and follow `GRUC-SP01`.

**IPPSWFLW-FR-27: `WORKFLOW_RULES.md`**
- Holds the WF-* rule IDs with BAD/GOOD pairs, including the 11 new and 4 changed IDs of FR-06 to FR-22; consumed by `/verify`

**IPPSWFLW-FR-28: `WORKFLOW_GUIDES.md`**
- Process guidance for writing workflows; consumed by `/critique`
- Section 1 gains the step "name the main path, compute score and tool-call count, choose the treatment (WF-EX-02)"; Section 2 explains Mode Branching and Context Branching (FR-08); Section 7.1 follows FR-22, Section 7.2 follows FR-13; rule content referenced by ID, not copied

**IPPSWFLW-FR-29: `WORKFLOW_CHECKS.md`**
- Process discipline (PD) items for `/drift-detect` and quality improvement (QI) items for `/improve`
- WF-PD-01 to WF-PD-03 follow the anatomy of Section 4.1, Mode Branching, Context Branching and the default fallback; new PD items: score and tool-call count recorded in the review output, `On Guard Failure` section present, `Judgement:` steps labeled; new QI items: treatment matches score, guards use independent sources (IG-02), one script call per phase (WF-EX-03); WF-QI-06 follows FR-22
- PD and QI items reference the FR IDs of this SPEC

**IPPSWFLW-FR-30: `WORKFLOW_TEMPLATE.md`** (required; SK-FL-07 `_TEMPLATE` suffix)
- Skeleton of Section 4.1 and Section 8.5: Parameters, Modes, one section per mode with `Judgement:` steps, CONTEXT-SPECIFIC entries, On Guard Failure, Quality Gate, Report
- Contains no "Fallback or ask user", no Stuck Detection "Ask user for guidance", no fixed Mandatory Re-read list (FR-06), no unconditional "Run `/verify`" MUST-NOT-FORGET line (FR-14); Optional Sections and Complexity Tiers list the sections of Section 4.1

### 4.5 References

**IPPSWFLW-FR-31: Workflow references** (WF-RF-01)
- Other workflows are referenced as inline code with slash prefix: `/verify`, `/implement`

**IPPSWFLW-FR-32: Skill references** (WF-RF-02)
- Skills are referenced as `@skills:[name]`; the `Required Skills` section lists each skill with what it provides

**IPPSWFLW-FR-33: Placeholders and acronyms** (WF-RF-03, WF-RF-04, WF-CT-02)
- Paths use standard placeholders (`[WORKSPACE_FOLDER]`, `[PROJECT_FOLDER]`, `[SESSION_FOLDER]`, `[AGENT_FOLDER]`, `[PROMPTSYSTEM_FOLDER]`), never hardcoded drive or home paths; every placeholder appears in Parameters (FR-07)
- Acronyms are written out on first use

### 4.6 Runner (`run-supervised.ps1`)

**IPPSWFLW-FR-34: Script arguments**
- Script arguments follow the named runner parameters without a keyword: `-Script [script] -Expected [s] -Topic [T] -LogFolder [W]/_agentwork [script args]`; the runner collects them as remaining arguments (`ValueFromRemainingArguments`, `PositionalBinding = $false`) and passes them in order; each argument survives spaces, quotes and a trailing backslash
- `.py` scripts keep the venv interpreter rule; `.ps1` scripts receive the arguments as script parameters (parameter-name tokens unquoted)
- Reserved flag names: no script flag equals or abbreviates a runner parameter (`Script`, `Expected`, `AliveSeconds`, `Topic`, `ProcessKit`, `LogFolder`, `Arguments`) or a PowerShell common parameter (`Verbose`, `Debug`, `ErrorAction`, `WarningAction`, `InformationAction`, `ProgressAction`, `ErrorVariable`, `WarningVariable`, `InformationVariable`, `OutVariable`, `OutBuffer`, `PipelineVariable`); a collision ends the call with a PowerShell binding error before `START`
- Proven by probe 2026-11-24 (`pwsh -File`): a named `-Arguments` keyword binds only its first token and spills or mis-binds the rest; `--expect` binds to `-Expected`, `--progress` to `-ProgressAction`

**IPPSWFLW-FR-35: `-LogFolder`**
- Optional folder for log, output, error, input, stop and kill files; created when missing
- With `-LogFolder`, file names are `.tmp_[script base name]_[HHmmss]_log.txt` etc.; a second call in the same second appends a letter, so parallel calls of one script never share files
- Without `-LogFolder`, names and location are as today (beside the script)
- The leftover check scans the kill scripts of the folder that holds the kill script

**IPPSWFLW-FR-36: Paths on start, contract lines on end**
- At start the runner prints one stdout line `START: log='[path]', stop='[path]'`, so the agent knows the stop-file path without composing it
- After the end line the runner prints the script's `MODE:`, `GUARD:`, `DATA:` and `RESULT:` lines from the output file, in order
- More than 200 contract lines: the first 200 are printed, then `WARNING: Echo truncated -> 200 of [N] contract lines shown, see '[path]'.`
- No contract lines (ad-hoc tmp scripts): nothing is echoed

**IPPSWFLW-FR-37: `OVERRUN` flag**
- The end line carries ` OVERRUN` when `-Expected` is above 0 and elapsed is above both 3x `-Expected` and `-Expected` + 30 s; log line and stdout line alike
- The flag never ends a command; it only reports

**IPPSWFLW-FR-38: `agent-behavior.md` Terminal Hang Prevention aligned**
- Step 2: skill scripts skip step 1 and run directly with `-LogFolder _agentwork [script args]`; other work goes into a tmp script as today (step 1 unchanged)
- Step 3: the end line and echoed contract lines in the tool output are the result; `_out.txt` is read only when `RESULT` is missing or the echo is truncated
- Step 6: overrun = `OVERRUN` on the end line; the arithmetic is removed
- Byte limit per Section 2.4; `skills/terminal-robustness/` guide text and the Cascade variant describe the direct call with the same wording

### 4.7 Workflow Scripts

**IPPSWFLW-FR-39: Guard contract for every workflow script**
- Output, exit codes and behavior per Section 8.3
- Progress text on stderr follows `LOGGING-RULES.md` (@skills:coding-conventions): Announce > Track > Report, `[ x / n ]` counters at line start with the same counter on parallel report lines, item status `OK.` / `SKIP: <why>` / `ERROR: <what> -> <system error>`, activity status `OK.` / `FAIL:` / `PARTIAL FAIL:`, quoted names and paths (LOG-GN-02), `key='value'` properties (LOG-GN-06), durations above 30 s (LOG-GN-04), no acronym alone (LOG-GN-12); the last stderr line carries a status keyword
- Every blocking call (subprocess, model call, git) is announced on stderr before it starts and has a finite timeout defined as a named constant (LOG-GN-09, Principle of Announce Before Blocking)
- Test scripts follow `LOGGING-RULES-SCRIPT-LEVEL.md` (LOG-SC-01 to LOG-SC-07)
- One failing test fixture per guard and one passing end-to-end fixture per phase
- `--help` documents every parameter with its default; defaults are named constants with a stated reason

**IPPSWFLW-FR-40: Transcription phases in `transcribe-image-to-markdown.py`**
- New input flag `--input-pdf [PDF]` and `--phase run|prepare|finish` (default `run`); all existing flags and their behavior unchanged
- `run`: convert PDF pages to JPG (reuses the `pdf-tools` conversion), transcribe pages, stitch, clean up
- `prepare`: convert and guard only (Mode B: the agent transcribes pages); `finish`: stitch, guard, clean up
- Guards in order: `input_found`, `pages_converted` (JPG count = PDF page count from Poppler `pdfinfo`), `pages_transcribed` (page `.md` count = JPG count, every page file non-empty), `quality_scored` (best judge score of every page at or above `--min-score`; FAIL lists the pages), `stitch_complete` (page markers = page count; output bytes = bytes computed from the page files on disk), `temp_removed`
- Resumable: a re-run skips pages whose `.md` exists and is non-empty; `--force` keeps its meaning
- One output file per PDF; splitting into parts is a script option, not an agent decision

**IPPSWFLW-FR-41: Translation script `skills/write-documents/translation.py`**
- `prepare [input] --target [LANG]`: `MODE` line for input type (`md`, `pdf`, `srt`, `folder`); for PDF the guard `text_extracted` (200+ characters per page via Poppler `pdftotext`); split into chunk files at heading boundaries, 5000 tokens or less each, guard `chunks_written`; settings file with per-language defaults from `TRANSLATION_RULES.md` (addressing form, localization) and term pairs from `NOTES.md` when present
- `check [input] --target [LANG]`: stitch chunks to `[name]_[LANG].[ext]`; one guard per automated check of today's Phase 1 (term consistency, native characters, structure counts, untranslated items; subtitles: block count, timing, line length, lines per block; CJK (Chinese, Japanese, Korean): script and punctuation)
- A check whose hits need interpretation prints `GUARD: [name] FAIL: candidates=[N], file='[path]'` and writes the candidates file; reviewing it is a judgement step
- `check` is re-runnable after every fix

**IPPSWFLW-FR-42: Cleanup script `skills/promptsystem/cleanup.ps1`** (normal mode only)
- `scan --scope [path] [--category review]` (PowerShell names `-Scope`, `-Category`, `-List`): categories 1-7 and INFO markers with today's patterns and exclusions; protected locations filtered; `_archive*` never entered; MCP config directory resolved by the script; writes the item list to a scan file in `_agentwork/cleanup_[HHmmss]/` of the working folder (IG-05) and prints one `DATA` line per category with count and paths
- `delete --list [scan file]`: deletes exactly the listed items, strips INFO markers (UTF-8 without byte order mark (BOM)); skips its own scan file and the runner files of its own call; those are removed by the final workflow step (FR-46)
- Guards: `scope_exists`, `protected_excluded` (no listed path inside a protected location), `archive_skipped`, `items_deleted` (every listed path absent afterwards), `markers_stripped` (marker count 0 in each listed INFO file)
- Category 6 matches only `__*.md` and legacy `STRUT_*.md` (not `STRUT_TEMPLATE.md`); single-`_` files (`_TASKS_*`, `_STRUT_*`) are never matched (Section 2.3)
- File mode and prime mode stay runbook steps (judgement-dominant, IPPSWFLW-DD-13)

**IPPSWFLW-FR-43: Prompt protocol script `skills/write-documents/prompt-protocol.py`**
- `start --session [folder] --working [folder] --strut [file] --step [ID] [--prior path ...] [--repo path ...]`: guards `session_anchor`, `step_open` (`FAIL: state='done'` when the step is already `[x]`: the prompt stops without repeating work), `prior_artifacts` (each `--prior` path exists and is non-empty); `DATA` lines for unresolved findings-card titles, the Fails card "Never again" lines, and changed paths per repo
- `end --strut [file] --step [ID] --tracking-file [PROGRESS.md] --paths [path ...] --message [text] [--repo path ...]`: marks the STRUT step `[x]`, appends one `PROGRESS.md` line, commits only `--paths`; guards `step_marked` (re-read from file), `progress_appended`, `commit_created` (commit file list = `--paths`; `OK. state='nothing_to_commit'` when `--paths` hold no change); other changed paths as `DATA: unrelated_changes`
- No push; the findings-card entry stays an agent edit (judgement)

### 4.8 Workflow-Specific Requirements

**IPPSWFLW-FR-44: `transcribe.md` script-backed**
- Skeleton per Section 8.5; modes: API keys file exists → Mode A (default, `--phase run`); no API keys file → Mode B (`prepare`, `Judgement:` page transcription per the transcription prompt file, `finish`, `/verify` on the output per FR-14); 2+ PDFs → Mode A per PDF, up to 4 runner calls in parallel, largest PDF first; web page input keeps its own runbook mode
- Removes: jump-and-return route, self-referential byte check, chunk count `/2`, conflicting long-document output rules, second Python interpreter

**IPPSWFLW-FR-45: `translate.md` script-backed**
- Steps: `prepare`; `Judgement:` review settings file (change a default only with evidence from the source); `Judgement:` translate each chunk per TR-IC-01 with the previous chunk tail as context; `check`; `Judgement:` candidates review and improvement cycle per TR-IC-02 to TR-IC-04; `check` again until all guards pass or the third failure; `/verify` on the translation (FR-14)
- `text_extracted` FAIL → named handoff to `/transcribe` (FR-20)
- The 8 open choices of today's Step 2 become defaults in the settings file

**IPPSWFLW-FR-46: `cleanup.md` normal mode script-backed**
- Steps: `scan`; show the `DATA` lines as preview; `Judgement:` Fails card carry-out; `delete`; one inline removal of what `delete` skipped (its scan file and runner files); report
- Category 6 text aligned with FR-42 and FR-51 (`_STRUT_[TOPIC].md` and `_TASKS_*` are deliverables)
- File mode and prime mode keep their runbook steps, rewritten per FR-08 and FR-07 only where they hold jump-and-return routes

**IPPSWFLW-FR-47: Runbook rewrites `render.md` and `prime.md`**
- `render.md`: template default stated, no open choice; Step 0 renumbered per WF-ST-07
- `prime.md`: Step 3 limited to `.md` files at the `[WORKSPACE_FOLDER]` root (today the pattern matches 1,159 files, `WFREASONING-IN01` Section 4.5)
- Score and TC recorded before and after; TC not higher than before

**IPPSWFLW-FR-48: Text fixes**
- `sync.md`: one confirmation guard: confirmation keyword in the request → diff, preview in chat, execute in the same turn; no keyword → diff, preview, stop
- `commit.md`: "run `git commit` ... as blocking" replaced by a reference to `agent-behavior.md` Terminal Hang Prevention (agent-neutral; `devin-cascade.md` requires `Blocking: false`)
- `transcribe.md` chunk count fixed if the text fix lands before FR-44
- `FAILS.md` `GLOB-FL-044`: marked as superseded by `PRECONFIRM-FL-0001` (its prevention rule contradicts the current `sync.md`)

**IPPSWFLW-FR-49: Mandatory Re-read reduced in 11 workflows**
- `conversation-start`, `conversation-update`, `drift-correct`, `drift-detect`, `fact-check`, `implement`, `improve`, `investigate`, `translate`, `verify`, `write-template`: each list keeps only files a main-path step of that workflow uses (FR-06)

**IPPSWFLW-FR-50: `/improve` and `/drift-detect` check score, tool calls and guards through `WORKFLOW_CHECKS.md`**
- The check items of FR-29 reference the procedure of WF-EX-02; `improve.md` context "Workflows" adds the `WORKFLOW_CHECKS.md` QI items to its Phase 1 reads (today: `WORKFLOW_RULES.md`, `WORKFLOW_TEMPLATE.md`), as FR-23 requires; no procedure text is copied into `improve.md`

**IPPSWFLW-FR-51: STRUT placement and gates** (PRDE-08)
- User-requested STRUT (`/write-strut`): `_STRUT_[TOPIC].md` in the working folder (deliverable); workflow-created STRUT: `_agentwork/__STRUT_[TOPIC].md`; `write-strut.md` Step 2 and `STRUT_TEMPLATE.md` state the same rule as `promptsystem-core.md`
- A phase transition whose deliverables are facts (files exist, tests green, guard lines `OK.`) passes on checkboxes plus guard lines; `/verify` runs after plan creation and at transitions after phases that produce judgement output
- "Only `/verify` workflow has authority to approve autonomous phase transitions" (`STRUT_TEMPLATE.md`) and "before every phase transition. Only `/verify` has authority ..." (`promptsystem-core.md` STRUT Execution) are replaced by this rule; the `promptsystem-core.md` sentence is rewritten in the same or fewer bytes

**IPPSWFLW-FR-52: Workspace wording for thin workflows** (WFTC-01)
- Workspace `NOTES.md` "Workflow-Skill Separation": "thin = few steps, main path complete in the workflow file; skills hold knowledge for judgement steps and failure branches"

### 4.9 Prompt Sequences (`PROMPTS_RULES.md`, `PROMPTS_GUIDES.md`, `PROMPTS_ROBUSTNESS_GUIDES.md`, `PROMPTS_TEMPLATE.md`, `write-prompts.md`)

**IPPSWFLW-FR-53: Standing constraints in card 00** (PRDE-01, changes PRMT-ST-02, PRMT-ST-05, PRMT-SC-03, PRMT-SC-08, PRMT-HS-01, PRMT-HS-04, PRMT-HS-11, PRMT-RB-08)
- Card 00 gets section "Standing constraints" with working folder rule, idempotency, hang safety, runtime check and agent tool limits
- Each implementation prompt keeps 2 inline lines: `Execute without asking for confirmation` (PRMT-EX-03) and `Standing constraints: __CARD_00-Rules.md section "Standing constraints"`; the Session Anchor paths (PRMT-SC-08) stay inline because they differ per prompt
- PRMT-ST-05 counts task items only; rule index line and verification text say so
- `PROMPTS_CHECKS.md` PRMT-QI-04, QI-06, QI-07 and QI-14 check the card 00 section and the reference line instead of per-prompt lines; new PRMT-QI-16 checks the fixed overhead of 4 tool calls or less (NFR-01)

**IPPSWFLW-FR-54: Exact calls for deterministic work** (PRDE-02, changes PRMT-CT-04)
- Exception in PRMT-CT-04: a deterministic step names the exact script call; CT-04 keeps applying to judgement work; the BAD example is replaced by one that micromanages judgement work

**IPPSWFLW-FR-55: Protocol calls in generated prompts** (PRDE-03, changes PRMT-RB-02, PRMT-RB-03, PRMT-RB-06, `PROMPTS_ROBUSTNESS_GUIDES.md` Section 3.7)
- The 7 start steps and 6 end steps are replaced by one `start` and one `end` call of `prompt-protocol.py` (FR-43) and the findings-card edit when a glitch occurred
- `/write-prompts` writes the `--prior` paths (prior-step artifacts) and `--paths` (this step's artifacts) into each prompt

**IPPSWFLW-FR-56: One filing rule** (PRDE-04, changes PRMT-RB-01, PRMT-RB-07)
- Card 00 holds: command failure or hang → Fails card; other glitch → findings card; prompt stopped → `PROBLEMS.md` entry naming the card entry. The 3 restatements become references to card 00

**IPPSWFLW-FR-57: Checkpoints split by kind** (PRDE-05, changes PRMT-SQ-04)
- The checkpoint interval counts implementation prompts with judgement output; `/verify` + `/fix` run only for those; deterministic prompts are checked by the `start` guards of the next prompt and the named tests; the final checkpoint per file stays

**IPPSWFLW-FR-58: Runtime-check line** (PRDE-06, changes PRMT-RB-08)
- New wording: read the "Never again" lines from the `start` output; on `OVERRUN`, `KILLED` or `ERROR` write a Fails entry at once; same failure twice → stop with a `PROBLEMS.md` entry

**IPPSWFLW-FR-59: Tool-call axis in the load assessment** (PRDE-07, changes PRMT-SC-05, PRMT-SC-07, `PROMPTS_GUIDES.md` Sections 1f and 1g)
- The assessment counts fixed overhead per prompt, calls per script run and reads of invoked workflows; a prompt whose fixed overhead exceeds its task calls is underloaded

**IPPSWFLW-FR-60: One rule source for prompt writers** (PRDE-09)
- Each rule stated once in `PROMPTS_RULES.md`; guides explain and reference by ID; the two review checklists (`PROMPTS_GUIDES.md` Section 13, `PROMPTS_ROBUSTNESS_GUIDES.md` Section 12) merge into `PROMPTS_GUIDES.md` Section 13 (IPPSWFLW-DD-10)

## 5. Non-Functional Requirements

**IPPSWFLW-NFR-01: Performance - tool-call targets**
- Script-backed main path: TC 2 or less plus log checks outside judgement steps (after the runner change)
- Runbook rewrite: TC not higher than before
- Implementation prompt fixed overhead: 4 calls or less
- Verification: count from one real run transcript per workflow, not from text

**IPPSWFLW-NFR-02: Performance - reasoning score targets**
- Script-backed main path: score 3 or less; runbook rewrite: score lower than before
- Verification: score recorded in the review output before and after each rewrite

**IPPSWFLW-NFR-03: Reliability - runner**
- Runner contract tests 14/14 and the terminal hang benchmark (HANGBENCH, `_Sessions/!TerminalHangBench/`) `runner` 27/27 with 0 surviving processes, before and after the change
- Old call form produces the same log lines and exit codes

**IPPSWFLW-NFR-04: Observability - machine-readable output**
- Every contract line starts with `MODE:`, `GUARD:`, `DATA:` or `RESULT:` and uses the logging-rule formats of Section 8.3; free text goes to stderr (Section 11)
- An agent can decide the next step from the echoed lines alone

**IPPSWFLW-NFR-05: Size - always-loaded rule files**
- `agent-behavior.md` and `promptsystem-core.md` do not grow; `agent-behavior.md` target 11,800 bytes or less
- Verification: byte size before and after recorded in the IMPL verification checklist

**IPPSWFLW-NFR-06: Localization - encoding**
- All scripts read and write UTF-8 without BOM; non-ASCII file names and content (umlauts, CJK) survive prepare, check, stitch and delete

## 6. Design Decisions

**IPPSWFLW-DD-01:** One GRUC type per workflow. Rationale: several types in one workflow waste tokens (content the workflow does not need), create overlap (two workflows reading the same type duplicate work) and invite gaming (visible CHECKS lead to superficial compliance). Applied in FR-23, FR-26.

**IPPSWFLW-DD-02:** No content replication from GRUC files. Rationale: copies drift silently when the source changes; a reference by ID always points to the current rule. Applied in FR-19, FR-24.

**IPPSWFLW-DD-03:** Mode Branching for different procedures, Context Branching for different object types. Rationale: the 2026-09-12 context branching mixed both: every context carried its own steps, even where only the rules differed, and the main path jumped into a context and back (2 points per jump, Section 8.1). Modes keep independent procedures linear; context entries keep one procedure for all object types and change only rules and checks (1 point per lookup). Applied in FR-08, FR-09.

**IPPSWFLW-DD-04:** Defaults instead of questions. Rationale: workflows are autonomous execution units; a question stops the run. A default with one exception condition and a stated interpretation keeps the user able to correct the choice. Applied in FR-09, FR-15, FR-22.

**IPPSWFLW-DD-05:** [CONFIRMED 2026-11-24, session decision `WFREASONING-DD-01`] Move deterministic work into scripts, keep thin linear workflows. Rationale: removes the cause instead of adding behavior rules (`PRECONFIRM-FL-0001` repeated as `PRECONFIRM-FL-0002`). Applied in FR-17, FR-39 to FR-46.

**IPPSWFLW-DD-06:** [CONFIRMED 2026-11-24, session decision `WFREASONING-DD-02`] Text-based reasoning score per step (0-3 points), scored at write and review time; script at 8+ points on the main path or any recurring 3-point step. Rationale: zero runtime cost, repeatable. Applied in FR-16, FR-50; extended by the net check (FR-17) and the tool-call count from `WFREASONING-IN02` Section 6.

**IPPSWFLW-DD-07:** The SPEC states what each rule, script and workflow must do; the exact replacement text per file is written in the IMPL plan `_IMPL_WFREASONING.md [WFREASONING-IP01]` (session folder). Rationale: SPEC-CT-02 (SPEC defines what, IMPL how); the implementation becomes copy work while the SPEC stays reviewable.

**IPPSWFLW-DD-08:** New and changed rules apply to new and rewritten workflows; untouched workflows are scored by `/improve` when next edited. Rationale: 62 workflows; a mass rewrite costs more than the reasoning it saves for rarely run workflows.

**IPPSWFLW-DD-09:** 19 proposals (WFDE, WFTC) map to 11 new rule IDs, 4 changed IDs (WF-ST-01, WF-ST-04, WF-BR-01, WF-BR-02) and one changed section. Rationale: MECT (Minimal Explicit Consistent Terminology) - related proposals (guard fact and failure action; script threshold, one call per phase and extend before adding) are one concept each; fewer IDs to check in `/verify`.

**IPPSWFLW-DD-10:** No new instruction files; new rules go into existing rule files; the two prompt review checklists merge into one existing section (`PROMPTS_GUIDES.md` Section 13); `PROMPTS_CHECKS.md` (PD and QI items for `/drift-detect` and `/improve`) exists and is aligned with FR-53, FR-55 and NFR-01, not extended by a checklist. Only the 3 new scripts and their test files are new files. Rationale: WFTC-04, fewer files to load and maintain.

**IPPSWFLW-DD-11:** Transcription extends `transcribe-image-to-markdown.py` with `--input-pdf` and `--phase` instead of a new `transcribe-pdf.py`. Rationale: WFTC-04; the script has a flag CLI, so new flags keep existing calls valid while subcommands would break them.

**IPPSWFLW-DD-12:** Script placement and language: `translation.py` and `prompt-protocol.py` in `skills/write-documents/` (owns `TRANSLATION_RULES.md` and the prompt rules), Python with the shared venv; `cleanup.ps1` in `skills/promptsystem/` (owns the agent-folder affix semantics), PowerShell 7 because today's scan patterns are PowerShell and the runner already requires Windows. Rationale: domain ownership; one language per script family.

**IPPSWFLW-DD-13:** `cleanup.md` file mode and prime mode stay runbook steps. Rationale: their core is judgement (Judgment Rule for artifacts, entry classification) and they run rarely (`WFREASONING-IN02` Section 12).

**IPPSWFLW-DD-14:** The guard contract gets a `DATA` line type; unrelated repo changes are `DATA`, not `GUARD`. Rationale: a guard must be able to fail with a fixed action; facts that only feed a judgement step (findings titles, "Never again" lines, changed paths of parallel sessions) are not checks.

**IPPSWFLW-DD-15:** The runner echoes contract lines after the end line, capped at 200 lines. Rationale: removes the `_out.txt` read per run (c from 3 to 1); the cap keeps a misbehaving script from flooding the context.

**IPPSWFLW-DD-16:** `OVERRUN` only reports. Rationale: `PRMTHANGFIX-FL-0001` - elapsed time never proves a hang; the flag replaces the agent's arithmetic, not its hang verdict.

**IPPSWFLW-DD-17:** `prompt-protocol.py end` commits only `--paths` and never pushes. Rationale: parallel sessions work in the same repos; push policy is workspace-specific and stays with `/commit`.

**IPPSWFLW-DD-18:** Order: runner, rule texts, prompt protocol, workflow rewrites (transcribe first as calibration, then translate, cleanup). Rationale: every script call goes through the runner; transcription has the smallest scope and the clearest guards.

**IPPSWFLW-DD-19:** The "before" values of the net check come from one real run per scripted workflow before its rewrite; text-counted values are used only when no run is possible, labeled `[ASSUMED]`. Rationale: today's TC values are counted from text only (`WFREASONING-IN02` Section 6.3); a net check on two estimates proves nothing.

## 7. Implementation Guarantees

**IPPSWFLW-IG-01:** A runner call without script arguments and `-LogFolder` writes the same files, log lines and exit codes as today; the additions are the `START` stdout line and the echo (both absent from the log file) and the ` OVERRUN` suffix of the end line (log and stdout, FR-37).

**IPPSWFLW-IG-02:** Every guard that compares a count, size or state takes its expected value from a different source than the measured value; existence guards (`input_found`, `scope_exists`, `session_anchor`) check the filesystem directly. Examples: PDF page count vs JPG count; page files on disk vs written output; scan list vs filesystem after delete; STRUT file re-read vs requested step. A check without an independent source is not emitted as a guard.

**IPPSWFLW-IG-03:** Scripts are idempotent and resumable: a re-run skips units whose output exists and passes its guard; a re-run after `FAIL` continues where the failed unit is.

**IPPSWFLW-IG-04:** No hidden decisions: every branch a script takes is printed as a `MODE` line before the guards of that branch.

**IPPSWFLW-IG-05:** Files that a later step reads (page `.md` files, chunk files, settings file, scan list) are never placed in a `.tmp_` folder or file; they live in `_agentwork/[workflow]_[name]/` of the working folder. `.tmp_` holds only rebuildable content (JPG pages).

**IPPSWFLW-IG-06:** Intermediate files are deleted only after all guards of the phase pass; on `FAIL` they stay for the next run.

**IPPSWFLW-IG-07:** `cleanup.ps1 delete` removes only paths listed in the scan file and never a path inside a protected location or an `_archive*` folder.

**IPPSWFLW-IG-08:** `prompt-protocol.py end` stages and commits only the `--paths` given; it never stages all changes.

**IPPSWFLW-IG-09:** Existing `transcribe-image-to-markdown.py` flags keep their behavior; calls without `--input-pdf` produce the same output as before.

**IPPSWFLW-IG-10:** Rule, skill and workflow texts use generic examples only (Pre-Write Privacy Gate).

## 8. Key Mechanisms

### 8.1 Reasoning Score

Procedure: 1) name the main path; 2) list every step on it in execution order, including steps reached by jumps; 3) mark judgement steps (0 points); 4) score each other step with the highest matching value; 5) sum, note recurring 3-point steps; 6) apply the threshold, record in the review output.

Points:
- **0** - literal command or action, every parameter sourced. Example: `Run render.py --list-templates`
- **1** - placeholder filled from a named source, or the Context Branching entry selected by its Detect line. Example: `[SESSION_FOLDER]` from `NOTES.md`
- **2** - something unstated must be derived: undefined placeholder, jump-and-return route, unstated parameter precedence, two conflicting instructions, open choice without default
- **3** - the agent produces code or interprets a prose guard on every run; a missing guard the main path needs also scores 3

Threshold: 0-3 none; 4-7 runbook; 8+ or a recurring 3-point step → script candidate, net check decides. Calibration values from 7 scored workflows (`WFREASONING-IN01` Section 4.6) plus `cleanup` (Section 2.3); re-check after the first 5 rewrites [ASSUMED].

### 8.2 Tool-Call Count

`TC = R + c x C + E + L` on the main path outside judgement steps:
- **R** - file reads, one per started 800 lines
- **C** - runner calls; c = 3 today (wrapper, start, output read), c = 1 after FR-34 to FR-36
- **E** - file writes and edits
- **L** - log checks while a long command runs

Net check: `score_after < score_before` and `TC_after <= TC_before`, before values per IPPSWFLW-DD-19.

### 8.3 Guard Contract

- **Invocation**: through the runner with `-LogFolder [working folder]/_agentwork` and the script arguments after the runner parameters (FR-34); `-Expected` from the runtime per unit documented in `--help`
- **Output** (stdout, UTF-8, one line each, first token fixed):
  - `MODE: [name] (reason='[fact]')`
  - `GUARD: [name] OK.` or `GUARD: [name] OK. [key=value, ...]`; `GUARD: [name] FAIL: [key=value, ...]` (status keywords of LOG-SC-05)
  - `DATA: [name] [key=value, ...]`
  - `RESULT: PASSED (output='[path]')`, `RESULT: PASSED WITH WARNINGS (...)` or `RESULT: FAILED (guards_failed=[N])` as last line (LOG-SC-07); `output` only when a deliverable exists
  - Properties: `key=value` separated by `, `; numbers unquoted, strings, names and paths in single quotes with an inner `'` doubled (LOG-GN-02, LOG-GN-06); a missing value is `'[UNKNOWN]'` (LOG-GN-07)
  - No timestamps (LOG-SC-01); progress text to stderr (FR-39)
- **Exit codes**: 0 all guards pass; 1 a guard failed, deliverable incomplete, intermediates kept; 2 setup or argument error before the first guard; an argument error prints the usage line on stderr
- **Behavior**: IPPSWFLW-IG-02 to IG-06
- **Tests**: one failing fixture per guard, one passing end-to-end fixture per phase

### 8.4 Runner Call (AFTER)

```
runner -Script [skill script] -Expected [s] -Topic [T] -LogFolder [W]/_agentwork a b c
├─> stdout: START: log='[W]/_agentwork/.tmp_[name]_[HHmmss]_log.txt', stop='[...]_stop.txt'
├─> child: venv python -u [script] a b c  |  pwsh -File [script] a b c
├─> log: START, ALIVE every 30 s, end line (unchanged format, plus OVERRUN)
└─> stdout after exit: end line, then MODE: / GUARD: / DATA: / RESULT: lines (max 200)
```

### 8.5 Script-Backed Workflow Skeleton

Section order per Section 4.1. Script-backed specifics: each mode section holds the script calls, the `Judgement:` steps and the line "read `GUARD` lines; any FAIL → On Guard Failure"; `On Guard Failure` has one line per guard with an action from the closed set plus the exit code 2 line (FR-13, FR-18); `Report` lists deliverables, guard summary and next step. Runbook workflows use the same sections without script calls and without On Guard Failure; each guard is one written condition with its action.

## 9. Action Flow

### 9.1 `/transcribe [PDF]`, Mode A

```
Agent reads transcribe.md (1 read)
├─> Modes: API keys file exists → Mode A
├─> runner -Script transcribe-image-to-markdown.py ... -LogFolder [W]/_agentwork --input-pdf [PDF] --phase run ... (1 call)
│   └─> script: MODE → GUARD input_found → pages_converted → pages_transcribed → quality_scored → stitch_complete → temp_removed → RESULT
├─> long run: command_status / log read per ALIVE check (L)
├─> all guards OK → Report
├─> any FAIL → On Guard Failure line for that guard
│   ├─> retry once: same call again (script resumes, IG-03)
│   └─> second FAIL: stop and report
└─> exit 2 → run --help once, correct arguments, retry once; second exit 2: stop and report
```

### 9.2 Implementation Prompt

```
Prompt starts
├─> runner -Script prompt-protocol.py ... start --step [ID] --prior [paths] ... (1 call)
│   └─> GUARD session_anchor, step_open, prior_artifacts; DATA findings, never_again, repo_changes
├─> any FAIL → stop with PROBLEMS.md entry (card 00 filing rule)
├─> task work (judgement, task items only)
├─> glitch occurred → findings-card edit (0-1 call)
└─> runner -Script prompt-protocol.py ... end --step [ID] --paths [paths] --message [text] (1 call)
    └─> GUARD step_marked, progress_appended, commit_created; DATA unrelated_changes
```

## 10. Data Structures

**Script output, transcription `run` with one failed guard:**
```
MODE: script (reason='keys_found')
GUARD: input_found OK. path='report.pdf'
GUARD: pages_converted OK. expected=12, actual=12
GUARD: pages_transcribed FAIL: expected=12, actual=11, missing='page_007'
RESULT: FAILED (guards_failed=1)
```

**Runner stdout after the change (same run):**
```
START: log='[W]/_agentwork/.tmp_transcribe-image-to-markdown_141502_log.txt', stop='[W]/_agentwork/.tmp_transcribe-image-to-markdown_141502_stop.txt'
DONE exit=1 elapsed=184.2s log=[W]/_agentwork/.tmp_transcribe-image-to-markdown_141502_log.txt
MODE: script (reason='keys_found')
GUARD: input_found OK. path='report.pdf'
GUARD: pages_converted OK. expected=12, actual=12
GUARD: pages_transcribed FAIL: expected=12, actual=11, missing='page_007'
RESULT: FAILED (guards_failed=1)
```

**Runner end line with overrun (log and stdout):**
```
2026-01-15 14:30:23 DONE exit=0 elapsed=95.4s expected=20s OVERRUN
```

**Prompt protocol `start` output:**
```
GUARD: session_anchor OK. session='[S]', working='[S]/T01_Example'
GUARD: step_open OK. step='P2-S1', state='open'
GUARD: prior_artifacts OK. expected=2, actual=2
DATA: findings unresolved=1, titles='Parser drops empty lines'
DATA: never_again lines=2
DATA: repo_changes repo='[R]', changed=0
RESULT: PASSED
```

**Translation `check` with candidates:**
```
MODE: input (reason='md')
GUARD: stitched OK. chunks=4, output='guide_DE.md'
GUARD: native_characters FAIL: candidates=3, file='[W]/_agentwork/translate_guide/candidates_native.txt'
GUARD: structure_counts OK. headings=18/18, code_fences=6/6
RESULT: FAILED (guards_failed=1, output='guide_DE.md')
```

## 11. Logging Requirements

**Applicable logging types** (@skills:coding-conventions):
- [x] General (GN) - `LOGGING-RULES.md` - stderr progress of the 4 workflow scripts and the new runner stdout lines (`START:`, echo warning)
- [x] Script-Level (SC) - `LOGGING-RULES-SCRIPT-LEVEL.md` - contract lines (LOG-SC-01, LOG-SC-05, LOG-SC-06, LOG-SC-07) and every test script (LOG-SC-01 to LOG-SC-07)
- [ ] User-Facing (UF) - not applicable: the reader is the agent; the user sees only the agent's report
- [ ] App-Level (AP) - not applicable: no service

**Exception - runner protocol lines:** the runner log file (`START expected=...`, `ALIVE ...`, end line) and the stdout end line `DONE|KILLED|ERROR exit=[N] elapsed=[N]s log=[path]` keep the format of `AGENTTERMINAL-SP01`: timestamps in the log file, `DONE` as status token, `elapsed=[N]s`. Reason: IG-01 backward compatibility; `agent-behavior.md`, prompt cards and HANGBENCH parse these tokens. Only the ` OVERRUN` suffix is added (FR-37). Second exception: usage and argument-error lines printed by Python `argparse` on exit 2 keep the standard-library format, because FR-18 relies on them as the documented usage line

**Rule mapping:**
- LOG-SC-01 - no timestamps in contract lines, stderr progress and test output
- LOG-SC-02 - each test script wraps its output in a 100-character `START:` / `END:` header and footer; one `===== Phase N: Name =====` header per test category
- LOG-SC-03 - each test line carries its TEST plan ID: `[ x / n ] TC-NN: [description]...`
- LOG-SC-04 - tests mark expected-vs-actual comparisons with `[equal]` / `[different]` and assertions with `[ok]` / `[fail]`
- LOG-SC-05 - status keywords `OK.`, `FAIL:`, `PARTIAL FAIL:`, `WARNING:`, `EXPECTED FAIL:`, `SKIP:` in tests and guard lines
- LOG-SC-06 - a `GUARD: ... FAIL:` line names expected and actual values and the failing units (pages, paths, steps)
- LOG-SC-07 - tests end with `OK: [N], FAIL: [N]` and `RESULT: PASSED|FAILED`; workflow scripts end stdout with `RESULT:`

**Script-level logging:**
- **Audience**: the executing agent (stdout contract lines), the developer debugging a failed run (stderr, log file)
- **Goal**: decide the next step from stdout alone; find the failing unit and cause from stderr and the log without re-running
- **Key operations**: each guard, each phase start and end, each skipped unit on resume, each deletion

**Expected stderr for a transcription run (Announce > Track > Report):**
```
Transcribing 12 pages of 'report.pdf' with 48 workers (timeout 120 secs per model call)...
  [ 1 / 12 ] Transcribing 'page_001.jpg' -> 'page_001.md'...
  [ 1 / 12 ] OK.
  [ 7 / 12 ] Transcribing 'page_007.jpg' -> 'page_007.md'...
  [ 7 / 12 ] ERROR: Judge score below minimum after 2 refinements -> score=0.41, min_score=0.70
  [ 8 / 12 ] SKIP: 'page_008.md' exists.
  PARTIAL FAIL: 11 of 12 pages transcribed in 3 mins 4 secs.
```

Values in the example (48 workers, 120 secs) are illustrative; the script prints its own constants.

**Expected test output (LOG-SC-02 to LOG-SC-07):**
```
================================== START: TRANSCRIBE PHASES TESTS ==================================
Verifying guards, resume and backward compatibility of 'transcribe-image-to-markdown.py' with stubbed model calls.

===== Phase 1: Run phase =====

[ 1 / 14 ] TC-17: Running phase 'run' on 'pdf_text_3p.pdf'...
  [ok] 6 guards reported OK
  [equal] Page markers  expected=3  actual=3
  OK.
[ 2 / 14 ] TC-22: Truncating the stitched output...
  [different] Guard 'stitch_complete'  expected='FAIL'  actual='OK'
  FAIL: Guard 'stitch_complete' did not detect the truncated output.

14 tests: 13 passed, 1 failed. Duration: 12.4 secs.
OK: 13, FAIL: 1
RESULT: FAILED
=================================== END: TRANSCRIBE PHASES TESTS ===================================
```

## 12. Technical Constraints

- The runner uses processkit (Windows Job Object); script-backed workflows inherit this Windows dependency, which every runner call has today
- Cascade drops tool calls with arguments above about 6,000 characters; contract output above 200 lines is truncated by the runner (FR-36), never pasted into a tool argument
- Cascade can report a running command as done (`devin-cascade.md` Terminal Limits): the tool status never counts; the runner's own end line in the tool output counts, because the runner prints it only after the child exits. No end line in the output: read the log as today
- `grep_search` can return false empty results; residual sweeps in verification use ripgrep or `read_file`
- PDF page count and text extraction use Poppler at `[WORKSPACE_FOLDER]/../.tools/poppler/Library/bin/`; a missing Poppler is a setup error (exit 2)
- Python scripts run with the shared venv at `[WORKSPACE_FOLDER]/../.tools/llm-venv/`; no new dependencies beyond the packages the existing transcription and pdf-tools scripts use
- Downstream repos receive the changes through `/sync`; `.claude/` through `_PROMPTS_UpdateClaude.md`
- Rule files read by Cascade are cut after about 12,000 bytes (workspace `NOTES.md` MUST-NOT-FORGET)

## 13. Acceptance Criteria

### 13.1 Validation Procedure

1. Classify the workflow: `script-backed`, `runbook` or `judgement-dominant` (Section 3, Workflow Class)
2. Name its main path
3. Check AC-01 to AC-07 for every workflow; AC-08 for script-backed workflows; AC-09 when validating `@skills:write-documents` itself
4. Compute score and tool-call count (Sections 8.1, 8.2); compare the treatment with FR-16
5. Record each failed item as one finding with its AC and FR ID. Untouched workflows: findings are improvement candidates for `/improve`, not release blockers (DD-08)

### 13.2 Criteria

**IPPSWFLW-AC-01: Header and frame**
- [ ] Frontmatter with `description` (FR-01)
- [ ] Goal and Why after the title (FR-02); one Scope line (FR-03)
- [ ] Trigger patterns, each mapped to a mode or the default (FR-04)
- [ ] MUST-NOT-FORGET: 3-10 items, each pointing to its step (FR-05)

**IPPSWFLW-AC-02: Inputs and modes**
- [ ] Mandatory Re-read lists only main-path file inputs, or is absent (FR-06)
- [ ] Every placeholder in Parameters with source and default; precedence stated once (FR-07)
- [ ] Mode Branching: `Modes` maps input facts to independent procedures with one default, or the workflow has `## Steps`; no "jump to" or "return here" (FR-08)
- [ ] Context Branching: each `# CONTEXT-SPECIFIC` entry has Detect, Read, Check and no steps; Detect lines in fixed order, first match wins; default context `Other` (FR-08, FR-09)
- [ ] Every fallback is `Default: [X]` with at most one exception; no question to the user (FR-09)

**IPPSWFLW-AC-03: Steps**
- [ ] Steps numbered from 1, no gaps, numeric sub-numbering, actionable (FR-10)
- [ ] Model work starts with `Judgement:` and names input, output, instruction file (FR-11)
- [ ] Gate checks: checkbox items plus `Pass: | Fail:` line (FR-12)
- [ ] Each rule stated once (FR-19); tracking files edited once per run (FR-21)

**IPPSWFLW-AC-04: Guards, verification, report**
- [ ] Each guard names measured value, expected value with source, and one action from the closed set (FR-13)
- [ ] Script-backed: On Guard Failure lists every guard plus the exit-code-2 line with the `--help` retry; runbook: each written guard states its action inline (FR-13, FR-18)
- [ ] `/verify` and a Quality Gate only for judgement output; no `/verify` for fact-only output or in quality workflows (FR-14)
- [ ] Report: deliverables, guard summary, next step, output format shown inline (FR-15)

**IPPSWFLW-AC-05: Efficiency**
- [ ] Main path named as default mode; score and tool-call count computed and recorded in the review output (FR-16)
- [ ] Treatment matches the score; a script exists only where the net check passed (FR-17)
- [ ] Main path reads only the workflow file; commands are exact; `--help` only on the error branch (FR-18)
- [ ] Input that belongs to another workflow is a named handoff (FR-20)

**IPPSWFLW-AC-06: Autonomy**
- [ ] Confirmation only before losing content for good or sending external messages (FR-22)
- [ ] Ambiguity resolved by default plus one stated interpretation (FR-09, FR-15)

**IPPSWFLW-AC-07: GRUC and references**
- [ ] One GRUC type consumed (FR-23); no GRUC content copied (FR-24); no `*_CHECKS.md` in execution steps (FR-26)
- [ ] Workflow references as `/name` (FR-31); skill references as `@skills:` (FR-32)
- [ ] Standard placeholders, no hardcoded paths; acronyms written out on first use (FR-33)

**IPPSWFLW-AC-08: Script-backed workflows**
- [ ] Script output, exit codes and tests follow the guard contract (Section 8.3, FR-39)
- [ ] One script call per phase (FR-17); runner call with `-LogFolder` and trailing script arguments; no reserved flag name (FR-34, FR-35)
- [ ] Every guard has an independent expected value (IG-02)
- [ ] Contract lines, stderr progress and test output follow Section 11 (FR-39, NFR-04)

**IPPSWFLW-AC-09: Workflow creation files**
- [ ] `WORKFLOW_RULES.md`, `WORKFLOW_GUIDES.md`, `WORKFLOW_CHECKS.md`, `WORKFLOW_TEMPLATE.md` exist and match FR-27 to FR-30

## 14. Implementation Verification Checklist

Rules and texts:
- [ ] `WORKFLOW_RULES.md` rule index lists WF-EX-02 to WF-EX-07, WF-ST-08 to WF-ST-10, WF-CT-10, WF-BR-05; changed WF-ST-01, WF-ST-04, WF-BR-01, WF-BR-02; each new rule has a BAD/GOOD pair with generic values (FR-06 to FR-22, FR-27)
- [ ] Residual sweep with ripgrep returns 0 hits in `[PROMPTSYSTEM_FOLDER]`: "Ask user for clarification", "Ask user for guidance", "Fallback or ask user", "Only `/verify` workflow has authority", "Only `/verify` has authority" (FR-09, FR-51)
- [ ] `PROMPTS_RULES.md` index and bodies of PRMT-ST-02, ST-05, CT-04, SQ-04, SC-03, SC-05, SC-07, SC-08, HS-01, HS-04, HS-11, RB-01, RB-02, RB-03, RB-06, RB-07, RB-08 match FR-53 to FR-60; one review checklist left (FR-60)
- [ ] `write-strut.md`, `STRUT_TEMPLATE.md`, `promptsystem-core.md`, `cleanup.md` Category 6 state one STRUT placement rule (FR-46, FR-51)
- [ ] Byte sizes before and after: `agent-behavior.md` not above 12,296 (target 11,800), `promptsystem-core.md` not above 11,763 (NFR-05)
- [ ] File count of `skills/write-documents/` grows only by the 2 scripts and their tests (DD-10)
- [ ] `WORKFLOW_TEMPLATE.md`, `WORKFLOW_GUIDES.md`, `WORKFLOW_CHECKS.md` follow FR-28 to FR-30; `improve.md` Phase 1 reads include the `WORKFLOW_CHECKS.md` QI items (FR-50)
- [ ] `WORKFLOW_RULES.md` Autonomous Execution and `WORKFLOW_GUIDES.md` Section 7.1 state the FR-22 confirmation rule with the rebuildable-name exception
- [ ] `WORKFLOW_CHECKS.md` and `WORKFLOW_GUIDES.md` cite FR IDs of this SPEC version (FR-29); residual sweep finds no FR ID of the 2026-09-12 numbering

Runner:
- [ ] Old call form: contract tests 14/14, HANGBENCH `runner` 27/27, 0 surviving processes (IG-01, NFR-03)
- [ ] Script arguments with spaces, quotes and trailing backslash reach `.py` and `.ps1` fixtures unchanged; a reserved flag name fails with the binding error (FR-34)
- [ ] `-LogFolder`: files land there; 2 calls in the same second get distinct names (FR-35)
- [ ] `START:` line, echo, 200-line cap with the `Echo truncated` warning, no echo for scripts without contract lines (FR-36)
- [ ] `OVERRUN` present only above both 3x expected and expected + 30 s, absent with `-Expected 0` (FR-37)

Scripts (each):
- [ ] One failing fixture per guard and one passing end-to-end fixture per phase (FR-39)
- [ ] Exit codes 0, 1, 2 reachable by fixtures; `RESULT` is the last stdout line; progress text only on stderr (Section 8.3)
- [ ] Re-run after a FAIL resumes; re-run after PASS changes nothing (IG-03)
- [ ] Non-ASCII file names and content survive (NFR-06)
- [ ] `transcribe-image-to-markdown.py` without `--input-pdf`: `--help` text of existing flags, output paths and exit codes unchanged, checked with a fixture image and a stubbed model call (model output is not deterministic) (IG-09)
- [ ] `cleanup.ps1 delete` never removes an unlisted, protected or `_archive*` path (IG-07)
- [ ] `prompt-protocol.py end` commit contains exactly `--paths` (IG-08)
- [ ] Unknown flag → exit 2 with a usage line on stderr; the error branch (`--help`, corrected retry) succeeds in a fixture (FR-18)
- [ ] `quality_scored` FAIL fixture with a stubbed judge score below `--min-score` (FR-40)
- [ ] Contract lines match Section 8.3 (colon after the first token, `OK.` / `FAIL:`, `RESULT: PASSED|FAILED`, quoted strings); stderr follows LOG-GN (Announce > Track > Report, last line with a status keyword, announce before every blocking call with a finite timeout); test output follows LOG-SC-01 to LOG-SC-07 with 100-character headers (Section 11)

Workflows and measurement:
- [ ] `transcribe.md`, `translate.md`, `cleanup.md` follow Section 8.5; `render.md`, `prime.md` follow FR-47; text fixes of FR-48 applied; 11 Mandatory Re-read lists reduced (FR-49)
- [ ] Before values measured per DD-19; score and TC before and after recorded per workflow; net check result per script (FR-17, NFR-01, NFR-02)
- [ ] `/transcribe` Mode B and `/translate` end with `/verify`; `/cleanup` normal mode has no `/verify` step (FR-14)

## 15. Document History

**[2026-11-24 15:44]**
- Changed (`/verify` against `LOGGING-RULES.md`, `LOGGING-RULES-SCRIPT-LEVEL.md`): contract lines `MODE:`, `GUARD: [name] OK.|FAIL:`, `DATA:`, `RESULT: PASSED|FAILED (...)` with quoted string properties (Section 8.3, 10, FR-41, FR-43, NFR-04); runner `START:` line and `Echo truncated` warning (FR-36, 8.4); FR-39 stderr logging duties and announce-before-blocking; Section 11 rule mapping, runner protocol exception, rule-conformant stderr and test output examples; AC-08 and Section 14 logging items
- Backup of the version before these changes: `specs/_SPEC_IPPS_WORKFLOWS_v03.md`

**[2026-11-24 15:19]**
- Changed (IMPL and TEST planning, probe-proven): FR-34 script arguments follow the runner parameters without a `-Arguments` keyword, reserved flag names; FR-43 `--expect` renamed `--prior`, `--progress` renamed `--tracking-file`; FR-38 steps 2, 3, 5-8; Sections 1, 8.3, 8.4, 9.1, 9.2, AC-08, Section 14 call forms
- Fixed: IG-01 names the ` OVERRUN` suffix; DD-09, FR-27, Section 4.2 count 4 changed rule IDs (WF-BR-01 added); DD-10 and target files name the existing `PROMPTS_CHECKS.md`; DD-07 names `WFREASONING-IP01`; Section 2.4 measured byte sizes; 4 history times were later than the last save at 15:04 and are re-timed in order (14:58, 15:00, 15:02, 15:04) [ASSUMED]
- Backup of the version before these changes: `specs/_SPEC_IPPS_WORKFLOWS_v02.md`

**[2026-11-24 15:04]**
- Changed: two branching types defined and required: Mode Branching (different procedures, independent) and Context Branching (different object types, same procedure, different object or rules); domain objects, FR-08, FR-09, Section 4.1 anatomy, Section 8.1 (context lookup 1 point), DD-03, AC-02, FR-28 to FR-30, Summary, Solution

**[2026-11-24 15:02]**
- Changed: Goal, Problem and Solution state the goal (robust, effective, deterministic workflows that require less reasoning); the former problem text became evidence per goal

**[2026-11-24 15:00]**
- Fixed (`/verify`): acronyms GRUC, MECT, CJK, BOM written out; Summary moved into Section 1 (TOC follows header and MUST-NOT-FORGET); session step references removed from Sections 2.3, 2.4, NFR-01, DD-07; Section 8.5 aligned with Section 4.1 order; On Guard Failure required for script-backed workflows only (anatomy, AC-04)
- Changed (`/critique`, `/reconcile`): FR-16 main path named as default mode, score recorded in review output, not in the workflow file; FR-08 shared 5+ step sequence moves into a script only in script-backed workflows; FR-13 retry and 3-run failure counting; FR-14 quality workflows exempt from `/verify` on their own findings; Scope states that this SPEC applies where `WORKFLOW_RULES.md` lags

**[2026-11-24 14:58]**
- Changed: replaced the 2026-09-12 standard with the session SPEC `WFREASONING-SP01` (renamed to this file); Doc ID `IPPSWFLW-SP01` kept; all item IDs renumbered (session FR-01 to FR-42 now FR-06 to FR-22 and FR-34 to FR-60; session DD-01 to DD-15 now DD-05 to DD-19); the history entries below dated 2026-11-24 use the new numbers
- Added: Summary, domain objects Workflow, Workflow Class, Mode; Section 4.1 anatomy; FR-01 to FR-05, FR-10, FR-12, FR-23 to FR-33 and DD-01 to DD-04 carried over from the 2026-09-12 version; Quality Gate and output format bullets in FR-14, FR-15; Section 13 Acceptance Criteria with validation procedure
- Removed: 2026-09-12 FR-04, FR-06, FR-09, FR-11, FR-12, FR-26, FR-27, superseded by FR-06, FR-08, FR-14, FR-08, FR-09, FR-22, FR-13
- 2026-09-12 to new IDs: FR-01→FR-01, FR-02→FR-02, FR-03→FR-05, FR-04→FR-06, FR-05/FR-06/FR-11→FR-08, FR-07→FR-10, FR-08/FR-09→FR-14, FR-10→FR-03, FR-12→FR-09, FR-13→FR-12, FR-14→FR-04, FR-15→FR-23, FR-16→FR-24, FR-17→FR-25, FR-18→FR-26, FR-19→FR-27, FR-20→FR-28, FR-21→FR-29, FR-22→FR-30, FR-23→FR-31, FR-24→FR-32, FR-25→FR-33, FR-26→FR-22, FR-27→FR-13, FR-28→FR-15; AC-01 to AC-06 → AC-01 to AC-09
- Backup of the 2026-09-12 version: `specs/_SPEC_IPPS_WORKFLOWS_v01.md`

**[2026-11-24 14:55]**
- Changed: FR-14 verification by kind of output (judgement output always `/verify`, judge-scored output via `quality_scored`); FR-22 confirmation tied to content lost for good, rebuildable and scaffolding names exempt; FR-13, FR-18, Section 8.3, 9.1: exit 2 → `--help` once, corrected retry; FR-40 guard `quality_scored`; FR-44, FR-45 end with `/verify`; FR-50 routed through `WORKFLOW_CHECKS.md`
- Added: FR-28 to FR-30 workflow creation files (`WORKFLOW_TEMPLATE.md`, `WORKFLOW_GUIDES.md`, `WORKFLOW_CHECKS.md`); checklist items

**[2026-11-24 14:40]**
- Changed: `/verify` fixes: corner cases for `step_open` (done step), `commit_created` (nothing to commit), cleanup self-files; IG-02 scope (existence guards); `render.md` Step 0, `prime.md` Step 3 wording; `commit.md` fix agent-neutral; PRMT-RB-02, PRMT-HS-04 added to FR-53 and FR-55; IG-09 check testable without deterministic model output
- Added: Implementation Verification Checklist (now Section 14)

**[2026-11-24 14:15]**
- Initial session specification `WFREASONING-SP01` created from `WFREASONING-IN02` Sections 3-8 and STRUT step P1-S4 result

**[2026-09-12 14:40]**
- Changed: FR-15 updated to reflect `/verify` consumes RULES and TEMPLATE per GRUC-IG-01
- Changed: AC-02 updated for `/verify` + TEMPLATE exception

**[2026-09-12 14:30]**
- Added: Section 5 (GRUC Files for Workflow Creation) with FR-19 through FR-22 for WORKFLOW_RULES/GUIDES/CHECKS/TEMPLATE
- Added: AC-03 (GRUC Files for Workflow Creation Exist)
- Fixed: FR-15, FR-16, FR-18 now reference GRUC standard by ID instead of re-defining (SOCAS-CR-03)
- Fixed: AC-01 grouped into 3 clusters (APAPL-ST-07 compliance)
- Fixed: FR numbering updated to reflect new section 5

**[2026-09-12 14:10]**
- Initial specification created
