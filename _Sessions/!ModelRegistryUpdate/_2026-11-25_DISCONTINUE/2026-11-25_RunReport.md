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
- `inventory_note: "Deprecated 2026-11-25 (retires 2026-12-11)"`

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

- Registry bumped `_version` `1.15.0` → `1.15.1`, `_updated` `2026-11-18` → `2026-11-25`
- Six models set to `status: deprecated`, `enabled: false`, `inventory_note: Deprecated 2026-11-25 (retires 2026-12-11)`
- `model-pricing.json` `last_updated` set to `2026-11-25` (no price data changed)
- `MODEL_INVENTORY.md` regenerated: 124 Section 3.1 rows, Top rung G13 (2026-11-25)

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
- Each target's `promptsystem-sync.json` `last_sync` timestamp updated to `2026-11-25T06:48:47Z`
- Downstream repos were not committed because of pre-existing unrelated pending changes.

## Commit (TK-008)

- IPPS commit created: `chore(llm-tools): deprecate OpenAI models for 2026-12-11 shutdown`
- Unrelated workspace changes (`Docs/_INFO_HOW_DEVIN_WORKS.md`, `PromptSystemV4.7/skills/write-documents/TRANSLATION_RULES.md`, `PromptSystemV4.7/skills/write-documents/translation.py`) left uncommitted.

## Decisions log

- **[DECISION] Use `status: deprecated` instead of `retired`** — vendor notice gives a future retirement date (2026-12-11), so the models are still callable until then; `deprecated` is the correct SOP Scenario 5 status.
- **[DECISION] Update `model-pricing.json` `last_updated` to 2026-11-25** — no price data changed, but Gate 6 and Gate 9.4 require the date to match the run date.
- **[DECISION] Bump registry `_version` to `1.15.1`** — any canonical JSON write that changes content warrants a patch bump per semantic-versioning practice used in this session.
- **[DECISION] Use direct file copy + manual `last_sync` timestamp update instead of `sync.ps1 -execute`** — every downstream target repo has extensive unrelated pending changes; `sync.ps1 -execute` would have applied those unreviewed changes.
- **[DECISION] Do not commit downstream target repos** — the commit skill restricts commits to workspace repos; downstream sync targets are excluded unless explicitly requested.

