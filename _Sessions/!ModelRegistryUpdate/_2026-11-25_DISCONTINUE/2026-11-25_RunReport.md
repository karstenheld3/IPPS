# Run Report: OpenAI Model Discontinuation 2026-12-11

**Run**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-25_DISCONTINUE`
**Date**: 2026-11-25
**Mode**: DISCONTINUE
**Source notice**: Application Programming Interface (API) access ends 2026-12-11 for GPT-5, GPT-5 mini, GPT-5 nano, GPT-5 pro, o3, o3-pro.
**SOP**: Standard Operating Procedure (SOP) Scenario 5 "Model Discontinuation (Keep, Disable)"

## Baseline (before changes)

- **gpt-5** — name: GPT-5, status: available, enabled: true, inventory_note: -
- **gpt-5-mini** — name: GPT-5 Mini, status: available, enabled: true, inventory_note: -
- **gpt-5-nano** — name: GPT-5 Nano, status: available, enabled: true, inventory_note: -
- **gpt-5-pro** — name: GPT-5 Pro, status: untested, enabled: false, inventory_note: -
- **o3** — name: O3, status: untested, enabled: false, inventory_note: -
- **o3-pro** — name: O3 Pro, status: untested, enabled: false, inventory_note: -

## Target state

All six models set to:
- `status: "deprecated"`
- `enabled: false`
- `deprecated_date: "2026-06-11"` (vendor notice date, fetched live from OpenAI deprecations page)
- `retires_date: "2026-12-11"` (vendor API access end date)
- `inventory_note: "Replacement: [MODEL_ID]"` per the vendor page

## Reference check (TK-001)

References to the six target models remain intact in other models' `generation_evidence` and `higher_than` fields. Because the registry entries are preserved (only `status`/`enabled` changed), the append-only generation ladder is unaffected. Selected dependents:

- `gpt-5` used by:
  - `gpt-5-pro`, `gpt-5.2-pro`, `gpt-5.4`, `gpt-5.4-pro`, `gpt-5.5`, `gpt-5.5-pro`
  - `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-6-luna`, `gpt-6-sol`, `gpt-6.1-sol`, `gpt-6.1-terra`
  - `claude-opus-4-7`, `claude-opus-4-8`, `claude-opus-5`, `claude-haiku-5-5`, `claude-sonnet-5-5`
  - `deepseek-flash`, `deepseek-v4-flash`, `deepseek-v4-pro`, `gemini-3.8-flash`, `gemini-4-argon`, `grok-4.6`, `kimi-k3`, `gpt-5-search-api`
- `gpt-5-mini` used by: `gpt-5`, `gpt-5-search-api`
- `gpt-5-nano`: no external references
- `gpt-5-pro` used by:
  - `gpt-5.4`, `gpt-5.6-luna`, `gpt-6-luna`
  - `claude-opus-4-7`, `claude-opus-4-8`, `claude-haiku-5-5`
  - `deepseek-flash`, `deepseek-v4-flash`, `deepseek-v4-pro`, `gemini-3.8-flash`, `grok-4.6`, `kimi-k3`
- `o3` used by:
  - `o3-pro`, `o3-deep-research`, `o4-mini`, `o4-mini-deep-research`
  - `gpt-5.2`, `gpt-5.3-codex`, `claude-sonnet-4-6`
  - `gemini-3-flash-preview`, `gemini-3.1-flash-lite`, `gemini-3.1-pro-preview`, `gemini-3.5-flash-lite`, `gemini-3.6-flash`
  - `glm-5.3-flash`, `grok-4.5`, `kimi-k2.6`
- `o3-pro` used by:
  - `gpt-5.2`, `gpt-5.3-codex`, `o3-pro`
  - `claude-sonnet-4-6`
  - `gemini-3-flash-preview`, `gemini-3.1-pro-preview`, `gemini-3.6-flash`
  - `glm-5.3-flash`, `grok-4.5`, `kimi-k2.6`

No broken evidence chains. `generation`, `generation_evidence`, and `higher_than` were not changed.

## Changes applied (TK-002..TK-004)

- Registry bumped `_version` `1.15.0` → `1.16.0`, `_updated` `2026-11-18` → `2026-11-25`
- Six models set to `status: deprecated`, `enabled: false`, `deprecated_date: 2026-06-11`, `retires_date: 2026-12-11`
- `inventory_note` replaced with vendor-stated replacements (e.g. `Replacement: gpt-6.1-sol`)
- `model-pricing.json` `last_updated` set to `2026-11-25` (no price data changed)
- `MODEL_INVENTORY.md` regenerated with new `Deprecated` column after `Released`: 124 Section 3.1 rows, Top rung G13 (2026-11-25)

## Verification results (TK-005)

- `format-model-registry.py --check`: OK
- `format-model-pricing.py --check`: OK
- Gate 5: PASS (132 models, 0 unexpected unmatched prefixes)
- Gate 5.3: PASS (132 pricing entries: context_window_k = floor(registry context_window / 1000))
- Gate 5.4: PASS (132 registry release_date values valid, 0 DOM conflicts)
- Gate 6: PASS (last_updated=2026-11-25)
- Gate 7: PASS
- Gate 9.4: PASS (124 models compared against git HEAD)

## Distribution (TK-006..TK-007)

- `.devin` and `.claude` mirrors updated (hash parity OK)
- Downstream targets received direct copy because each repo has unrelated pending changes:
  - `e:\dev\KarstensWorkspace\.devin\skills\llm-tools\`
  - `e:\dev\USTVA\.devin\skills\llm-tools\`
  - `e:\dev\Lana-V1\.agent\skills\llm-tools\`
  - `e:\dev\Lana-V1-Dev\.devin\skills\llm-tools\`
  - `e:\dev\Hera-V1-Dev\.devin\skills\llm-tools\`
  - `e:\dev\Hera-V1\.agent\skills\llm-tools\`
  - `e:\dev\Hera-V1\dist\.agent\skills\llm-tools\`
- Each target's `promptsystem-sync.json` `last_sync` timestamp updated to `2026-11-25T08:13:00Z`
- Downstream repos were not committed because of pre-existing unrelated pending changes.

## Commit (TK-008)

- IPPS commit `5a4bf13`: `chore(llm-tools): deprecate OpenAI models for 2026-12-11 shutdown` (2026-11-25 07:45 run)
- IPPS commit `d2aff16` (HEAD): `feat(llm-tools): add deprecated_date/retires_date registry fields and MODEL_INVENTORY Deprecated column` (2026-11-25 07:55 schema/workflow update)
- Unrelated workspace changes (`Docs/_INFO_HOW_DEVIN_WORKS.md`, `PromptSystemV4.7/skills/write-documents/TRANSLATION_RULES.md`, `PromptSystemV4.7/skills/write-documents/translation.py`) left uncommitted.

## Decisions log

- **[DECISION] Use `status: deprecated` instead of `retired`** — vendor notice gives a future retirement date (2026-12-11), so the models are still callable until then; `deprecated` is the correct SOP Scenario 5 status.
- **[DECISION] Update `model-pricing.json` `last_updated` to 2026-11-25** — no price data changed, but Gate 6 and Gate 9.4 require the date to match the run date.
- **[DECISION] Bump registry `_version` to `1.16.0`** — the schema/workflow change introducing structured `deprecated_date`/`retires_date` fields and the inventory `Deprecated` column is a minor-version bump per semantic-versioning practice used in this session.
- **[DECISION] Use structured `deprecated_date`/`retires_date` fields instead of free-text `inventory_note`** — vendor notice dates belong in typed registry fields; `inventory_note` is reserved for other annotations such as replacement model IDs. This was applied retroactively to this run during the 2026-11-25 07:55 schema update.
- **[DECISION] Use direct file copy + manual `last_sync` timestamp update instead of `sync.ps1 -execute`** — every downstream target repo has extensive unrelated pending changes; `sync.ps1 -execute` would have applied those unreviewed changes.
- **[DECISION] Do not commit downstream target repos** — the commit skill restricts commits to workspace repos; downstream sync targets are excluded unless explicitly requested.

## Post-distribution verification (this turn)

- Re-ran `format-model-registry.py --check` → OK
- Re-ran `format-model-pricing.py --check` → OK
- Re-ran `verify-and-distribute-registry.ps1 -Mode Gate567` → PASS (Gates 5, 5.3, 5.4, 6, 7)
- Re-ran `verify-and-distribute-registry.ps1 -Mode Gate94` → PASS (124 models, 124 inventory rows)
- Canonical vs `.devin`/`.claude` mirror hash parity → OK for `model-registry.json`, `model-pricing.json`, `model-parameter-mapping.json`, `MODEL_INVENTORY.md`
- Downstream target file parity → OK for all 7 paths across 6 repos
- Corrected downstream `promptsystem-sync.json` `last_sync` timestamps from `2026-11-25T07:06:34Z` to `2026-11-25T08:13:00Z` to record the final direct-copy distribution
- `git -C e:/dev/IPPS status --short` shows canonical llm-tools files committed; only unrelated workspace changes remain uncommitted

