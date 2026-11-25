# IMPL: Disable Discontinued OpenAI Models

**Doc ID**: MDLRGUP-IP01
**Goal**: Apply the OpenAI 2026-12-11 discontinuation notice to the model registry, inventory, and all downstream mirrors.
**Target files**:
- `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\model-registry.json`
- `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\MODEL_INVENTORY.md`
- `e:\dev\IPPS\.devin\skills\llm-tools\*` (mirror)
- `e:\dev\IPPS\.claude\skills\llm-tools\*` (mirror)

**Depends on:**
- `SOPS.md [MDLRGUP-NOTES]` Standard Operating Procedure (SOP) Scenario 5 "Model Discontinuation (Keep, Disable)"
- `NOTES.md [MDLRGUP-NOTES]` Current Phase and Key Decisions

**Does not depend on:**
- `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` — no Document Object Model (DOM) extraction needed for a status-only change

## Scope

Disable six OpenAI models announced as losing API access on 2026-12-11:

- `gpt-5` (GPT-5)
- `gpt-5-mini` (GPT-5 Mini)
- `gpt-5-nano` (GPT-5 Nano)
- `gpt-5-pro` (GPT-5 Pro)
- `o3` (O3)
- `o3-pro` (O3 Pro)

## Background

The vendor notice says Application Programming Interface (API) access ends 2026-12-11. Before that date the models are still callable, so the correct registry status is `deprecated` with `enabled: false` and an `inventory_note` containing the retirement date. `status: retired` would be used only after the sunset date has passed.

`gpt-5`, `gpt-5-mini`, and `gpt-5-nano` are currently `available`/`enabled: true`. `gpt-5-pro`, `o3`, and `o3-pro` are already `enabled: false` with `status: untested`; they must be moved to `deprecated` so the inventory reflects the discontinuation.

## Implementation Steps

### IS-01 — Create run folder and record baseline

- Run folder: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-25_DISCONTINUE\`
- Subfolder `_agentwork\` already created
- Record current status of the six models from `model-registry.json` in the run report

### IS-02 — Check model references

- Search `model-registry.json` for each target `model_id` in `higher_than[].model` and `generation_evidence`
- Do not change `generation`, `generation_evidence`, or `higher_than` (SOP Scenario 5)
- Record any dependent evidence in the run report

### IS-03 — Update registry status

For each of the six models, set in `model-registry.json`:
- `"status": "deprecated"`
- `"enabled": false`
- `"inventory_note": "Deprecated 2026-11-25 (retires 2026-12-11)"` (preserve any existing Devin-only note by appending)

### IS-04 — Reformat registry

Run `format-model-registry.py --check` then without `--check` to canonicalize the layout.

### IS-05 — Regenerate MODEL_INVENTORY.md

Run `update-model-inventory.py --skill-folder [SKILL_FOLDER] --inventory-file [INVENTORY_FILE] --today 2026-11-25`.

### IS-06 — Run verification gates

Gate 2 requires DOM extracts, which this status-only run does not produce. Run the structural and cross-check gates instead:

```powershell
pwsh -File "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate567 -RunFolder "[RUN_FOLDER]" -Date "2026-11-25" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]"
pwsh -File "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate94 -RunFolder "[RUN_FOLDER]" -Date "2026-11-25" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]"
```

Expected: Gate 5, 5.3, 5.4, 6, 7 PASS; Gate 9.4 PASS with expected model count and status deltas documented.

### IS-07 — Distribute to mirrors

Copy the changed files to:
- `e:\dev\IPPS\.devin\skills\llm-tools\`
- `e:\dev\IPPS\.claude\skills\llm-tools\`

Run hash parity check.

### IS-08 — Sync to linked repos

Run `sync.ps1 -diff` then `-execute` for configured downstream repos, or use direct copy workaround if any target tree has unrelated pending changes (per SOP Distribution order note and DD-25).

### IS-09 — Update session tracking

Append a `Current Phase` entry to `NOTES.md` with the models disabled, old/new status, and run folder.

### IS-10 — Commit

Commit canonical files and the session notes in IPPS. If downstream repos received changes, commit those separately per their config.

## Edge Cases

- **EC-01**: A target model is not found in `model-registry.json` → halt and record in run report; do not proceed.
- **EC-02**: `inventory_note` already exists for `gpt-5-pro`, `o3`, or `o3-pro` → append the deprecation text, do not overwrite.
- **EC-03**: Gate 9.4 fails unexpectedly → investigate, fix root cause, re-run gates before distribution.
- **EC-04**: Linked repo has unrelated pending changes → use direct file copy + manual `last_sync` timestamp update instead of `sync.ps1 -execute`.

## Document History

**[2026-11-25 07:41]**
- Initial implementation plan created from SOPS.md Scenario 5 for the 2026-12-11 OpenAI discontinuation notice.
