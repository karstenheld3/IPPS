# NOTES: Model Registry Update

**Doc ID**: MDLRGUP-NOTES

Permanent session for updating LLM model registry, pricing, and parameter mapping JSONs.

## Purpose

Fetch current model data from Anthropic and OpenAI provider websites, update canonical JSON files in `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/`, and distribute to all target locations.

## Key Paths

- **Workflow Template**: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` (replaces former `[WORKSPACE_FOLDER]/update-model-registry.md`)
- **Reusable Session Scripts**:
  - `match-epoch-eci.py` — Downloads Epoch ECI CSV and matches registry models to score and 95% interval; lists `unmatched`, `new_models` (from run DOM files), `missing_metadata`; reads `released[]` of the DOM files (`released_in_dom`, `new_model_releases`, `release_conflicts`)
  - `update-model-inventory.py` — Regenerates `MODEL_INVENTORY.md` Section 3.1 (Generation, ECI Score, Items, Context, Efforts, prices, Value, Notes; sorted Generation desc, Model asc) and Section 3.2 (Devin Model Deviations); `Top rung` line
  - `verify-and-distribute-registry.ps1` — Deterministic runner for Gates 1, 2, 5, 6, 7, 9, 9.4, `VerifyAll`, and Phase 9 distribution
  - `layer-generation-ladder.py` — Append-only generation layering (insert-only per run; `--bootstrap` used once on 2026-11-02); regression test `test-layer-generation-ladder.py` (8 cases, NFR-01)
  - `format-model-registry.py` — Re-serializes `model-registry.json` to the 1-line-per-entry layout (`--check` for verify-only). Run after every scripted registry write; never write the registry with `json.dump(indent=N)` or `ConvertTo-Json`
  - `format-model-pricing.py` — Re-serializes `model-pricing.json` to the 1-line-per-model layout (`--check` for verify-only). Run after every scripted pricing write
- **Procedures**: `SOPS.md` (this folder) — 5 scenarios: full update, individual provider update, individual price update, model removal, model discontinuation (status/enabled semantics)
- **Canonical JSONs**: `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/` (since 2026-10-29; was `skills/llm-evaluation/` with a replica in `skills/llm-transcription/`)
  - `model-registry.json`
  - `model-pricing.json`
  - `model-parameter-mapping.json`
- **Canonical MODEL_INVENTORY.md**: `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/MODEL_INVENTORY.md` (since 2026-10-29; was `skills/write-documents/`)
- **Artifacts**: This session folder (screenshots, DOM extracts, transcriptions)
- **Distribution targets**: `.devin/skills/llm-tools/` (JSONs, `test-call-llm.py`, `MODEL_INVENTORY.md`); no other skill replicas exist

## Command Interpretation

`/session-load prepare new update` (or a similar command) means exactly these steps, then STOP (no prompt of the generated file is executed):
1) Create the new update folder `_[DATE]_[RUN_MODE]` with subfolders (`_agentwork/`)
2) Prepare the PROMPTS file `_agentwork/_PROMPTS_01-MdlInv-[RUN_MODE].md` from `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`
3) Verify the PROMPTS file
4) STOP

## Current Phase

**[2026-11-25 07:55]** Built deprecation tracking into the schema and workflows (user: "think hard how we can build that into our workflows"). New registry fields `deprecated_date` (vendor notice date) and `retires_date` (vendor shutdown date), migrated off `inventory_note` free text for `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3`, `o3-pro` (corrected to the real OpenAI notice date `2026-06-11`, fetched live from `https://developers.openai.com/api/docs/deprecations`, not the 2026-11-25 run date used in the earlier `inventory_note`), `claude-sonnet-4-5-20250929`, and the 3 `kimi-k2.7*`/`kimi-k2.6` deprecated entries. Added `inventory_note: "Replacement: [MODEL_ID]"` for the 6 OpenAI models from the same vendor page. Registry `1.16.0`. New `MODEL_INVENTORY.md` column `Deprecated` after `Released` (`update-model-inventory.py` `deprecated_cell()`); `Notes` column no longer repeats `Status deprecated|legacy`. `verify-and-distribute-registry.ps1`: Gate 5.4 validates the new fields' date format, Gate 9.4 validates the `Deprecated` column header and per-row value. `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`: added OpenAI `O4` deprecations-page DOM extraction (Prompt 2, mirrors Anthropic `A4`), Field semantics bullet, Phase 5.1-5.3 now writes `deprecated_date`/`retires_date` for newly deprecated models from the vendor page. `SOPS.md` Scenario 5 rewritten around the structured fields; Scenario 1 notes the `A4`/`O4` scan. Gates 5.4 and 9.4 PASS (132 models, 124 inventory rows). Distributed to `.devin`, `.claude`, and all 6 downstream repos (direct copy, same unrelated-pending-changes workaround as the discontinuation run). Side finding logged as `MDLRGUP-PR-0013`: Prompt 4's transcription step still calls the now-deprecated `gpt-5-mini`.

**[2026-11-25 07:45]** OpenAI discontinuation notice applied: `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3`, `o3-pro` changed to `status: "deprecated"`, `enabled: false`, with `inventory_note: "Deprecated 2026-11-25 (retires 2026-12-11)"`. Registry bumped to `1.15.1`, `_updated: 2026-11-25`; pricing `last_updated` set to `2026-11-25`; `MODEL_INVENTORY.md` regenerated (124 Section 3.1 rows, Top rung G13). Gates 5, 5.3, 5.4, 6, 7, 9.4 PASS. Distribution: `.devin` and `.claude` mirrors updated; downstream targets `KarstensWorkspace`, `USTVA`, `Lana-V1`, `Lana-V1-Dev`, `Hera-V1-Dev` (incl. `Hera-V1\.agent` and `Hera-V1\dist\.agent`) received the 3 changed files directly and their `promptsystem-sync.json` `last_sync` timestamps were updated. Downstream repos were not committed because each has unrelated pending changes. Run folder: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-25_DISCONTINUE`.

**[2026-11-24 11:02]** Second full `sync.ps1 -execute` run to all configured downstream repos after `-diff` preview. Applied 2 modified files per target: `rules/agent-behavior.md`, `rules/core-conventions.md`. One file skipped on `Hera-V1\dist\.agent`: `skills/llm-tools/llm-tools-selftest.py` (never_overwrite). Hera-V1 `.agent` via its own config had 0 changes (already synced via Hera-V1-Dev config). All target `promptsystem-sync.json` `last_sync` timestamps updated.

**[2026-11-24 10:39]** Full `sync.ps1 -execute` run to all configured downstream repos after `-diff` preview: KarstensWorkspace `.devin`, USTVA `.devin`, Lana-V1 `.agent`, Lana-V1-Dev `.devin`, Hera-V1-Dev `.devin`, Hera-V1 `.agent` and `Hera-V1\dist\.agent` (via Hera-V1-Dev config), and Hera-V1 `.agent` again via its own config. Applied 3 modified files per target: `workflows/transcribe.md`, `skills/llm-tools/transcription/transcribe-image-to-markdown.py`, `skills/llm-tools/transcription/TRANSCRIPTION.md`; `model-pricing.json` was already in sync from the earlier direct copy. One file skipped on `Hera-V1\dist\.agent`: `skills/llm-tools/llm-tools-selftest.py` (never_overwrite). All target `promptsystem-sync.json` `last_sync` timestamps updated.

**[2026-11-24 09:29]** `model-pricing.json` reformatted to canonical 1-line-per-model layout (`format-model-pricing.py` added to session). Removed duplicate `last_updated` key that had been introduced by the earlier edit (kept top value `2026-11-24`). Deleted the `_v01` backup files; session policy now: no versioned backup files on routine price/registry updates (DD-25). Data unchanged; `MODEL_INVENTORY.md` not regenerated because prices are identical. Mirrored the reformatted file to `.devin/skills/llm-tools/` and `.claude/skills/llm-tools/`. Downstream sync bypassed for the full `.devin` tree to avoid propagating unrelated pre-existing changes in `.devin/workflows/transcribe.md`; instead, `model-pricing.json` was copied directly to KarstensWorkspace, USTVA, Lana-V1, Lana-V1-Dev, Hera-V1-Dev, Hera-V1 (and its `Hera-V1\dist\.agent` target), and each target's `promptsystem-sync.json` `last_sync` was updated. OpenAI-BackendTools, PRXL/src, and LLM-Research do not include `skills/llm-tools/model-pricing.json` in their trees.

**[2026-11-24 08:41]** OpenAI `gpt-5.6-sol` prices updated to standard pricing effective 2026-12-01 ($5.00/$0.50/$30.00 per 1M tokens; promotional pricing $4.00/$0.40/$20.00 retired). `model-pricing.json` `last_updated` added (required by `update-model-inventory.py`); unverified `long_context` block removed to match `gpt-6.2-sol` structure. `gpt-6.2-sol` already matched the stated standard pricing ($2.00/$0.10/$10.00). `MODEL_INVENTORY.md` regenerated (124 rows, Top rung G13, value for `gpt-5.6-sol` recalculated to 3.5). Backups: `PromptSystemV4.7/skills/llm-tools/model-pricing_v01.json`, `MODEL_INVENTORY_v01.md`. Mirrored to `.devin/skills/llm-tools/` and `.claude/skills/llm-tools/`. Cross-repo sync executed: KarstensWorkspace, USTVA, Lana-V1, Lana-V1-Dev, Hera-V1-Dev (and its Hera-V1\.agent and Hera-V1\dist\.agent targets) each received 2 modified files; OpenAI-BackendTools, PRXL/src, LLM-Research, Hera-V1 had no changes.

**[2026-11-18 17:55]** `Released` column added before `Notes` in Sections 3.1 and 3.2 of `MODEL_INVENTORY.md` (DD-24, user request). Registry `1.15.0`: `release_date` is `YYYY-MM-DD` or `YYYY-MM`, `release_date_assumed` retired (46 dates cut to the month, 86 keep the day; backup `_backup/2026-11-18_Released_before_model-registry.json`). Template: DOM extracts carry `released[]` (Prompts 2, 3), Prompt 5 reconciles and writes `release_corrections[]`, Prompt 6 writes `release_date` and runs new Gate 5.4, Prompt 7 prints `Released`. Scripts: `update-model-inventory.py`, `match-epoch-eci.py` (`released_in_dom`, `release_conflicts`), `layer-generation-ladder.py` (month-only ordering), `verify-and-distribute-registry.ps1` (Gates 5.4 and 9.4). INFO `LLMCAPCLS-IN01` Section 5.8, SPEC FR-14, DD-13, IG-07. Tests: ladder 8/8, Gates 5, 5.2, 5.3, 5.4, 6, 7, 9.4 and Gate 9 PASS, DOM conflict test (Gate 5.4 FAIL then PASS). Not committed; Lana-V1 and `.claude` copies not updated; first run with real `released[]` data is the next update run.
**[2026-11-18 16:30]** Rung renamed Depth -> Generation (user decisions GEN-01 option 2, GEN-02 option 1, GEN-03 option 1; sequence `_agentwork/_PROMPTS_01-MdlGen-DepthToGeneration.md`, findings in `_agentwork/__CARD_MDLGENLBL-Findings.md`). Labels `G01`-`G13`, registry `1.14.0` keys `generation`, `generation_evidence`, `generation_estimated`, `higher_than`, scripts `layer-generation-ladder.py` and `test-layer-generation-ladder.py`, edges file `[DATE]_Generation-Edges.json`, SPEC `_SPEC_MDLRGUP-MDLINVNTRY-01_GenerationLadder.md`. Rung values unchanged (124 models). Gate 9.4 and Gate 9 PASS. History entries below keep the old names (`D[n]`, `depth`). Not committed; `.claude` not rebuilt; Lana-V1 config copy still on 1.13.3 keys until the next run with `-IncludeExternal`.
**[2026-11-18 08:28]** 2026-11-18 PRICES run completed. Run folder: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-18_PRICES`. All 7 prompts executed. Added 3 OpenAI models (`gpt-6.2-astra` D12, `gpt-6.2-sol` D11, `gpt-6.2-astra-law` D12 no_access). Registry `1.13.3` now has 132 models, MODEL_INVENTORY.md 124 Section 3.1 rows, Top rung D13. Independent spot check (6 models: Anthropic, OpenAI) found zero differences. VerifyAll PASS. Commits: IPPS `7be8d05` (llm-tools PRICES run), Lana-V1 `da59ae7` (config update).
**[2026-11-17 17:55]** Follow-up: added Devin-visible alias models `deepseek-v4-flash` (legacy alias to `deepseek-flash`) and `kimi-k2.7` (display name for `kimi-k2.7-code`) after user provided Devin model-picker screenshots. Registry `1.13.2` now has 129 models, MODEL_INVENTORY.md 121 Section 3.1 rows, Top rung D13. Depth ladder inserted 2 models (0 squeezed, 0 cycles). VerifyAll PASS. Commits: IPPS `ee53115` (canonical alias models), IPPS `3a351fb` (distribute to .devin), Lana-V1 `c6138b3` (config alias models).
**[2026-11-17 17:05]** 2026-11-17 NEWMODEL run completed. Run folder: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-17_NEWMODEL`. All 7 implementation prompts executed (Prompt 1 bootstrap already done). Gates 1 PASS, 2 SKIPPED, 5 PASS, 5.2 PASS, 5.3 PASS, 6 PASS, 7 PASS, 9 PASS, 9.4 PASS. Top rung D13, MODEL_INVENTORY.md 119 Section 3.1 rows. 8 target models API untested (DEEPSEEK_API_KEY and MOONSHOT_API_KEY missing). Commits: IPPS `ba59c1f` (llm-tools NEWMODEL), IPPS `d8526b1` (model-update scripts/template/.devin), Lana-V1 `f01795d` (config update). Independent spot check found zero differences for DeepSeek/Kimi prices; no systematic defect.
**[2026-11-17 16:10]** DeepSeek and Kimi integration implemented (user: "continue"; DD-16..19 taken as recommendation 1). Canonical files changed (uncommitted): registry (8 models, `snapshot`, `point_version`, `max_output` int guard), pricing (`deepseek`, `moonshot`, `off_peak_factor`, `context_window_k` = floor), mapping (`reasoning_effort` max, thinking toggle), `call-llm.py`, `call-llm-batch.py`, `find-workers-limit.py`, `evaluation/analyze-costs.py`, `MODEL_INVENTORY.md` (119 rows). Session scripts patched: `match-epoch-eci.py`, `layer-depth-ladder.py`, `update-model-inventory.py`, `verify-and-distribute-registry.ps1`. Template now 9 prompts (DOM part A = Prompt 2, part B = Prompt 3). Run folder `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-17_NEWMODEL` (Epoch match, ChangeSet). Gates 1, 2 (skipped), 5, 5.2, 5.3, 6, 7, 9.4 PASS. Not done: live API tests (no keys), distribution to `.devin` and Lana-V1, commit. `test-layer-depth-ladder.py` TC-01..03 fail identically at git HEAD (stale snapshot, see `PROBLEMS.md`).
**[2026-11-17 15:15]** Session reloaded. User request: integrate all DeepSeek and Kimi models into the model update, explore, test, propose template changes, max 10 prompts. Research and sandbox tests done, no canonical file changed. INFO: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\T03_MDLPRVEXT_DeepSeekKimiIntegration_2026-11-17\_INFO_MDLRGUP-MDLPRVEXT-01_DeepSeekKimiIntegration.md`. Result: 8 models (2 DeepSeek, 6 Kimi), template 8 → 9 prompts (Prompt 2 split), 9 defects `DF-01..09`, decisions `DD-16..19` open (recommendation 1 each), blocker: no `DEEPSEEK_API_KEY` / `MOONSHOT_API_KEY` in the keys file. Side finding: pricing `context_window_k` drifts from registry `context_window` (proposed `MDLRGUP-PR-0009`).
**[2026-11-16 13:58]** Open items settled (user: DD-01..05 all option 1). DD-01: `verify-and-distribute-registry.ps1` Gate 2 now SKIPS when `ChangeSet.json` has `_run_mode: NEWMODEL`; documented in the prompts template. DD-02: `gpt-6-cyber > gpt-6-astra` re-read with Playwright on `https://openai.com/index/introducing-gpt-6-cyber` (text "outperforms GPT-6 Astra on most cyber tasks" confirmed). DD-03: **REMINDER 2026-12-01**: first run after this date refreshes `gemini-4-carbon` prices to `$4/$20` (cached `$0.20`). DD-04: PR-0001, PR-0002 deferred with triggers. DD-05: OCR stays deferred. Distribution state unchanged (no JSON changed).
**[2026-11-11 21:00]** 2026-11-11 NEWMODEL run completed in chat (no prompts file; no DOM extracts, Gate 2 not applicable). Registry `1.12.2`: added `claude-fable-5-2`, `claude-mythos-5-2`, `gemini-4-carbon`, `gpt-6-cyber`, `gpt-6-astra-law`; 71 ECI scores refreshed; Top rung D13; Gates 5, 6, 7, 9.4, 9 PASS. OCR models deferred, `chat-latest` excluded. Run folder: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-11_NEWMODEL`. Open items `MDLRGUP-PR-0003..0006` in `PROBLEMS.md`.
**[2026-11-11 12:55]** Session reloaded. User request: scan for new models, include the new GLM OCR model, watch comparable OCR models. Read-only scan done, no JSON changed: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-11_NEWMODEL\2026-11-11_NewModelScan.md`. New text models: `claude-fable-5-2`, `claude-mythos-5-2` (pricing page only), `gemini-4-carbon`, `gpt-6-cyber`, `gpt-6-astra-law`, `chat-latest`. `glm-ocr` already registered 2026-11-02 (release date wrong: 2026-02-02; not chat-callable, endpoint `/api/paas/v4/layout_parsing`). Comparable OCR: Mistral OCR 4.1 / OCR 3 (provider not in registry; `DD-05` open), open-weights OXR, TeleOCR, PaddleOCR-VL, DeepSeek-OCR-2 (no first-party price). Next: decision `DD-15` (OCR scope), then NEWMODEL run.
**[2026-11-02 14:23]** Fixed prompts-instance placement: template `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` placed the generated instance in the run-folder root as `_PROMPTS_[DATE]_ModelInventoryUpdate.md` (violates `agent-behavior.md` File Placement and PRMT-NM-01/FT-10). Now `[RUN_FOLDER]\_agentwork\_PROMPTS_01-MdlInv-[RUN_MODE].md`. Upstream: `write-prompts.md` Step 2 default location changed from session folder to `_agentwork/`. Current run instance moved to `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-02_PRICES\_agentwork\_PROMPTS_01-MdlInv-PRICES.md` (not yet executed).
**[2026-11-02 14:14]** User rejected the 6-step chain limit (high instruction-following models run up to 50 prompts; 6-step cap floods files). Changed PRMT-SC-04 to max 10 implementation prompts per file (checkpoints excluded, continuation in next numbered file); PRMT-SQ-04 checkpoint interval from Items plus final checkpoint per file; PRMT-ST-04 reasoning modes mixed within run budget; PRMT-ST-05 density = Items; frontmatter required for multi-prompt files; effort values add `max`. Files: `PROMPTS_GUIDES.md`, `PROMPTS_RULES.md`, `PROMPTS_CHECKS.md`, `PROMPTS_ROBUSTNESS_GUIDES.md`, `PROMPTS_EXAMPLE_01-SelfContainedSequence.md`, `PROMPTS_TEMPLATE.md`, `workflows/write-prompts.md` in `[PROMPTSYSTEM_FOLDER]`. Next: mirror to `.devin` (robocopy /MIR), commit.
**[2026-11-02 13:37]** Run prepared (Prompt 1 Bootstrap executed): `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-02_PRICES\_PROMPTS_2026-11-02_ModelInventoryUpdate.md` (06 prompts, `glm-5.2` high 1M, PRICES, LADDER, 5 providers, no screenshots); run cards in `_2026-11-02_PRICES\_agentwork\`. Next: execute Prompt 01 in a `glm-5.2` session, one prompt per turn.
**[2026-11-02 13:37]** `DD-13 1` (user) + `/go`: SP01 implemented (details: `T02/PROGRESS.md` Done 2026-11-02). Registry `1.12.0` with depth ladder (top D12, 92 models, 7 estimated), inventory regenerated, Gate 9.4 PASS, FR-12 consumers updated, mirrored to `.devin`. Next: commit, then Prompt 1 Bootstrap for `glm-5.2` (high, 1000k, PRICES).
**[2026-11-02 13:27]** Session reloaded to prepare a template run with `glm-5.2`. State found: `DD-10` option 3 (depth ladder), `DD-11`, `DD-12` decided; `_SPEC_MDLRGUP-MDLINVNTRY-01_DepthLadder.md [MDLRGUP-MDLINVNTRY-SP01]` written (T02, untracked); `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` rewritten to the ladder pipeline (v0 kept as `_PROMPTS_ModelInventoryUpdate_TEMPLATE_v0.md`). **Implementation not started**: `layer-depth-ladder.py` missing; `update-model-inventory.py`, `verify-and-distribute-registry.ps1` have no ladder code; `model-registry.json` still `1.11.0` (no `depth`, `eci_ci`, `deeper_than`); registry and 20 `llm-tools` files uncommitted (template Prompt 1 stops on uncommitted registry). Run preparation blocked; decision `DD-13` presented in chat.
**[2026-11-02 11:46]** Session reloaded. User rejects the ECI-band letter as capability metric (Opus 5.5 `26-A` above Fable 5 `26-B`; late-2026 models enter `A`). Request: propose 3 improvement options for a two-axis metric (reasoning depth, single-shot workload) that a prompt-writing agent can use to segment work and set prompt explicitness. Proposal presented in chat as `DD-09`; no files changed. Supersedes the open `DD-02..05` framing if accepted.
**[2026-10-29 15:40]** Skill merge (session `_2026-10-29_UnifyLlmToolsSkill`, `LLMTOOLS-IN01`): `llm-evaluation`, `llm-transcription`, `llm-computer-use` became `skills/llm-tools/`. Canonical JSONs and `MODEL_INVENTORY.md` now in `llm-tools/` root; `update-model-inventory.py` (paths, heading `### 3.1 API Models (llm-tools registry)`) and `verify-and-distribute-registry.ps1` (Distribute + Gate 9 targets) updated; `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` placeholders `[SKILL_FOLDER]`, `[INVENTORY_FILE]`, `[TRANSCRIPTION_SCRIPT]` and Prompt 9 paths updated. Next run must pass `-SkillFolder [PROMPTSYSTEM_FOLDER]\skills\llm-tools -InventoryFile [PROMPTSYSTEM_FOLDER]\skills\llm-tools\MODEL_INVENTORY.md`.
**[2026-10-29 14:50]** Fixed `model-registry.json` layout regression: commit `e6139f1` (14:36, v1.11.0 capability-label pass) rewrote the registry with an indented `json.dump`, expanding 118 lines to 2836 (one key per line). Root cause: a since-deleted `.tmp_` script used `indent=2`. Restored via new `format-model-registry.py` (100 models, 53 prefixes, 164 lines; data round-trip identical), mirrored to `.devin`, hashes equal. Template Prompts 5 and 6 now call the formatter after registry writes.
**[2026-10-29 14:37]** xAI/Grok provider integration completed across pipeline: `model-registry.json` (8 Grok models + 12 prefixes), `model-pricing.json` (xAI pricing section), all 5 Python scripts (`call-llm.py`, `call-llm-batch.py`, `find-workers-limit.py`, `analyze-costs.py`, `test-call-llm.py`), and `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` (X1-X3 extraction steps, example section). Fixed batch dispatch bug where Google/xAI fell through to Anthropic branch. Z.AI tests 7/7 PASSED; Google 5/8 (gemini-3.8-flash timeouts); xAI untested (no `XAI_API_KEY`).
**[2026-10-29 14:30]** `DD-01` (b-variant), `DD-06..08` decided and applied: `model-registry.json` 1.11.0, `MODEL_INVENTORY.md` with ECI-band labels, `Comp 26` column, 92 + 4 rows, Gate 9.4 PASS. **P5 remainder gated on `DD-02..05`** (WF method, profile, Devin data, provider scope).
**[2026-10-28 20:22]** P1-P4 done (`60 / 60 min` net 1 AWH budget complete).
- **Plan**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_agentwork\__STRUT_MDLINVNTRY.md [MDLRGUP-MDLINVNTRY-STRUT]` (`P1`, `P3`, `P4` `[x]`; `P2` waiting for `[ACTOR]` reply on `DD-01..05`; `P5` gated)
- **Research Summary & Decisions (`DD-01..05`)**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\T02_MDLINVNTRY_ReliableModelInventory_2026-10-28\_INFO_MDLRGUP-MDLINVNTRY-01_Summary.md [MDLRGUP-MDLINVNTRY-IN01]` (Section 5)
- **Recurring Update Prompts Template (`P3-D1`)**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`
- **Completed Update Runs**:
  - **[2026-11-02 PRICES]**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-11-02_PRICES` (14 models added across OpenAI, xAI, Z.AI; 0 standard price changes; Top rung D12; Gates 1-9.4 PASS)
  - **[2026-10-28 PRICES]**: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-10-28_PRICES` (23 models added across OpenAI, Anthropic, Google Gemini, Z.AI; 12 price/long-context updates; 90 models matched against Epoch ECI CSV; `model-registry.json` `1.10.1`, `model-pricing.json`, and `MODEL_INVENTORY.md` updated and mirrored to `.devin`; Gates 1-9.4 PASS)
- **Open items** (2026-11-02): `DD-04` (Devin data in inventory) and `DD-05` (provider scope) undecided, current state unchanged; EC-4 citations for specialized Apex models pending (see `T02/PROGRESS.md` To Do)

## Key Decisions

- **[2026-11-24] DD-25** (user request): routine price/registry updates do NOT produce versioned backup files (no `_vNN` suffixes in canonical skill folders). Git history is the rollback mechanism. Any agent creating `_v01` backups must delete them and record this decision.
- **[2026-11-18] DD-24** (user request): the inventory column `Released` shows `YYYY-MM-DD`, or `YYYY-MM` when no source prints the day; the registry stores the same precision, `release_date_assumed` is retired (SPEC DD-13, INFO Section 5.8)
- **[2026-11-02 14:26] DD-14 = 2** (user: "entire update chain must be run by prompts file"): Phase 9.3 external distribution runs unattended inside the prompts file, no confirmation gate. External target corrected from non-existent `e:\Dev\Lana-V1\config`, `e:\Dev\Lana-V2\config` (silent no-op since 2026-09-05, Lana copies stuck at registry 1.9.0) to `e:\Dev\Lana-V1\.agent-data\config` (git-tracked runtime config); `verify-and-distribute-registry.ps1` now fails on missing target folder/file instead of skipping. Final checkpoint commits the 3 JSONs in repo `e:\Dev\Lana-V1` by explicit path
- **[2026-11-02 13:37] DD-13 = 1** (user): implement the depth ladder (SP01) before the first ladder run; run executes with `glm-5.2` (high, 1000k)
- **[2026-11-02] DD-10 = option 3** (user): capability as append-only ordinal depth ladder `D1`, `D2`, ... with evidence kinds E1-E6, plus measured Items axis; replaces year-letter labels, ECI bands, Comp, WF, behavior profiles. Supersedes `DD-01`; absorbs `DD-02`, `DD-03` (`LLMCAPCLS-IN01` lines 16, 341)
- **[2026-11-02] DD-11 closed**: `claude-fable-5` and `claude-fable-5-1` recorded above `claude-opus-5-5` from Anthropic model-selection guidance; ladder top `D12` (`LLMCAPCLS-IN01` line 385)
- **[2026-11-02] DD-12 approved**: `MDLRGUP-MDLINVNTRY-SP01` carries `LLMCAPCLS-IN01` Sections 2, 4, 5 as requirements; `/write-impl-plan` follows (`LLMCAPCLS-IN01` line 386)
- **[2026-10-29 14:17] DD-01 = b-variant, DD-06 = 1, DD-07 = 1, DD-08 = A-Z** (user): `YY-L` kept; letter = Epoch ECI band against `anchor(YY) = 170 + 15 * (YY - 26)` (5 ECI per letter, A-Z); `Comp YY` column = same band against the comparison year (`year(today)` from May 1, else previous year); every text model not `retired` listed; one `WF` column (`2.0 * 2^(-(170 - band) / 10)`) plus `Efforts`. Former R2/R3/R5 removed. Details: `T02/NOTES.md` Key Decisions, `LLMCAPCLS-IN01` Sections 2-6
- `DD-02`, `DD-03` absorbed by `DD-10`; `DD-04`, `DD-05` still open (`DD-01..05 presented 2026-10-28 20:22`):
  - `DD-02` (Work per prompt): recommended `c` (Model-agnostic fixed limits without WF, scored `13/15`) | runner-up `a` (ECI-band → HWH table, scored `12/15`) | `e` (UC → HWH, `10/15`) | `b` (METR 80% + fallback, `7/15`) | `d` (Keep `YY-L` formula, `6/15`)
  - `DD-03` (Behavior profile): recommended `a` (Drop profiles and ledger; use `Notes` column for observations only) | `b` (Keep profiles and ledger)
  - `DD-04` (Environment data): recommended `a` (Remove `Devin cost` and Devin-only rows from `MODEL_INVENTORY.md`; keep in `windsurf-model-registry.json`) | `b` (Keep in `MODEL_INVENTORY.md`)
  - `DD-05` (Inventory scope): recommended `a` (Anthropic, OpenAI, Google Gemini, Z.AI) | `b` (Add xAI, DeepSeek, Mistral, Moonshot) | `c` (Current 3 providers)

## Topic Registry

**Global topics** (registered in ID-REGISTRY.md):
- `MDLRGUP` - Model Registry Update (this session; parent topic for nested IDs) - 2026-08-30
- `MDLBHVPRM` - Model Behavioral Parameters (eagerness and instruction-following benchmarks) - 2026-10-19
- `LLMCAPCLS` - LLM Capability Classes (year-letter labels; under review by MDLINVNTRY) - 2026-10-28
- `MDLOCRBMK` - OCR Benchmarks for Model Inventory: practical OCR scoring, JPG material limits, and DPI optimization for transcription workflows - 2026-12-07

**Subtopics** (session-local):
- `MDLINVNTRY` - Model Inventory Reliability: source-backed inventory, lean TASKS/PROMPTS planning method, recurring inventory update template (nested as MDLRGUP-MDLINVNTRY)
- `MDLPRVEXT` - Model Provider Extension: onboarding DeepSeek and Kimi (Moonshot) into the recurring update (nested as MDLRGUP-MDLPRVEXT)
- `MDLOCRBMK` - OCR Benchmarks for Model Inventory: practical OCR scoring, JPG material limits, and DPI optimization (nested as MDLRGUP-MDLOCRBMK)

## Topic Folders

- **T01_MDLBHVPRM_BehavioralParameterBenchmarks_2026-10-19** - Research benchmarks for eagerness and instruction_following model parameters
- **T02_MDLINVNTRY_ReliableModelInventory_2026-10-28** - Audit of inventory values (`IN03`), reliable sources per field (`IN04`), work-per-prompt options (`IN05`), and synthesis + `DD-01..05` (`IN01`, `IN02`)

- **T03_MDLPRVEXT_DeepSeekKimiIntegration_2026-11-17** - DeepSeek and Kimi onboarding: scope, sandbox tests, script defects, template changes, decisions `DD-16..19` (`IN01`)
- **T04_MDLOCRBMK_OCRBenchmarks_2026-12-07** - OCR benchmarks for model inventory: practical OCR scoring, JPG material limits, and DPI optimization for transcription workflows

## Related External Design

- KarstensWorkspace `_Sessions\_!AINewsResearch\NOTES.md` "Model and Hardware Tiers" (2026-10-25) and `_INFO_AINWSRCH-MODELTIER-01_GenerationTiering.md`: time-independent model tier record (Vendor generation, Universal Class UC-1..5, Epoch ECI band with snapshot date, generation equivalent). QS-12: no Artificial Analysis scores for tiering. Candidate replacement for the `YY-L` scheme (DD-01)
- KarstensWorkspace `_Sessions\_!AINewsResearch\_PROMPTS_AI-News-Research_TEMPLATE.md`: exemplar for the run-folder prompts template (STRUT P3)

## Migration History

**[2026-08-30]** Restructured from in-skill workflow to workspace-level workflow.
- Moved `update-model-registry.md` from `skills/llm-evaluation/` to workspace root
- Moved `model-sources/` artifacts from `skills/llm-evaluation/model-sources/` to this session
- Deleted `model-sources/` from both DevSystemV4.2 and .devin

## Significant Prompts Log

[2026-11-25 07:39] User reloaded the session and forwarded an OpenAI discontinuation notice, asking to disable the listed models everywhere, create a new run, write a tasks plan, and execute with /go.
```text
@[/session-load] E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

work this in and disable these models everywhere. see sop for how to update, create a new run, @[/write-tasks-plan]

and @[/go] execute it
---

We're writing with a reminder that API access to the following models will end on December 11, 2026:
GPT-5
GPT-5 mini
GPT-5 nano
GPT-5 pro
o3
o3-pro
To avoid any disruption, we recommend migrating to the replacement models here before the shutdown date.
```

[2026-11-24 08:33] User reloaded the session and forwarded an OpenAI pricing reminder, asking to update OpenAI prices everywhere and run sync to other repos
````text
/session-load E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

Update OpenAI prices everywhere and run sync to other repos

---
I'm reaching out with a reminder about GPT-5.6 Sol pricing. The promotional pricing introduced on August 21 will remain available through November 30, 2026.

Starting December 1, standard pricing for GPT-5.6 Sol will be $5 per million input tokens, $0.50 per million cached input tokens, and $30 per million output tokens.*

We recommend evaluating GPT-6.2 Sol for your workloads. Its Standard pricing is $2 per million input tokens, $0.10 per million cached input tokens, and $10 per million output tokens.*

If you have any questions, feel free to reach out on the OpenAI Developer Forum.

*Prices shown are for Standard processing  with up to 272,000 input tokens. Account-specific terms may apply.
````

[2026-11-18 13:56] User reloaded the session and asked to fact-check all context window size values and effort levels in MODEL_INVENTORY.md
````text
/session-load E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

I want you to @[/fact-check] all context window size values and effort levels in
@[e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\MODEL_INVENTORY.md:L1-L205]
````

[2026-11-17 13:58] User reloaded the session and asked to integrate DeepSeek and Kimi models into the model update (explore, test, propose template changes, max 10 prompts, INFO for the changes)
````text
/session-load E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

I want to integrate all DeepSeek and Kimi models

into the model update. explore how to do this, make some tests and propose changes that we have to do to _PROMPTS_ModelInventoryUpdate_TEMPLATE.md

I want the PROMPTS file to not exceed 10 prompts

/write-info for proposed changes
````

[2026-11-02 11:46] User reloaded the session, rejected the ECI-band capability metric, and asked for 3 improvement options (propose only)
````text
/session-load E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

In the last session output we have many problems:

MODEL_INVENTORY.md L1-L205

E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

I think the benchmark we use is not accurate.

Example:
Claude Opus 5.5 does not think as deep as claude fable 5. Why is it then ranked above Fable 5?

Weaker models that are released after September now jump into the "A" tier, leaving older but stronger models behind.

What we want is a combined metric for reasoning depth and for single-shot workload completion. So 2 questions:
- How deep can a model understand a task? For example Opus models can understand problems way deeper than Sonnet models,
- How many tasks in a single prompt can a model keep in mind and finish with reliable accuracy?

Think hard, read verything we have and then propose changes.

The goal is to have a reliable tool (model inventory) for a prompt writing agent to assess and partition work into promot series. If a target model cant understand a problem as deep as another target model, the work must be segmented in smaller parts to achieve the same reasoning depth. Also the prompts must be written more explicitly because the target model will maybe not infer all implicitly available information from the prompt. At the same time, overwhelming the target model with too much detail might also be a problem.

So how to navigate this problem space?

Think really hard and propose 3 improvement options.
````

[2026-10-29 14:01] User reloaded the session with three `MODEL_INVENTORY.md` problems and asked for a proposal (no edits yet); T02 to be updated afterwards
````text
/session-load E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

MODEL_INVENTORY.md L1-L153

Problems:

1. Not granular enough spread (for 2026 only B-E)
2. I'm missing older models like gpt-5-nano which are still operational
3. We need next to "Label" a column "Comp" (Comparison) which maps everything to the current year. Year wrapping in the "Comp" column should happen on 2026-05-01. The "Comp" column would only hold 26-* labels as of now.

Think hard what must be changed and propose edits

I also want this to be updated:
E:\dev\IPPS\_Sessions\!ModelRegistryUpdate\T02_MDLINVNTRY_ReliableModelInventory_2026-10-28
````

[2026-10-29 14:08] User added an in-house measured reference for model capability
````text
Here I have tested model capabilities. you can take this as a comparable reference:
e:\Dev\LLM-Research
````
Reference content: `e:\Dev\LLM-Research\_Sessions\_2026-03-05_TabularDataFormatsForLLMs\01_CSVScaleLimits\_INFO_01_CSVScaleLimits-TestResults.md [TBLF-IN02]` Section 5.1 (20 configurations, confirmed CSV extraction row limits per model and effort, May 2026) and `_INFO_02_CSVScaleLimits-Findings.md [TBLF-IN03]`

[2026-10-28 18:45] User reopened the session after the LLMCAPCLS rewrite; set four goals and asked for a 1 AWH STRUT
````text
/session-load E:\dev\IPPS\_Sessions\!ModelRegistryUpdate\

MODEL_INVENTORY.md is full of unreliable information and assumptions
review also
TASKS_GUIDES.md
PROMPTS_GUIDES.md

Goals:
1. We must find a workable solution for agentic work planning in TASKS and PROMPTS files.
2. I want these files to be as general purpose as is needed to be used with any agent or agentic environment.
3. inventory and instructions should not be over-engineered and not consume unnecessary tokens
4. We need reliable sources so that we can use a prompts template that is used to write a prompts file with full instructions to update all model inventories. Like here e:\Dev\KarstensWorkspace\_Sessions\_!AINewsResearch\_PROMPTS_AI-News-Research_TEMPLATE.md  Each run should get its own folder.

Then think hard what is needed to reach the goal. Use deep-research.md and write-template.md and other prompt system workflows

/write-strut for 1 AWH
````
