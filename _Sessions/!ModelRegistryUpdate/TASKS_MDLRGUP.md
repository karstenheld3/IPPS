# TASKS: MDLRGUP Tasks Plan

**Doc ID (TDID)**: MDLRGUP-TK01
**Feature**: openai-discontinuation-2026-12-11
**Goal**: Partitioned tasks for disabling six OpenAI models per the 2026-12-11 discontinuation notice.
**Source**: Implementation Plan (IMPL) `_IMPL_MDLRGUP-IP01.md [MDLRGUP-IP01]`, Standard Operating Procedure (SOP) `SOPS.md [MDLRGUP-NOTES]` Scenario 5
**Strategy**: PARTITION-SEQUENTIAL

## Task Overview

- Total tasks: 8
- Estimated total: 1.0 HWH
- Parallelizable: 0 tasks

## Task 1 - Baseline (MANDATORY)

Run before starting any implementation:
- [x] Record current status of `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3`, `o3-pro` from `model-registry.json` into `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-25_DISCONTINUE\2026-11-25_RunReport.md`
- [x] Note pre-existing failures (not caused by this feature)
- [x] Verify the registry is committed before gating run

## Tasks

### Registry Update

- [x] **MDLRGUP-TK-001** - Check references to the six target model IDs in `higher_than[].model` and `generation_evidence`
  - Files: `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\model-registry.json`
  - Done when: reference list recorded in run report; no broken evidence chains identified
  - Verify: `Select-String -Path model-registry.json -Pattern '"model":\s*"(gpt-5|gpt-5-mini|gpt-5-nano|gpt-5-pro|o3|o3-pro)"'` and `Select-String -Path model-registry.json -Pattern '"generation_evidence":[^,}]*(gpt-5|gpt-5-mini|gpt-5-nano|gpt-5-pro|o3|o3-pro)'`
  - Guardrails: do not change `generation`, `generation_evidence`, or `higher_than`
  - Depends: Task 1
  - Parallel: no
  - Est: 0.1 HWH

- [x] **MDLRGUP-TK-002** - Set `status: deprecated` and `enabled: false` for the six models
  - Files: `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\model-registry.json`
  - Done when: each model has `status: "deprecated"`, `enabled: false`, and `inventory_note: "Deprecated 2026-11-25 (retires 2026-12-11)"`
  - Verify: `Select-String -Path model-registry.json -Pattern '"model_id":\s*"(gpt-5|gpt-5-mini|gpt-5-nano|gpt-5-pro|o3|o3-pro)"'` shows `status: "deprecated"` and `enabled: false` on each line
  - Guardrails: preserve existing notes by appending; do not touch pricing or parameter mapping
  - Depends: TK-001
  - Parallel: no
  - Est: 0.2 HWH

- [x] **MDLRGUP-TK-003** - Reformat `model-registry.json` to canonical layout
  - Files: `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\model-registry.json`
  - Done when: `format-model-registry.py --check` reports OK
  - Verify: `python format-model-registry.py --registry-file model-registry.json --check`
  - Guardrails: never use `json.dump(indent=N)` or `ConvertTo-Json`
  - Depends: TK-002
  - Parallel: no
  - Est: 0.05 HWH

### Inventory and Verification

- [x] **MDLRGUP-TK-004** - Regenerate `MODEL_INVENTORY.md`
  - Files: `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\MODEL_INVENTORY.md`
  - Done when: inventory regenerated with `--today 2026-11-25`; deprecated rows remain visible in Section 3.1 with Notes column updated
  - Verify: `python update-model-inventory.py --skill-folder [SKILL_FOLDER] --inventory-file [INVENTORY_FILE] --today 2026-11-25`
  - Guardrails: do not manually edit the inventory table; let the script regenerate
  - Depends: TK-003
  - Parallel: no
  - Est: 0.2 HWH

- [x] **MDLRGUP-TK-005** - Run verification gates
  - Files: none (read-only on canonical files)
  - Done when: Gate 567 reports Gates 5, 5.3, 5.4, 6, 7 PASS and Gate 94 reports Gate 9.4 PASS
  - Verify:
    - `pwsh -File verify-and-distribute-registry.ps1 -Mode Gate567 -RunFolder [RUN_FOLDER] -Date 2026-11-25 -SkillFolder [SKILL_FOLDER] -InventoryFile [INVENTORY_FILE]`
    - `pwsh -File verify-and-distribute-registry.ps1 -Mode Gate94 -RunFolder [RUN_FOLDER] -Date 2026-11-25 -SkillFolder [SKILL_FOLDER] -InventoryFile [INVENTORY_FILE]`
  - Guardrails: if any gate fails, stop and investigate root cause before distribution
  - Depends: TK-004
  - Parallel: no
  - Est: 0.15 HWH

### Distribution and Tracking

- [x] **MDLRGUP-TK-006** - Distribute changed files to `.devin` and `.claude` mirrors
  - Files: `.devin\skills\llm-tools\model-registry.json`, `.devin\skills\llm-tools\MODEL_INVENTORY.md`, `.claude\skills\llm-tools\model-registry.json`, `.claude\skills\llm-tools\MODEL_INVENTORY.md`
  - Done when: mirror hashes match canonical hashes for the two changed files
  - Verify: hash parity loop from SOPS.md Common Verification Commands
  - Guardrails: do not edit mirror copies directly; copy from canonical `[SKILL_FOLDER]`
  - Depends: TK-005
  - Parallel: no
  - Est: 0.1 HWH

- [x] **MDLRGUP-TK-007** - Sync to linked repos
  - Files: downstream `promptsystem-sync.json` timestamps, target `skills/llm-tools/*` files
  - Done when: all configured downstream repos that include llm-tools files are in sync, or direct copy workaround is documented
  - Verify: `sync.ps1 -diff` preview reviewed; `-execute` applied (or direct copy + timestamp update documented)
  - Guardrails: if a target has unrelated pending changes, use direct copy + manual timestamp, not `sync.ps1 -execute`
  - Depends: TK-006
  - Parallel: no
  - Est: 0.1 HWH

- [x] **MDLRGUP-TK-008** - Update session tracking and commit
  - Files: `_Sessions\!ModelRegistryUpdate\NOTES.md`
  - Done when: `Current Phase` entry added with models, old/new statuses, run folder; canonical files committed
  - Verify: `git status --short` shows only expected files; commit created
  - Guardrails: do not commit unrelated pending changes from other workspace files
  - Depends: TK-007
  - Parallel: no
  - Est: 0.1 HWH

## Task 8 - Final Verification (MANDATORY)

Run after all tasks complete:
- [x] Compare verification results to Task 1 baseline
- [x] New failures = regressions (must fix)
- [x] Run `/verify` workflow
- [x] Update `PROGRESS.md` if it exists; otherwise mark TASKS checkboxes complete

## Dependency Graph

Task 1 -> TK-001 -> TK-002 -> TK-003 -> TK-004 -> TK-005 -> TK-006 -> TK-007 -> TK-008

## Document History

**[2026-11-25 07:42]**
- Initial tasks plan created from `_IMPL_MDLRGUP-IP01.md` for the OpenAI 2026-12-11 discontinuation run.
