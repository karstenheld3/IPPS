# SPEC: LLM Tools - Skill Architecture and Model Data Lifecycle

**Doc ID**: LLMTOOLS-SP01
**Feature**: llm-tools-skill
**Goal**: Specify how the parts of `@skills:llm-tools` work together: shared layer, the 3 features, the model data files, the model data update process in `[WORKSPACE_FOLDER]/_Sessions/!ModelRegistryUpdate/`, distribution, and the consumers outside the skill
**Timeline**: Created 2026-12-05, Updated 1 time (2026-12-05)
**Target folders**:
- `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/` (skill)
- `[WORKSPACE_FOLDER]/_Sessions/!ModelRegistryUpdate/` (model data update process, permanent session)

**Depends on:**
- `_SPEC_IPPS_LLM_TOOLS_SKILL_EVALUATION.md [LLMEV-SP01]` for `call-llm.py`, `call-llm-batch.py`, the evaluation pipeline, and the field lists of the 3 model JSONs
- `_SPEC_IPPS_LLM_TOOLS_SKILL_TRANSCRIPTION.md [LLMTR-SP01]` for image and audio transcription
- `_Sessions/!ModelRegistryUpdate/T02_MDLINVNTRY_ReliableModelInventory_2026-10-28/_SPEC_MDLRGUP-MDLINVNTRY-01_GenerationLadder.md [MDLRGUP-MDLINVNTRY-SP01]` for the generation ladder, Items, inventory layout, and update gates
- `_Sessions/!ModelRegistryUpdate/SOPS.md` (Standard Operating Procedures) for the 5 update scenarios (full, provider, price, removal, discontinuation)
- `SOPS.md` (workspace root) Standard Operating Procedure (SOP) 5 "Model Registry JSON Files Updated"

**Does not depend on:**
- `[PROMPTSYSTEM_FOLDER]/skills/devin-auto-model-switcher/windsurf-model-registry.json` (IDE credit multipliers, not API model data)

## MUST-NOT-FORGET

- The 3 model JSONs and `MODEL_INVENTORY.md` exist once, in the `llm-tools/` root of [PROMPTSYSTEM_FOLDER]; every other copy is a distribution target, never edited directly
- Every script that reads model JSONs resolves them from the `llm-tools/` root; feature subfolders never hold copies
- Model data changes follow `_Sessions/!ModelRegistryUpdate/SOPS.md`; `MODEL_INVENTORY.md` Section 3.1 is generated, hand edits are overwritten
- Every scripted write of `model-registry.json` or `model-pricing.json` is followed by its formatter script; never `json.dump(indent=N)` or `ConvertTo-Json`
- `generation` is append-only: written once by `layer-generation-ladder.py`, only `generation_estimated: true` may change to measured
- The registry is committed before a gated update run (Gate 9.4 compares against git HEAD)
- Distribution order: 1) [PROMPTSYSTEM_FOLDER] → 2) [AGENT_FOLDER] and `.claude` → 3) [LINKED_REPOS] via `sync.ps1`
- Features do not import each other; they share files (model JSONs, prompts) and conventions (keys file, venv, effort vocabulary) only
- This spec owns cross-feature contracts; feature behavior stays in the feature specs

## Table of Contents

1. [Scenario](#1-scenario)
2. [Context](#2-context)
3. [Domain Objects](#3-domain-objects)
4. [Functional Requirements](#4-functional-requirements)
5. [Design Decisions](#5-design-decisions)
6. [Implementation Guarantees](#6-implementation-guarantees)
7. [Key Mechanisms](#7-key-mechanisms)
8. [Data Structures](#8-data-structures)
9. [Logging](#9-logging)
10. [Edge Cases](#10-edge-cases)
11. [Open Gaps](#11-open-gaps)
12. [Verification Checklist](#12-verification-checklist)
13. [Document History](#13-document-history)

## 1. Scenario

**Problem:** Agents and scripts need LLM calls, transcription, evaluation, desktop automation, and model facts (context window, effort levels, prices, capability rung). Before 2026-10-29 these lived in 3 skills; the model JSONs had a canonical copy in `llm-evaluation` and a replica in `llm-transcription` that had to be kept equal by hand, and `MODEL_INVENTORY.md` lived in a fourth skill (`write-documents`).

**Solution:**
- One skill `llm-tools` with a shared root (model data, call scripts, setup, tests) and 3 feature subfolders (`evaluation/`, `transcription/`, `computer-use/`)
- One canonical copy of the model data in the skill root, read by every script at runtime
- A permanent session `!ModelRegistryUpdate` that refreshes the model data from vendor pages in gated, repeatable runs and regenerates `MODEL_INVENTORY.md`
- A fixed distribution chain from the canonical copy to agent mirrors and linked repos

**What we don't want:**
- Copies of the model JSONs inside feature subfolders or other skills
- Model facts typed from memory or copied from a previous run without re-reading the vendor page
- Update tooling (browser extraction, Epoch matching, gates) shipped inside the skill to downstream repos
- Versioned backup files (`_vNN`) for routine model data updates; git history is the rollback

### Architecture (Layer Diagram)

Each layer reads or calls only layers below it.

```
┌──────────────────────────────────────────────────────────────────────────┐
│ Consumers: workflows, write-documents planning guides, linked repos      │
├──────────────────────────────────────────────────────────────────────────┤
│ Routing: SKILL.md (one target per task)                                  │
├──────────────────────────────────────────────────────────────────────────┤
│ Executables: shared scripts, evaluation/, transcription/, computer-use/  │
├──────────────────────────────────────────────────────────────────────────┤
│ Model data: model-registry.json, model-pricing.json,                     │
│             model-parameter-mapping.json, MODEL_INVENTORY.md             │
├──────────────────────────────────────────────────────────────────────────┤
│ Runtime: llm-venv, keys file, provider APIs                              │
└──────────────────────────────────────────────────────────────────────────┘
```

Legend: `_Sessions/!ModelRegistryUpdate/` sits outside the skill and writes only the Model data layer. Within Executables, the evaluation pipeline reads output files of `call-llm-batch.py` (file contract, no import).

## 2. Context

### 2.1 Component Map

Skill `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/`:
- `SKILL.md` - routing to exactly one target per task, shared rules, quick commands
- `SETUP.md`, `UNINSTALL.md` - venv `[SKILL_TOOLS_FOLDER]/llm-venv/`, dependencies, keys file
- `model-registry.json`, `model-pricing.json`, `model-parameter-mapping.json` - model data read by scripts
- `MODEL_INVENTORY.md` - generated planning view of the model data
- `call-llm.py`, `call-llm-batch.py` - single call and batch call for any registered model (LLMEV-SP01)
- `find-workers-limit.py` - probes burst capacity (max concurrent workers) per model and keys file
- `test-call-llm.py` - live API matrix test (models x parameters); needs real keys
- `llm-tools-selftest.py` - structural self-test of all scripts and JSONs; `--skip-api-calls` runs offline
- `_sources/` (tracked) and `_download_gitignore/` (untracked) - vendor page snapshots; see Section 11
- `evaluation/` - question, answer, judge pipeline, run comparison, cost analysis (LLMEV-SP01)
- `transcription/` - image, folder, phased PDF, and audio transcription (LLMTR-SP01)
- `computer-use/` - Anthropic computer-use tool loop with dry-run default (spec planned: `_SPEC_IPPS_LLM_TOOLS_SKILL_COMPUTER_USE.md`)

Update session `[WORKSPACE_FOLDER]/_Sessions/!ModelRegistryUpdate/` (permanent, never archived):
- `SOPS.md` - 5 update scenarios and verification commands
- `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` - 9-prompt run template, run modes `FULL`, `PRICES`, `NEWMODEL`; field semantics
- `match-epoch-eci.py` - Epoch Capabilities Index (ECI) score and 95% interval per model, unmatched and new models, release dates from Document Object Model (DOM) extracts of vendor pages
- `layer-generation-ladder.py` - insert-only generation rungs; regression test `test-layer-generation-ladder.py`
- `update-model-inventory.py` - regenerates `MODEL_INVENTORY.md` Section 3.1, `Top rung` line, and (with Devin DOM) Section 3.2
- `verify-and-distribute-registry.ps1` - Gates 1, 2, 5, 5.2, 5.3, 5.4, 6, 7, 9, 9.4, `VerifyAll`, and distribution
- `format-model-registry.py`, `format-model-pricing.py` - canonical 1-line-per-entry layout, `--check` verify-only
- `_[DATE]_[RUN_MODE]/` - one run folder per update run; `model-sources/` - read-only legacy archive
- `T01_MDLBHVPRM_*`, `T02_MDLINVNTRY_*`, `T03_MDLPRVEXT_*` - research topics (behavior benchmarks, inventory reliability and generation ladder, DeepSeek and Kimi onboarding)

### 2.2 Spec Map

- `LLMTOOLS-SP01` (this spec) - architecture, model data lifecycle, distribution, shared conventions, shared scripts without own spec (`find-workers-limit.py`, `test-call-llm.py`, `llm-tools-selftest.py`)
- `LLMEV-SP01` - `call-llm.py`, `call-llm-batch.py`, evaluation pipeline, field lists of the 3 model JSONs
- `LLMTR-SP01` - transcription scripts, prompts, PDF phases, `/transcribe` stdout contract
- `_SPEC_IPPS_LLM_TOOLS_SKILL_COMPUTER_USE.md` - computer-use (planned, not written)
- `MDLRGUP-MDLINVNTRY-SP01` - generation ladder, Items axis, registry capability fields, inventory columns, update gates

### 2.3 Consumers Outside the Skill

- `/transcribe`, `/fact-check` - run `transcription/transcribe-image-to-markdown.py`; `/transcribe` reads the `MODE:`, `GUARD:`, and `RESULT:` lines of PDF mode (LLMTR-SP01)
- `/write-prompts`, `/write-tasks-plan`, `/verify` - read `MODEL_INVENTORY.md` for model, effort, context window, Items
- `@skills:write-documents` `PROMPTS_GUIDES.md` Section 1g, `TASKS_GUIDES.md`, `PROMPTS_RULES.md` PRMT-SC-05 - planning rules based on `MODEL_INVENTORY.md`
- `/project-release` - reads evaluation outputs
- `!ModelRegistryUpdate` run template - calls `test-call-llm.py` (Prompt 7) and the transcription script (Prompt 4)
- [LINKED_REPOS] - receive the skill through `sync.ps1`; external runtime config targets receive the JSONs through `verify-and-distribute-registry.ps1 -IncludeExternal`

### 2.4 History

- 2026-10-29: `llm-evaluation`, `llm-transcription`, `llm-computer-use` merged into `llm-tools`; the transcription replica of the model JSONs removed; `MODEL_INVENTORY.md` moved from `write-documents` into the skill root
- 2026-11-02: capability ladder (registry 1.12.0) replaced year-letter capability labels; renamed from depth to generation ladder on 2026-11-18 (registry 1.14.0)
- 2026-11-25: registry 1.16.0 with `deprecated_date` and `retires_date`

## 3. Domain Objects

### ModelData

The 3 JSON files in the `llm-tools/` root. Field lists: LLMEV-SP01 Section 3; capability fields: MDLRGUP-MDLINVNTRY-SP01.

- **ModelRegistry** (`model-registry.json`, `_version`, `_updated`) - `models[]` (one entry per model: identity, `context_window`, `status`, `enabled`, `release_date`, capability and planning fields) and `model_id_startswith[]` (prefix routing rows: `provider`, `method`, `max_output`, `effort`, limits; first match in file order wins)
- **ModelPricing** (`model-pricing.json`, `last_updated`) - `pricing.{provider}.{model_id}` with USD per 1M tokens, optional `long_context`, `off_peak_factor`, `context_window_k`
- **ModelParameterMapping** (`model-parameter-mapping.json`, `_version`, `_updated`) - `effort_levels`, `defaults`, `effort_mapping` (effort level → provider parameter values)

### ModelInventory

Generated planning view. **Storage:** `llm-tools/MODEL_INVENTORY.md`

- Sections 1-2 - definitions and value derivation (hand-written)
- Section 3.1 - one row per text model not `retired`, generated from the 3 JSONs; `Top rung` line generated
- Section 3.2 - Devin model deviations, generated from the Devin models page extract of the run
- Section 4 - maintenance rules (hand-written)

### ModelStatus

Lifecycle state of a registry model (`status` plus `enabled`):
- `available` (enabled), `untested` (disabled until `test-call-llm.py` passes), `no_access` (organization lacks access)
- `deprecated` (vendor end-of-life notice, still callable; `deprecated_date`, `retires_date`), `legacy` (superseded, kept for reference)
- `retired` (vendor sunset; record kept, row excluded from inventory Section 3.1)

### KeysFile

API keys for all scripts. **Default location:** `[API_KEYS_FILE]`, passed via `--keys-file` (computer-use: `-k`)
- One `NAME=value` line per key (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GOOGLE_API_KEY` or `GEMINI_API_KEY`, `XAI_API_KEY`, `ZAI_API_KEY`, `DEEPSEEK_API_KEY`, `MOONSHOT_API_KEY`); call scripts read all 7 providers, the transcription and computer-use scripts read only the keys of their providers; missing-file behavior differs per script (Section 11)

### SkillRuntime

- Python venv `[SKILL_TOOLS_FOLDER]/llm-venv/` shared by all scripts
- Core packages `openai`, `anthropic`, `httpx`; computer-use adds `mss`, `pillow`, `pyautogui`; audio needs `ffmpeg`

### Feature

A subfolder with its own scripts, prompts, documentation, and spec: `evaluation/` (LLMEV-SP01), `transcription/` (LLMTR-SP01), `computer-use/` (planned spec). A feature reads ModelData from the root and never stores a copy.

### UpdateRun

One gated refresh of ModelData. **Storage:** `_Sessions/!ModelRegistryUpdate/_[DATE]_[RUN_MODE]/`
- Run modes: `FULL` (all providers, screenshots), `PRICES` (prices and metadata, no screenshots), `NEWMODEL` (named new models); ad hoc runs without prompts file use other suffixes (`_DISCONTINUE`)
- Artifacts: provider DOM extracts, `ChangeSet.json`, `Epoch-ECI-Match.json`, `Generation-Edges.json`, `GenerationLadder.log`, `RunReport.md`, `_agentwork/_PROMPTS_01-MdlInv-[RUN_MODE].md`

### DistributionTarget

A location that receives copies of skill files:
- Agent mirrors: `[AGENT_FOLDER]/skills/llm-tools/`, `.claude/skills/llm-tools/`
- [LINKED_REPOS]: skill tree through `sync.ps1` per target `promptsystem-sync.json`
- External runtime config targets: the 3 JSONs only, through `-IncludeExternal`

## 4. Functional Requirements

**LLMTOOLS-FR-01: Single Canonical Model Data**
- The 3 model JSONs and `MODEL_INVENTORY.md` exist only in `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/`; every copy elsewhere is a DistributionTarget
- Scripts in feature subfolders resolve the files from the parent folder of their own folder; `--config-folder` (transcription) may point elsewhere for tests

**LLMTOOLS-FR-02: Model Resolution by Prefix**
- A model ID resolves to the first `model_id_startswith[]` row whose `prefix` starts the ID (file order); the row gives provider, method, token limits, and supported effort levels
- `MODEL_INVENTORY.md` Section 3 tells planners to map `intended_model` by longest prefix; both rules give the same row only while longer prefixes precede shorter ones in `model_id_startswith[]` (Section 11)
- Provider selection per feature: Section 11 lists where features do not follow the registry yet

**LLMTOOLS-FR-03: Shared Effort Vocabulary**
- Effort levels everywhere: `none | minimal | low | medium | high | xhigh | max`, defined by `model-parameter-mapping.json` `effort_levels`
- The registry lists the levels each prefix row supports; `MODEL_INVENTORY.md` shows them as `L M H X MX`

**LLMTOOLS-FR-04: Shared Keys File**
- Every script except `transcription/transcribe-audio-to-markdown.py` accepts a keys file path (`--keys-file`; computer-use `-k`); documented default `[API_KEYS_FILE]` (exceptions: Section 11)
- Keys file format: `NAME=value` per line, `#` comments and empty lines ignored

**LLMTOOLS-FR-05: Shared Runtime**
- All scripts run with the venv Python `[SKILL_TOOLS_FOLDER]/llm-venv/Scripts/python.exe`; `SETUP.md` creates it, `UNINSTALL.md` removes it

**LLMTOOLS-FR-06: Routing**
- `SKILL.md` routes each task type to exactly one target file (root scripts, `MODEL_INVENTORY.md`, `evaluation/EVALUATION.md`, `transcription/TRANSCRIPTION.md`, `computer-use/COMPUTER_USE.md`, `SETUP.md`, `UNINSTALL.md`, self-test)

**LLMTOOLS-FR-07: Worker Limit Probe**
- `find-workers-limit.py --model M --keys-file K` raises concurrent calls from `--start-workers` (default 3) up to `--max-workers` (default 100) until rate limits occur, then reports the stable burst limit for that model and key
- Optional `--prompt-file`, `--min-output-tokens`, `--output-file` (JSON result), `--verbose`; usage includes cached tokens where the provider reports them

**LLMTOOLS-FR-08: Live API Matrix Test**
- `test-call-llm.py --keys-file K` calls `call-llm.py` for registered models with parameter combinations; `--provider`, `--model` narrow the set; `--include-fallback` adds fallback cases
- A model moves from `untested` to `available` only after this test passes (update run Phase 8)

**LLMTOOLS-FR-09: Structural Self-Test**
- `llm-tools-selftest.py --skip-api-calls` checks file type detection, model JSON loading, JSON output schema, and `--help` of 11 scripts (`call-llm.py`, `call-llm-batch.py`, `find-workers-limit.py`, the 5 evaluation scripts, the 2 transcription scripts, `computer-use/cli.py`) without network calls; `test-call-llm.py` is not covered
- Without `--skip-api-calls` it also runs API integration tests (`--model`, `--keys-file`)

**LLMTOOLS-FR-10: Generated Inventory**
- `update-model-inventory.py` regenerates `MODEL_INVENTORY.md` Section 3.1 and the `Top rung` line from the 3 JSONs; with the Devin DOM and Generation-Edges files it also regenerates Section 3.2
- Section 3.1 rows: every text model except `status: retired`; sort Generation descending, then Model ascending

**LLMTOOLS-FR-11: Gated Update Runs**
- Every structural change to ModelData runs in an UpdateRun and passes the gates of the scenario in `_Sessions/!ModelRegistryUpdate/SOPS.md` (Section 7.3)
- Sourced fields (`context_window`, `max_output`, prices, effort levels, `release_date`, deprecation dates) come from the vendor page read in the run; cross-source conflicts keep the old value and are recorded in the session `PROBLEMS.md`
- Price-only changes (SOPS Scenario 3) are direct edits plus formatter, `--check`, and parse check; no run folder

**LLMTOOLS-FR-12: Distribution**
- After every ModelData or script change: canonical → [AGENT_FOLDER] by `robocopy /MIR`, or by `verify-and-distribute-registry.ps1 -Mode Distribute` (copies the 3 JSONs, `test-call-llm.py`, `MODEL_INVENTORY.md`, then runs Gate 9); `.claude` receives the same files by copy (not covered by `Distribute`)
- [LINKED_REPOS] receive the changes through `sync.ps1 -diff`, then `-execute`: inside an update run in Prompt 9, otherwise only with [ACTOR] confirmation
- A target with unrelated pending changes receives only the changed llm-tools files by direct copy plus a manual `last_sync` update (SOPS distribution note)

**LLMTOOLS-FR-13: Feature Independence**
- A feature never imports code from another feature or from root scripts; shared behavior is shared by contract (ModelData, KeysFile, effort vocabulary, file formats)
- A feature may call another skill's script as a subprocess (transcription PDF mode calls `@skills:pdf-tools` `convert-pdf-to-jpg.py`)

## 5. Design Decisions

**LLMTOOLS-DD-01:** One skill with shared root and feature subfolders. Rationale: the former skills held 2 copies of the model JSONs that had to be kept equal by hand; one root removes the replica and gives agents one routing entry (`SKILL.md`).

**LLMTOOLS-DD-02:** The update tooling lives in the permanent session `_Sessions/!ModelRegistryUpdate/`, not in the skill. Rationale: browser extraction, Epoch matching, gates, and run artifacts are maintenance of the data; downstream repos need only the data and its consumers.

**LLMTOOLS-DD-03:** `MODEL_INVENTORY.md` is generated from the 3 JSONs. Rationale: scripts read the JSONs, planners read the inventory; generation keeps both views equal, and Gate 9.4 checks it.

**LLMTOOLS-DD-04:** The generation ladder is append-only. Rationale: planning documents written earlier keep their meaning; a rung changes only from estimate to measured (MDLRGUP-MDLINVNTRY-SP01).

**LLMTOOLS-DD-05:** Git history is the rollback for model data; no `_vNN` backups (session decision MDLRGUP DD-25). Rationale: versioned copies in the skill folder are distributed to every target, where readers cannot tell which copy is current.

**LLMTOOLS-DD-06:** Features call provider APIs directly instead of through `call-llm.py` [VERIFIED: current state]. Rationale: each feature needs its own call shape (transcription: concurrent candidates, judge, refinement; computer-use: tool loop). Consequence: provider routing and key handling are implemented more than once (Section 11).

**LLMTOOLS-DD-07:** Spec split. This spec owns architecture, model data lifecycle, distribution, and the 3 shared scripts without own spec; `LLMEV-SP01` keeps `call-llm.py`, `call-llm-batch.py`, and the JSON field lists. Rationale: avoids moving verified content now; moving the call scripts here is an open decision (session problem LLMTOOLS-PR-0001).

**LLMTOOLS-DD-08:** Deprecated models stay in the registry and the inventory until the vendor retires them; `retired` keeps the record but hides the row. Rationale: other models' `generation_evidence` may reference them, and historical prices stay queryable.

## 6. Implementation Guarantees

**LLMTOOLS-IG-01:** No feature subfolder contains a copy of a model JSON or `MODEL_INVENTORY.md`.

**LLMTOOLS-IG-02:** `model-registry.json` and `model-pricing.json` are in canonical layout (one line per model entry and per prefix row): `format-model-registry.py --check` and `format-model-pricing.py --check` report `OK`.

**LLMTOOLS-IG-03:** Each JSON parses; `model-pricing.json` has exactly one `last_updated` key.

**LLMTOOLS-IG-04:** After an update run, `model-registry.json` `_updated` and `model-pricing.json` `last_updated` equal the run date.

**LLMTOOLS-IG-05:** Every `model_id_startswith[]` row has an integer `max_output` (a `null` stops `call-llm.py`).

**LLMTOOLS-IG-06:** Pricing `context_window_k` = floor(registry `context_window` / 1000) for the same model ID, `null` when the registry value is `null` (Gate 5.3).

**LLMTOOLS-IG-07:** After distribution, the SHA-256 hashes of the 3 JSONs and `MODEL_INVENTORY.md` in [AGENT_FOLDER] equal the canonical files (Gate 9).

**LLMTOOLS-IG-08:** `MODEL_INVENTORY.md` Section 3.1 matches the registry and pricing values (Generation, ECI Score, Context, Efforts, prices, Value, Released, Deprecated) (Gate 9.4).

## 7. Key Mechanisms

### 7.1 Model Data Flow (Pipeline)

```
Vendor pages (7 providers), deprecations pages, Epoch ECI CSV, Devin models page
  │ DOM extraction, screenshots, transcription (Prompts 2-4)
  v
Run folder _[DATE]_[RUN_MODE]/ (DOM JSONs, ChangeSet, ECI match, Generation-Edges)
  │ capability evidence (Prompt 5); JSON edits, formatters, Gates 5-7 (Prompt 6)
  v
model-registry.json, model-pricing.json, model-parameter-mapping.json
  │ test-call-llm.py, layer-generation-ladder.py, update-model-inventory.py, Gate 9.4 (Prompt 7)
  v
MODEL_INVENTORY.md
  │ Distribute, Gate 9 hash parity (Prompt 8); commit, sync.ps1 (Prompt 9)
  v
[AGENT_FOLDER], .claude, [LINKED_REPOS], external runtime config targets
  │ read at runtime or planning time
  v
Consumers: scripts read the JSONs, planning workflows read MODEL_INVENTORY.md
```

### 7.2 Runtime Lookup per Consumer

- `call-llm.py`, `call-llm-batch.py` - registry prefix row → provider, method, limits; mapping → effort parameters (LLMEV-SP01)
- `find-workers-limit.py` - no model JSON lookup; provider from hardcoded model ID prefixes (`gpt-`, `o1-`, `o3-`, `o4-`, `claude`, `glm-`, `gemini-`, `gemma-`, `grok-`, `deepseek-`, ...)
- `test-call-llm.py` - runs `call-llm.py` as a subprocess per model and parameter set
- `evaluation/` pipeline scripts - provider from model ID prefix, not from the registry; `analyze-costs.py` reads pricing only with `--pricing` (LLMEV-SP01)
- `transcription/` - registry prefix row for method and limits; provider from model ID (`claude` = Anthropic, else OpenAI); pricing for cost lines (LLMTR-SP01)
- `computer-use/` - Anthropic only; reads the `anthropic` section of `model-pricing.json` by longest prefix, with a built-in fallback price table; no registry lookup
- Planning workflows - `MODEL_INVENTORY.md` row of `intended_model`: Generation, Items, Context, Efforts, prices

### 7.3 Update Scenarios and Run Phases

Scenarios (`_Sessions/!ModelRegistryUpdate/SOPS.md`):
- **Scenario 1 Full update** - run mode `FULL`, all 9 prompts
- **Scenario 2 Provider update** - `PRICES` or `NEWMODEL` scoped to one provider (`-Providers`)
- **Scenario 3 Price update** - direct edit of `model-pricing.json`, formatter, inventory regeneration only if displayed prices or Value change
- **Scenario 4 Model removal** - reference check (`higher_than[].model`, `generation_evidence`), remove from registry, pricing, mapping, `test-call-llm.py`; Gates 5, 6, 7, 9.4
- **Scenario 5 Discontinuation** - set `status` and `enabled: false`, vendor dates in `deprecated_date` and `retires_date`; keep pricing and ladder fields; Gates 5, 5.4, 9.4

Prompts of the run template (`_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`):
- **Prompt 1** - bootstrap: detect context, create run folder, generate the run instance
- **Prompts 2-3** - pre-flight (Gate 1) and DOM extraction per provider, including deprecations pages and Devin tabs (Gate 2)
- **Prompt 4** - screenshot archive and markdown transcription (`FULL`, or `NEWMODEL` with screenshots)
- **Prompt 5** - capability evidence: Epoch ECI match, new-model metadata, generation edges, release date reconciliation
- **Prompt 6** - canonical JSON updates and Gates 5, 5.2, 5.3, 5.4, 6, 7
- **Prompt 7** - live API tests, generation layering, inventory regeneration, Gate 9.4, RunReport
- **Prompt 8** - distribution and Gate 9; **Prompt 9** - final checkpoint, commit, cross-repo sync

### 7.4 Gates (`verify-and-distribute-registry.ps1`)

- **Gate 1** - pre-flight; **Gate 2** - DOM extract files per provider (skipped for `NEWMODEL`)
- **Gate 5** - registry structure; **5.2** - `context_window` equals the vendor value; **5.3** - pricing `context_window_k`; **5.4** - date formats and DOM release dates
- **Gate 6** - pricing structure and `last_updated`; **Gate 7** - parameter mapping covers every registry method
- **Gate 9** - hash parity of distributed files; **Gate 9.4** - inventory vs registry and pricing, generation stability vs git HEAD
- Modes: `Gate1`, `Gate2`, `Gate567`, `Gate94`, `Distribute`, `VerifyAll`

## 8. Data Structures

Values below are generic examples; field lists: LLMEV-SP01 Section 3, MDLRGUP-MDLINVNTRY-SP01.

**Registry model entry and prefix row** (one line each in the file):
```
{"provider": "openai", "model_id": "gpt-x-mini", "name": "GPT-X Mini", "context_window": 400000, "enabled": true, "status": "available", "release_date": "2026-01", "generation": 7, "generation_evidence": "E2 >= gpt-w-mini"}
{"prefix": "gpt-x", "provider": "openai", "method": "reasoning_effort", "max_output": 128000, "effort": ["low", "medium", "high"]}
```

**Discontinued model entry** (Scenario 5):
```
{"provider": "openai", "model_id": "gpt-w", "status": "deprecated", "enabled": false, "deprecated_date": "2026-01-15", "retires_date": "2026-03-15", "inventory_note": "Replacement: gpt-x"}
```

**Pricing entry**:
```
"gpt-x-mini": {"input_per_1m": 0.25, "cached_per_1m": 0.025, "output_per_1m": 2.0, "context_window_k": 400, "currency": "USD"}
```

**Update run folder**:
```
_Sessions/!ModelRegistryUpdate/_2026-01-15_PRICES/
├── _agentwork/
│   ├── _PROMPTS_01-MdlInv-PRICES.md
│   └── __CARD_MDLRGUP-Findings.md, __CARD_MDLRGUP-Robustness.md
├── 2026-01-15_[Provider]-*-DOM.json (names per provider, e.g. Pricing, Models)
├── 2026-01-15_ChangeSet.json, 2026-01-15_Epoch-ECI-Match.json, 2026-01-15_Generation-Edges.json
├── 2026-01-15_GenerationLadder.log
└── 2026-01-15_RunReport.md
```

## 9. Logging

**Applicable logging types:**
- [x] User-Facing (UF) - every script prints progress and results to the console; per-script output is specified in LLMEV-SP01 and LLMTR-SP01
- [ ] App-Level (AP) - N/A: no server or service
- [x] Script-Level (SC) - `llm-tools-selftest.py`, `test-call-llm.py`, `test-layer-generation-ladder.py`, `verify-and-distribute-registry.ps1`

**Script-Level (SC):**
- **Audience**: agent or developer running an update run or a self-test
- **Goal**: decide pass or fail from the output alone, with the failing check and values named
- **Key operations**: each gate, each self-test group, each live API test case

**Expected gate output** (example counts):
```
Gate 1: PASS
Gate 2: SKIPPED (run mode NEWMODEL reads provider pages ad hoc; DOM extracts not required)
Gate 5: PASS (models=132, 0 unexpected unmatched prefixes)
Gate 5.3: PASS (120 pricing entries: context_window_k = floor(registry context_window / 1000))
Gate 9: PASS (4/4 SHA-256 hashes verified identical)
```

## 10. Edge Cases

**LLMTOOLS-EC-01:** Model ID matches no registry prefix → `call-llm.py` and `call-llm-batch.py` exit with code 1; transcription sends non-`claude` IDs to OpenAI; inventory planners plan the model as `G01`.

**LLMTOOLS-EC-02:** Model has no pricing entry → inventory price columns show `-`; computer-use and `analyze-costs.py` fall back to built-in price tables; cost behavior of other scripts: feature specs.

**LLMTOOLS-EC-03:** Model is `deprecated` → still callable until `retires_date`; `enabled: false`; the inventory row stays with the `Deprecated` column filled.

**LLMTOOLS-EC-04:** Model is `retired` → registry and pricing records stay; inventory Section 3.1 omits the row; other models' `generation_evidence` may still name it.

**LLMTOOLS-EC-05:** [AGENT_FOLDER] holds files newer than [PROMPTSYSTEM_FOLDER] (edited in the mirror) → `robocopy /MIR` would revert them; sync them back to the source first or copy only the changed files (observed 2026-12-05).

**LLMTOOLS-EC-06:** Registry not committed before a gated run → Gate 9.4 compares `generation` against an older git HEAD, so rung changes of the uncommitted earlier work are not checked for stability; commit before the run (session `SOPS.md` MUST-NOT-FORGET).

**LLMTOOLS-EC-07:** Linked repo has unrelated pending changes → `sync.ps1 -execute` would apply them too; copy only the changed llm-tools files and update that repo's `last_sync` manually.

**LLMTOOLS-EC-08:** Two vendor pages disagree on a sourced field → keep the old value, record the conflict in the session `PROBLEMS.md`, never guess.

**LLMTOOLS-EC-09:** Model removal while other models reference it in `higher_than[].model` or `generation_evidence` → removal proceeds, rungs stay (append-only), the broken evidence chain is recorded in the session `PROBLEMS.md`.

## 11. Open Gaps

Deviations of the current implementation from the contracts above. Listed so the SPEC states the real behavior; fixes need a separate decision. All items [VERIFIED] 2026-12-05 by reading the scripts, SOPs, run template, and feature specs.

- **Provider routing differs per script** - call scripts use the registry (7 providers); `find-workers-limit.py` and the evaluation pipeline scripts use hardcoded ID prefixes; transcription sends every non-`claude` ID to OpenAI; computer-use is Anthropic only. In the evaluation pipeline, transcription, and computer-use, registered Google, xAI, Z.AI, DeepSeek, and Moonshot models fail or go to the wrong endpoint; a new registry prefix does not reach `find-workers-limit.py` without a code change
- **Prefix rule mismatch** - scripts take the first matching `model_id_startswith[]` row in file order; `MODEL_INVENTORY.md` tells planners to use the longest prefix; no gate checks that longer prefixes come first
- **Keys file behavior differs** - missing keys file: exit code 1 (call scripts, evaluation pipeline), warning (`compare-transcription-runs.py`), ignored (transcription image script); `llm-tools-selftest.py` defaults to `.env`; the audio script reads `~/.llm-keys` and has no `--keys-file`
- **Effort list hardcoded** - workspace `SOPS.md` SOP 5 step 4 requires editing the effort list in 4 scripts when levels change; `compare-transcription-runs.py` and the transcription image script omit `max`
- **Two distribution target lists** - workspace `SOPS.md` SOP 5 names 2 external replica folders in another repo; `_Sessions/!ModelRegistryUpdate/SOPS.md` and `verify-and-distribute-registry.ps1` name [LINKED_REPOS] and the `-IncludeExternal` runtime config target; neither list names the other's targets
- **Model source archive location** - workspace `SOPS.md` SOP 5 step 6 writes source documentation to `model-sources/`; the run template declares `model-sources/` read-only legacy and keeps sources in run folders; the skill root holds `_sources/` (tracked) and `_download_gitignore/` vendor snapshots that no script, SOP, or template names, and they are distributed with the skill
- **Stale defaults** - computer-use default model `claude-sonnet-4-5`, while the registry lists `claude-sonnet-4-5-20250929` as `deprecated`; `llm-tools-selftest.py` default model `gpt-4o-mini`; run template Prompt 4 calls the deprecated `gpt-5-mini` for transcription (session problem `MDLRGUP-PR-0013`)
- **Cost sources split** - `analyze-costs.py` and computer-use carry built-in price tables that can diverge from `model-pricing.json`
- **No computer-use spec** - `_SPEC_IPPS_LLM_TOOLS_SKILL_COMPUTER_USE.md` not written; this spec covers computer-use at the interface level only

## 12. Verification Checklist

- [ ] LLMTOOLS-FR-01: no `model-*.json` or `MODEL_INVENTORY.md` below `evaluation/`, `transcription/`, `computer-use/`
- [ ] LLMTOOLS-FR-06: every target named in `SKILL.md` Routing exists
- [ ] LLMTOOLS-FR-09: `llm-tools-selftest.py --skip-api-calls` passes
- [ ] LLMTOOLS-FR-10, IG-08: Gate 9.4 passes after inventory regeneration
- [ ] LLMTOOLS-IG-02, IG-03: both formatter `--check` runs report `OK`; all 3 JSONs pass `Test-Json`
- [ ] LLMTOOLS-IG-06: Gate 5.3 passes
- [ ] LLMTOOLS-IG-07: Gate 9 passes (canonical vs [AGENT_FOLDER] hash parity)
- [ ] LLMTOOLS-FR-12: [AGENT_FOLDER] has no file newer than [PROMPTSYSTEM_FOLDER] before `robocopy /MIR` (`robocopy /L` dry run)

## 13. Document History

**[2026-12-05 17:44]**
- Fixed (`/verify`, `/fact-check` against code and session files): FR-04 audio-script exception, FR-09 self-test coverage, FR-12 `Distribute` file set and `.claude`, Scenario and DD-01 history of the JSON copies, EC-06 consequence, `/transcribe` stdout lines, pipeline diagram prompt mapping

**[2026-12-05 17:35]**
- Initial specification created from the code of `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/` and the files of `_Sessions/!ModelRegistryUpdate/` (SOPS, run template, scripts, gates)
