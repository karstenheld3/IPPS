# Standard Operating Procedures: Model Registry Update

**Goal**: Define the correct update and distribution procedure for `model-registry.json`, `model-pricing.json`, `model-parameter-mapping.json`, and `MODEL_INVENTORY.md` for every scenario, so canonical data, downstream mirrors, and linked repos never drift.

**Why**: The llm-tools JSON files and `MODEL_INVENTORY.md` are read by every `llm-tools` script and by multiple linked repos. A partial update (edited canonical file, stale mirror, unregenerated inventory, skipped gate) silently breaks price lookups or inventory accuracy.

**Scope**: This file is session-local (`_Sessions/!ModelRegistryUpdate/`). For the generic PromptSystem sync procedure (skills, workflows, versions) see `[WORKSPACE]/SOPS.md` SOP 5 "Model Registry JSON Files Updated", which this file supersedes in detail for all llm-tools scenarios.

**Acronyms**: SOP = Standard Operating Procedure. MNF = MUST-NOT-FORGET. DD = Key Decision (session `NOTES.md`).

## Placeholders

- `[SKILL_FOLDER]` — `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools` (canonical source)
- `[SESSION_FOLDER]` — `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate` (this folder; reusable scripts)
- `[AGENT_FOLDER]` — `e:\dev\IPPS\.devin` (local mirror; `.claude` mirrored the same way)
- `[INVENTORY_FILE]` — `[SKILL_FOLDER]\MODEL_INVENTORY.md`
- `[DATE]` — run date, `YYYY-MM-DD`
- `[RUN_FOLDER]` — `[SESSION_FOLDER]\_[DATE]_[RUN_MODE]\`

## MUST-NOT-FORGET

- `[SKILL_FOLDER]` is the only canonical location (since 2026-10-29). Never edit `[AGENT_FOLDER]` or `.claude` copies directly
- Every scripted write to `model-registry.json` MUST go through `format-model-registry.py` immediately after; every scripted write to `model-pricing.json` MUST go through `format-model-pricing.py` immediately after. Never use `json.dump(indent=N)` or `ConvertTo-Json` to write these files — it destroys the 1-line-per-entry/model layout
- `model-pricing.json` `last_updated` and `model-registry.json` `_updated` MUST both equal the run's `[DATE]` before Gates 5-7 pass
- `MODEL_INVENTORY.md` Section 3.1 excludes every model with `status: "retired"` (`EXCLUDED_STATUS` in `update-model-inventory.py`). `status: "deprecated"` models still appear, with `deprecated_date` (vendor notice date) and `retires_date` (vendor shutdown date) shown in the `Deprecated` column; never write these dates into `inventory_note`
- `generation` is append-only (`layer-generation-ladder.py`): a rung value is written once and never changed except `generation_estimated: true` → measured. Never hand-edit `generation` outside the script
- The registry MUST be committed before each gated run — Gate 9.4 diffs the working copy against git HEAD
- Per DD-25 (session `NOTES.md`): routine updates do NOT create versioned backup files (`_vNN`). Git history is the rollback mechanism
- Before deleting or disabling a model: grep `higher_than[].model` and `generation_evidence` across `model-registry.json` for references to its `model_id` — another model's rung may depend on it as evidence
- Distribution order is always: 1) canonical `[SKILL_FOLDER]` → 2) `[AGENT_FOLDER]` and `.claude` mirror → 3) linked repos via `sync.ps1 -execute`. If a target's `.devin` tree has unrelated pending changes not yet reviewed, `sync.ps1 -execute` would also apply those; in that case copy only the changed llm-tools file(s) directly and update that target's `promptsystem-sync.json` `last_sync` timestamp manually (ad hoc workaround used 2026-11-24, not a standing rule — prefer `sync.ps1` whenever the target tree is otherwise clean)

## Table of Contents

- [Scenario 1: Full Update](#scenario-1-full-update)
- [Scenario 2: Individual Provider Update](#scenario-2-individual-provider-update)
- [Scenario 3: Individual Price Update](#scenario-3-individual-price-update)
- [Scenario 4: Model Removal](#scenario-4-model-removal)
- [Scenario 5: Model Discontinuation (Keep, Disable)](#scenario-5-model-discontinuation-keep-disable)
- [Common Verification Commands](#common-verification-commands)

## Scenario 1: Full Update

**When**: Periodic refresh across all providers in scope (Anthropic, OpenAI, Google Gemini, Z.AI, xAI, DeepSeek, Moonshot) — new models, prices, context windows, Epoch Capabilities Index (ECI) scores, generation ladder, screenshots.

**Run mode**: `FULL`

### Procedure

1. Create run folder: `[SESSION_FOLDER]\_[DATE]_FULL\_agentwork\`
2. Generate prompts file from `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` with `[RUN_MODE] = FULL`
3. Execute the prompt sequence in order. It covers, in this order:
   - DOM extraction for every provider + Devin models page (3 tabs), including the Anthropic (`A4`) and OpenAI (`O4`) vendor deprecations pages — Prompts 2, 3
   - Full-page screenshot archive and markdown transcription — Prompt 4
   - Capability evidence: `match-epoch-eci.py` (Epoch ECI scores and 95% intervals), new-model metadata, generation edge research, `released[]` reconciliation — Prompt 5
   - Canonical JSON updates with Gate 1 (pre-flight), Gate 2 (DOM files present per provider), Gate 5 (registry structural), Gate 5.2 (`context_window` vs vendor), Gate 5.3 (pricing `context_window_k` = floor(`context_window`/1000)), Gate 5.4 (`release_date` format and DOM agreement), Gate 6 (pricing structural), Gate 7 (parameter mapping coverage) — Prompt 6
   - Live API tests, `layer-generation-ladder.py` (insert-only), `update-model-inventory.py` (regenerate `MODEL_INVENTORY.md`), Gate 9.4 (inventory vs registry/pricing cross-check against git HEAD), Phase 10 RunReport — Prompt 7
   - Distribution: `verify-and-distribute-registry.ps1 -Mode Distribute` to `[AGENT_FOLDER]`, optional `-IncludeExternal` for `Lana-V1\.agent-data\config` — Prompt 8
   - Final Checkpoint: commit, cross-repo `sync.ps1 -diff` / `-execute` — Prompt 9
4. Commit the canonical JSONs and `MODEL_INVENTORY.md` in `[SKILL_FOLDER]` before Gate 9.4 of the NEXT run (it diffs against git HEAD)
5. Run cross-repo sync per repo's `promptsystem-sync.json` (`sync.ps1 -diff` then `-execute` after review)

### Verification

```powershell
pwsh -File "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode VerifyAll -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]" -RunMode FULL
```
Expected: all gates `PASS`, RunReport Phase 10 present with 0 unresolved mismatches.

## Scenario 2: Individual Provider Update

**When**: A single provider's model lineup changed (new releases, re-ranked Epoch scores) and a full cross-provider run is not needed.

**Run mode**: `PRICES` or `NEWMODEL` scoped with `-Providers "<ProviderName>"`

### Procedure

1. Create run folder: `[SESSION_FOLDER]\_[DATE]_PRICES\` (or `_NEWMODEL`) with `_agentwork\`
2. DOM extraction limited to the target provider (Prompts 2/3 skip other providers' DOM parts)
3. Run `match-epoch-eci.py` to refresh `eci_score` / `eci_ci` for that provider's models against the current Epoch ECI CSV. This also reports:
   - Registry models with no matching Epoch row (`eci_score: null` retained)
   - Epoch rows with no registry match (candidate new models)
   - `released_in_dom` vs registry conflicts
4. If any model's relative capability order changed: run `layer-generation-ladder.py` to re-derive `generation` for affected/new models only — it is insert-only, existing rungs for untouched models never change
5. Update `model-pricing.json` and `model-parameter-mapping.json` entries for the provider only; reformat both with their formatter scripts
6. Regenerate `MODEL_INVENTORY.md` (full regeneration — it always rebuilds the complete Section 3.1 table from all providers, even for a single-provider update)
7. Run Gates 1, 2 (`-Providers "<ProviderName>"`), 5, 5.2, 5.3, 5.4, 6, 7, 9.4
8. Distribute and sync as in Scenario 1 steps 4-5

### Verification

```powershell
pwsh -File "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate2 -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]" -Providers "<ProviderName>"
# Then VerifyAll as in Scenario 1
```
Expected: Gate 2 passes for the named provider only; `generation` values for OTHER providers' models are byte-identical to git HEAD (Gate 9.4 comparedCount matches unaffected model count).

## Scenario 3: Individual Price Update

**When**: One model or a small model family's price changed (e.g., a vendor promotional-pricing notice), no new models, no capability re-ranking.

**Run mode**: none (direct edit, no DOM extraction run). This is the lightest-weight scenario.

### Procedure

1. Edit the affected entries directly in `[SKILL_FOLDER]\model-pricing.json`:
   - Update `input_per_1m`, `cached_per_1m`, `output_per_1m` (and `long_context` sub-object if the vendor publishes a long-context tier)
   - Set top-level `"last_updated": "[DATE]"`
   - **Never** duplicate the `last_updated` key elsewhere in the file (regression seen 2026-11-24; `format-model-pricing.py` round-trip check catches this)
2. Run `python format-model-pricing.py --pricing-file "[SKILL_FOLDER]\model-pricing.json"` to reformat to 1-line-per-model layout
3. Verify: `python format-model-pricing.py --pricing-file "[SKILL_FOLDER]\model-pricing.json" --check` → `OK`
4. Regenerate `MODEL_INVENTORY.md` only if the displayed In/Cache/Out USD columns or the `Value` star score changed:
   ```powershell
   python update-model-inventory.py --skill-folder "[SKILL_FOLDER]" --inventory-file "[INVENTORY_FILE]" --today [DATE]
   ```
5. Copy both files to `[AGENT_FOLDER]\skills\llm-tools\` and `.claude\skills\llm-tools\`
6. Sync to linked repos: prefer `sync.ps1 -execute` per target `promptsystem-sync.json`. If the target's `.devin` tree has unrelated pending changes not yet reviewed, `sync.ps1 -execute` would also apply those; in that case copy `model-pricing.json` (and `MODEL_INVENTORY.md` if regenerated) directly to each target's mirror and update that target's `promptsystem-sync.json` `last_sync` timestamp manually (regex-replace the ISO-8601 value; do not round-trip the whole file through `ConvertTo-Json`, it reformats unrelated fields)
7. Record the change in session `NOTES.md` Current Phase: model(s), old price, new price, effective date, source notice

### Verification

```powershell
python format-model-pricing.py --pricing-file "[SKILL_FOLDER]\model-pricing.json" --check
Get-Content -Raw "[SKILL_FOLDER]\model-pricing.json" | Test-Json
Select-String -Path "[SKILL_FOLDER]\model-pricing.json" -Pattern '"last_updated"'   # exactly 1 match, top of file
```
Expected: formatter reports `OK`, JSON parses, single `last_updated` key.

## Scenario 4: Model Removal

**When**: A model entry must be deleted entirely from the registry (vendor API returns 404 permanently, duplicate/erroneous entry, or explicit cleanup request). Rare — prefer Scenario 5 (disable) unless the entry is factually wrong or genuinely gone from all vendor surfaces.

### Procedure

1. **Check references before deleting** — grep the `model_id` across the registry:
   ```powershell
   Select-String -Path "[SKILL_FOLDER]\model-registry.json" -Pattern '"model":\s*"<model_id>"'                     # higher_than[].model references
   Select-String -Path "[SKILL_FOLDER]\model-registry.json" -Pattern '"generation_evidence":[^,}]*<model_id>'       # generation_evidence references (matches ">", ">=", "m >", "m >=" forms)
   ```
   Any match means another model's `generation` rung was derived using this model as evidence. Removing the referenced model does not retroactively invalidate the dependent `generation` value (ladder is append-only), but record the broken evidence chain in `PROBLEMS.md`
2. Remove the model object from `model-registry.json` `models[]`
3. Remove the corresponding entry from `model-pricing.json` `pricing.<provider>` and from `model-parameter-mapping.json` if it had a dedicated mapping entry
4. Remove test entries in `test-call-llm.py` and any `CSV_ROWS` entry in `update-model-inventory.py` if present
5. Reformat both JSONs (`format-model-registry.py`, `format-model-pricing.py`)
6. Regenerate `MODEL_INVENTORY.md` — the row disappears from Section 3.1 (and Section 3.2 if it was a Devin deviation row)
7. Run Gates 5, 6, 7, 9.4 (Gate 9.4 will show a reduced model count vs git HEAD; this is expected for a removal run — confirm the count delta equals the number removed)
8. Distribute and sync per Scenario 1 steps 4-5
9. Document in session `NOTES.md`: model ID, reason for removal, date, and any broken evidence chains found in step 1

### Verification

```powershell
Select-String -Path "[SKILL_FOLDER]\model-registry.json","[SKILL_FOLDER]\model-pricing.json" -Pattern '"<model_id>"'
# Expected: no matches in either file
Select-String -Path "[INVENTORY_FILE]" -Pattern '<model_id>'
# Expected: no matches
```

## Scenario 5: Model Discontinuation (Keep, Disable)

**When**: Vendor announces end-of-life but the model still answers API calls (deprecation window), or access was revoked for this organization, or the model is kept for historical reference only. The registry entry is preserved; only its visibility and usability change.

**Registry fields that encode discontinuation** (`model-registry.json`):

- **`status: "available"`**, `enabled: true` — normal, callable, appears in `MODEL_INVENTORY.md` Section 3.1
- **`status: "untested"`**, `enabled: false` — callable but not yet verified by `test-call-llm.py`; appears in Section 3.1
- **`status: "no_access"`**, `enabled: false` — vendor requires approval this org lacks (e.g., Trusted Access); appears in Section 3.1; this is an access restriction, not a vendor deprecation, so the `Deprecated` column shows `-`
- **`status: "deprecated"`**, `enabled: false` — vendor announced end-of-life, still callable until the stated date; appears in Section 3.1, `Deprecated` column shows `deprecated_date` and `retires_date`
- **`status: "legacy"`**, `enabled: false` — superseded model kept for historical/compatibility reference, no retirement date; appears in Section 3.1, `Deprecated` column shows `Legacy` (or `Legacy since [deprecated_date]` when known)
- **`status: "retired"`**, `enabled: false` — vendor fully sunset the model; registry keeps the historical record, but the row is EXCLUDED from Section 3.1 (`EXCLUDED_STATUS` in `update-model-inventory.py`)
- **`deprecated_date`** (`YYYY-MM-DD` or `YYYY-MM`, optional) — the date the VENDOR announced the retirement (the vendor's notice date, never the date this registry was edited); absent when no source states a date
- **`retires_date`** (`YYYY-MM-DD` or `YYYY-MM`, optional) — the date the vendor states API access ends; absent when unknown or not applicable (e.g. a `legacy` model with no announced end date)

### Procedure

1. Determine the correct target `status` from the list above:
   - Vendor gave a retirement date, still callable → `"deprecated"`, set `"deprecated_date"` to the vendor's notice date and `"retires_date"` to the vendor's stated shutdown date (both from the vendor deprecations page, e.g. Anthropic `A4` `https://platform.claude.com/docs/en/about-claude/model-deprecations`, OpenAI `O4` `https://developers.openai.com/api/docs/deprecations`; never the date this run happens to execute)
   - Vendor fully removed the model from the API → `"retired"`, `deprecated_date` optional (the row is hidden from Section 3.1 regardless)
   - Access revoked for this org only (model still exists for others) → `"no_access"` (no `deprecated_date`/`retires_date`: this is not a vendor deprecation)
   - Kept only for reference, no active deprecation notice → `"legacy"` (`deprecated_date` optional)
2. Set `"enabled": false` in `model-registry.json` for the model
3. Use `inventory_note` only for other annotations (e.g. `"Replacement: [MODEL_ID]"` when the vendor page states a recommended replacement) — never for the deprecation/retirement dates themselves, those are the structured fields in step 1
4. **Do not delete** the `model-pricing.json` or `model-parameter-mapping.json` entries — historical pricing stays queryable and other models' `generation_evidence` may still reference this model
5. **Do not change** `generation`, `generation_evidence`, or `higher_than` — the ladder is append-only and this model's rung remains valid history
6. Reformat `model-registry.json` with `format-model-registry.py`
7. Regenerate `MODEL_INVENTORY.md`:
   - `status: "deprecated" | "legacy" | "no_access" | "untested"` → row stays, `Deprecated` column shows the derived text (see field list above), `Notes` column shows `untested`/`no_access` only
   - `status: "retired"` → row disappears from Section 3.1 automatically
8. Run Gates 5, 5.4 (validates `deprecated_date`/`retires_date` format), 9.4 (validates the `Deprecated` column against the registry)
9. Distribute and sync per Scenario 1 steps 4-5
10. Document in session `NOTES.md`: model ID, old status → new status, `deprecated_date`, `retires_date`, vendor source/date

### Verification

```powershell
Select-String -Path "[SKILL_FOLDER]\model-registry.json" -Pattern '"model_id": "<model_id>".*"status": "<new_status>"'
# Expected: 1 match with enabled: false, and (for status deprecated) deprecated_date / retires_date present

# If status = retired, confirm it is hidden from inventory:
Select-String -Path "[INVENTORY_FILE]" -Pattern '<model_id>'
# Expected: no matches in Section 3.1 (may still appear in Document History text)

# Confirm the Deprecated column text matches the registry fields:
Select-String -Path "[INVENTORY_FILE]" -Pattern '<model_id>.*Deprecated'
```

## Common Verification Commands

### Formatter round-trip check (run after ANY scripted JSON write)

```powershell
python "[SESSION_FOLDER]\format-model-registry.py" --registry-file "[SKILL_FOLDER]\model-registry.json" --check
python "[SESSION_FOLDER]\format-model-pricing.py" --pricing-file "[SKILL_FOLDER]\model-pricing.json" --check
```
Expected: both report `OK: ... is in canonical layout`.

### Canonical vs mirror hash parity

```powershell
$files = @("model-registry.json","model-pricing.json","model-parameter-mapping.json","MODEL_INVENTORY.md")
foreach ($f in $files) {
  $a = (Get-FileHash "[SKILL_FOLDER]\$f").Hash
  $b = (Get-FileHash "[AGENT_FOLDER]\skills\llm-tools\$f").Hash
  "$f : $(if ($a -eq $b) {'OK'} else {'MISMATCH'})"
}
```

### JSON parse check

```powershell
Get-Content -Raw "[SKILL_FOLDER]\model-registry.json" | Test-Json
Get-Content -Raw "[SKILL_FOLDER]\model-pricing.json" | Test-Json
Get-Content -Raw "[SKILL_FOLDER]\model-parameter-mapping.json" | Test-Json
```
Expected: `True` for all three.

### Full gate run (any scenario that touched the registry structurally)

```powershell
pwsh -File "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode VerifyAll -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]"
```

## Document History

**[2026-11-25 07:50]**
- Scenario 5 and the discontinuation field list now use structured `deprecated_date` (vendor notice date) and `retires_date` (vendor shutdown date) registry fields instead of hand-typed `inventory_note` text; `inventory_note` is reserved for other annotations (e.g. recommended replacement model)
- Scenario 1 step 3 now scans the Anthropic (`A4`) and OpenAI (`O4`) vendor deprecations pages on every `FULL`/`PRICES` run, so a vendor discontinuation notice is caught automatically instead of requiring a manual ad hoc run
- Gate 5.4 validates `deprecated_date`/`retires_date` format; Gate 9.4 validates the new `MODEL_INVENTORY.md` `Deprecated` column against the registry

**[2026-11-24 09:35]**
- Initial creation: 5 scenarios (full update, provider update, price update, removal, discontinuation), registry status/enabled semantics list, common verification commands
