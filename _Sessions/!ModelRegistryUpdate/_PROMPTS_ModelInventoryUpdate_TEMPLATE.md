---
intended_model: [MODEL]
context_window_size: [CONTEXT_WINDOW_SIZE]
effort: [EFFORT]
prompt_system: IPPS
---

<!-- PROMPTS TEMPLATE
Filename: _PROMPTS_ModelInventoryUpdate_TEMPLATE.md
Instance naming: _PROMPTS_01-MdlInv-[RUN_MODE].md
Location: [SESSION_FOLDER]\_PROMPTS_ModelInventoryUpdate_TEMPLATE.md (template); [RUN_FOLDER]\_agentwork\_PROMPTS_01-MdlInv-[RUN_MODE].md (generated instance)
Specification: [SESSION_FOLDER]\T02_MDLINVNTRY_ReliableModelInventory_2026-10-28\_SPEC_MDLRGUP-MDLINVNTRY-01_GenerationLadder.md [MDLRGUP-MDLINVNTRY-SP01]; design in [SESSION_FOLDER]\_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01] (= [DESIGN_INFO])
Previous version: _PROMPTS_ModelInventoryUpdate_TEMPLATE_v1.md (9 prompts sized for G09+; superseded 2026-12-07 by this 10-prompt layout sized for G06)

Purpose: Self-contained recurring pipeline to refresh model-registry.json, model-pricing.json, model-parameter-mapping.json, and MODEL_INVENTORY.md from provider Document Object Model (DOM) tables read with Playwright, Epoch Capabilities Index (ECI) scores with confidence intervals, OpenOCR and FlowX optical character recognition (OCR) benchmarks, vendor capability statements (generation ladder edges), and the observation ledger (Items). All run artifacts live in a datestamped run folder.

Sizing (PROMPTS_GUIDES.md Section 1g) for the weakest supported executor, Generation G06 at High effort:
- Effective rung G06 = step-level explicitness; Items 5 = at most 5 numbered items per prompt; at most 2 hand-edited canonical files per prompt (script outputs such as format-model-registry.py, layer-generation-ladder.py, update-model-inventory.py, distribution copies, and run-folder artifacts do not count)
- Checkpoint after every prompt: each prompt ends with a deterministic gate or validity check in its last item and in Verify; Prompt 10 is the final /verify checkpoint. Judgement output (Prompt 6 vendor research) is re-checked by Prompt 7 item 2 (stop on missing release_date or uc_class) and by Prompt 9 item 2 (layering rejects incomplete higher_than items)
- Scope guard strict in every prompt (G06 models such as glm-5.2 carry `scope guard strict`)
- Context: each prompt reads at most the three readable run cards, one design section, and its own inputs; no prompt reads [DESIGN_INFO] in full or re-reads files read by an earlier prompt
- Accepted deviations from PROMPTS_RULES.md: 1) no separate Verification Checkpoint prompts (PRMT-SQ-04), because the user fixed the sequence at 10 prompts; the gate in each prompt's last item is the checkpoint and Prompt 10 runs /verify and /fix; 2) no `prompt-protocol.py` start/end calls (PRMT-SC-03, SC-07, SC-08), because this pipeline has no STRUT or progress ledger; the run-folder artifacts and the Findings card carry the state, and every prompt is idempotent

Run modes ([RUN_MODE]):
- FULL: Prompts 2-10 (all providers in [TARGET_PROVIDERS], screenshots, capability evidence, JSON updates, tests, layering, inventory, distribution incl. Lana-V1, Final Checkpoint)
- PRICES: Prompts 2, 3, 4, 6 (if [CAPABILITY_SCHEME] = LADDER), 7, 8, 9, 10; excludes Prompt 5 (screenshots)
- NEWMODEL: onboarding of [TARGET_MODELS]; Prompts 2 and 3 for affected providers only (a DOM prompt without an affected provider is removed), 4, 6, 7, 8, 9, 10; Prompt 5 only when [INCLUDE_SCREENSHOTS] = YES

Run folder structure:
- [RUN_FOLDER] = [SESSION_FOLDER]\_[DATE]_[RUN_MODE]\ (e.g., e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-12-07_PRICES\)
- [RUN_FOLDER]\_agentwork\_PROMPTS_01-MdlInv-[RUN_MODE].md - generated prompt sequence (without Prompt 1 Bootstrap)
- [RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md - findings card and Partition Observations ledger
- [RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md - hang-safety and Playwright robustness card (banned commands, expected runtimes, agent tool limits)
- [RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md - Fails card (command failures and hangs, "Never again" list)
- [RUN_FOLDER]\_agentwork\__CARD_00-Rules.md - card 00: Field semantics, Generation ladder invariants, Standing constraints
- [RUN_FOLDER]\[DATE]_Anthropic-Pricing-DOM.json, [DATE]_Anthropic-ModelIDs-DOM.json - Anthropic (A1-A4)
- [RUN_FOLDER]\[DATE]_OpenAI-Standard-DOM.json, [DATE]_OpenAI-Batch-DOM.json, [DATE]_OpenAI-Compare-DOM.json - OpenAI (O1-O4; O3 and O4 share the Compare file)
- [RUN_FOLDER]\[DATE]_Google-Pricing-DOM.json, [DATE]_Google-Models-DOM.json - Google Gemini (G1-G3)
- [RUN_FOLDER]\[DATE]_ZAI-Pricing-DOM.json, [DATE]_ZAI-Models-DOM.json - Z.AI (Z1-Z2)
- [RUN_FOLDER]\[DATE]_xAI-Pricing-DOM.json, [DATE]_xAI-Models-DOM.json - xAI Grok (X1-X3)
- [RUN_FOLDER]\[DATE]_DeepSeek-Pricing-DOM.json, [DATE]_DeepSeek-Models-DOM.json - DeepSeek (D1-D3)
- [RUN_FOLDER]\[DATE]_Moonshot-Pricing-DOM.json, [DATE]_Moonshot-Models-DOM.json - Moonshot Kimi (M1-M3)
- [RUN_FOLDER]\[DATE]_Devin-Models-DOM.json - Devin models page (DV1): rows of every tab plus `promotions[]`; input of Section 3.2 Devin Model Deviations
- [RUN_FOLDER]\[DATE]_eci-leaderboard.csv, [DATE]_Epoch-ECI-Match.json - Epoch ECI CSV and per-model score + 95% interval match (when [CAPABILITY_SCHEME] = LADDER)
- [RUN_FOLDER]\[DATE]_openocr_rankings.csv, [DATE]_openocr_engines.csv, [DATE]_openocr_models.csv, [DATE]_flowx_gauge_models.csv, [DATE]_OCR-Match.json - OCR benchmark sources and per-model match report (every run; display data, never ladder evidence)
- [RUN_FOLDER]\[DATE]_Generation-Edges.json - new-model metadata (release_date, uc_class), `release_corrections[]`, `devin_only[]`, edge-case outcomes (higher_than candidates, ties, E6 estimates, unresolved)
- [RUN_FOLDER]\[DATE]_GenerationLadder.log - layer-generation-ladder.py output (inserted rungs, squeezes, rejected edges, contradictions)
- [RUN_FOLDER]\[DATE]_ChangeSet.json - Phase 5.0 change set (newRegistryIds, newPricingIds, changedPricingIds, contextChecks, contextUnverified)
- [RUN_FOLDER]\[DATE]_screenshots\ and [RUN_FOLDER]\[DATE]_*.md - screenshot archive and stitched transcriptions (when [INCLUDE_SCREENSHOTS] = YES)
- [RUN_FOLDER]\[DATE]_RunReport.md - Phase 10 report (13 sections)
- Legacy [SESSION_FOLDER]\model-sources\ is a read-only archive; never write into it

Reusable session scripts in [SESSION_FOLDER] (behavior is defined by the script and [DESIGN_INFO] Section 5.3; prompts call them, never re-implement them):
- match-epoch-eci.py - Epoch CSV download and match (eci_score, eci_ci_low, eci_ci_high, unmatched[], new_models[], released_in_dom, new_model_releases{}, release_conflicts[]); `ExplicitNameMap` maps rolling aliases (Prompt 4)
- match-ocr-benchmarks.py - OpenOCR and FlowX fetch, four dated CSVs, `[DATE]_OCR-Match.json`; `--write-registry` merges `ocr` objects ([DESIGN_INFO] Section 5.9) (Prompts 4 and 7)
- format-model-registry.py - canonical 1-line-per-entry layout; `--check` verifies only. Never write model-registry.json with json.dump(indent=N) or ConvertTo-Json (Prompts 7, 9)
- layer-generation-ladder.py - insert-only layering ([DESIGN_INFO] Section 2.4); never `--bootstrap` (Prompt 9)
- update-model-inventory.py - regenerates [INVENTORY_FILE] Sections 3.1 and 3.2 with the columns of [DESIGN_INFO] Section 5.2, the OCR legend, and the `Top rung` line; never edit [INVENTORY_FILE] by hand (Prompt 9)
- verify-and-distribute-registry.ps1 - modes Gate1, Gate2, Gate55, Gate567 (Gates 5, 5.2, 5.3, 5.4, 5.5, 6, 7), Gate94, Distribute (Phase 9 + Gate 9), VerifyAll; Gate 9.4 compares `generation` against git HEAD, so the registry is committed before each run
- test-layer-generation-ladder.py, test-ocr-gates.py - regression tests; run after any change to the layering script, the OCR cell renderer, or Gate 5.5 (Prompt 10)

Field semantics (single definition; every extraction, check, and inventory column uses exactly these meanings; a field without an entry here must not be written):
- `context_window` = TOTAL context window (input plus output) as printed on the vendor model page; never derived, never copied from another model or an earlier run. Rounded on one page (`1M`) and exact on another: use the exact count and record both pages; DeepSeek prints only `1M` = `1000000`
- `max_output` = max output tokens as printed; integer in every `model_id_startswith[]` row (a `null` crashes `call-llm.py`); vendor prints none = documented assumption in `vision._note`
- `context_window_k` (pricing file) = floor(registry `context_window` / 1000), `null` when the registry value is `null`; never typed from a vendor page (Gate 5.3)
- Time-of-day prices (DeepSeek): `input_per_1m`, `cached_per_1m`, `output_per_1m` = PEAK price, `off_peak_factor` = ratio; the DOM file keeps both
- Rolling alias (`deepseek-flash`): registry `snapshot` = vendor `MODEL VERSION`; a changed `snapshot` is a RunReport Section 4 event; `point_version` groups one generation for layering; `generation` never changes
- `release_date` (column `Released`, DD-24): `YYYY-MM-DD` when a vendor page, release note, or announcement prints the day, `YYYY-MM` when only the month is printed; never an Epoch date, run date, or family-head date. Every DOM file has a top-level `released[]` of `{model_id, released, source_url, raw_text}` (`released` = `YYYY-MM-DD`, `YYYY-MM`, or `null`). A day refines a month of the same month; another month is a correction with a page source and a RunReport Section 4 line ([DESIGN_INFO] Section 5.8)
- `deprecated_date`, `retires_date`, `status` (column `Deprecated`): from the vendor deprecations pages only (Anthropic A4, OpenAI O4), never [DATE]; a key is absent when its page prints no date; `status` becomes `deprecated` the first time a model appears on a deprecations page; `inventory_note` may carry `Replacement: [MODEL_ID]`, never the dates
- `ocr` (column `OCR`): inline object per text model from `match-ocr-benchmarks.py` only; never typed, never copied from a sibling; schema, provenance, and `absent_reason` per [DESIGN_INFO] Section 5.9.4
- Every sourced field of EVERY registry model on a page read in this run is compared with that page; a differing value is corrected in the same run and listed in RunReport Section 4
- Cross-source conflict that the page does not decide: `[SESSION_FOLDER]\PROBLEMS.md` entry, keep the old value, never guess
- Verification is machine-checked wherever a gate compares two values; a manual-only check does not count as verified
- `Value` (DD-20, [DESIGN_INFO] Section 5.6): generated star score of `0.8 * In USD + 0.2 * Out USD` within the rung; Devin multipliers no longer exist (DD-21)
- Devin Model Deviations (DD-22, [DESIGN_INFO] Section 5.7): DV1 tables render by JavaScript, so every tab is clicked; the `.md` endpoint has empty tables but complete prose (promotions); Section 3.2 lists only Devin models without a registry match or with a different In, Cache read, or Out price (tolerance 0.5%); the credits tab is not used

Placeholder registry:
- [MODEL] - executing model ID from MODEL_INVENTORY.md (Generation G06 or higher, e.g. glm-5.2, claude-opus-5)
- [CONTEXT_WINDOW_SIZE] - model context window (e.g., 200k, 1M)
- [EFFORT] - effort level (low | medium | high | xhigh | max); plan High for G06 models
- [WORKSPACE_FOLDER] - workspace root (e.g., e:\dev\IPPS)
- [PROMPTSYSTEM_FOLDER] - canonical PromptSystem folder (e.g., e:\dev\IPPS\PromptSystemV4.7)
- [AGENT_FOLDER] - active agent folder (e.g., e:\dev\IPPS\.devin)
- [SKILL_FOLDER] - [PROMPTSYSTEM_FOLDER]\skills\llm-tools (holds the model JSONs)
- [INVENTORY_FILE] - [PROMPTSYSTEM_FOLDER]\skills\llm-tools\MODEL_INVENTORY.md
- [DESIGN_INFO] - [SESSION_FOLDER]\_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md (Section 2.2 evidence kinds, 2.6 edge cases EC-1 to EC-9, 5.2 columns, 5.3 scripts and gates, 5.7 Devin, 5.8 Released, 5.9 OCR)
- [SOURCES_INFO] - [SESSION_FOLDER]\T02_MDLINVNTRY_ReliableModelInventory_2026-10-28\_INFO_MDLRGUP-MDLINVNTRY-04_SourcesPerField.md (source rules per field: 1 context window, 2 max output, 3 effort levels, 4 prices, 5 release date, 6 capability evidence, 9 Google extraction)
- [SESSION_FOLDER] - [WORKSPACE_FOLDER]\_Sessions\!ModelRegistryUpdate
- [RUN_FOLDER] - [SESSION_FOLDER]\_[DATE]_[RUN_MODE]
- [RUN_MODE] - FULL | PRICES | NEWMODEL
- [DATE] - run date YYYY-MM-DD
- [TARGET_PROVIDERS] - providers in scope (Anthropic, OpenAI, Google, Z.AI, xAI, DeepSeek, Moonshot, Devin); `Devin` included by default for FULL and PRICES, for NEWMODEL only when named
- [TARGET_MODELS] - model IDs for NEWMODEL, ALL otherwise
- [INCLUDE_SCREENSHOTS] - YES | NO (YES for FULL)
- [CAPABILITY_SCHEME] - LADDER | NONE (DD-10 option 3)
- [TOTAL_PROMPTS] - prompts in the generated instance after excluding Bootstrap and removing conditional prompts (09 for FULL, 08 for PRICES, 06-08 for NEWMODEL)
- [VENV_PYTHON] - shared Python (e.g., e:\dev\.tools\llm-venv\Scripts\python.exe)
- [KEYS_FILE] - API keys file (e:\dev\.tools\.api-keys.txt)
- [TRANSCRIPTION_SCRIPT] - [AGENT_FOLDER]\skills\llm-tools\transcription\transcribe-image-to-markdown.py

Load-based partition (PRMT-SC-07; G06, Items 5, max 2 hand-edited canonical files, one heavy workflow per prompt):
- Prompt 1 Bootstrap (~15k tokens, 4 items): parameters, run folder, cards, generated instance
- Prompt 2 DOM part A (~30k, 5 items): Gate 1; Anthropic A1-A4, OpenAI O1-O4, Google G1-G3 (Playwright, heavy)
- Prompt 3 DOM part B (~30k, 5 items): Z.AI, xAI, DeepSeek, Moonshot (Playwright, heavy)
- Prompt 4 Devin DOM + benchmark matches (~25k, 5 items): Devin DV1 tabs (Playwright, heavy), Gate 2, Epoch match, OCR match (scripts, light)
- Prompt 5 Screenshots and transcription (~40k, 4 items, conditional): Gates 3-4
- Prompt 6 Vendor research (~30k, 4 items, conditional): new-model metadata, release corrections, edge cases EC-1 to EC-5 (Playwright, judgement, heavy)
- Prompt 7 Registry update (~30k, 4 items, 1 canonical file): change set, registry fields, OCR merge, Gate 5.5
- Prompt 8 Pricing and mapping (~20k, 3 items, 2 canonical files): Gates 5-7 in full
- Prompt 9 Tests, layering, inventory, report (~35k, 5 items, 2 hand-edited files): Gate 8, Gate 9.4, RunReport
- Prompt 10 Distribution and Final Checkpoint (~35k, 5 items): Gate 9, VerifyAll, regression tests, spot check, commit

Conditional prompts:
- Prompt 2 (part A: Anthropic, OpenAI, Google) and Prompt 3 (part B: Z.AI, xAI, DeepSeek, Moonshot): remove a prompt when none of its providers is in [TARGET_PROVIDERS]; a kept prompt keeps only the items of target providers plus its closing item
- Prompt 4 is never removed; its Devin item is removed when `Devin` is not in [TARGET_PROVIDERS], its Epoch item when [CAPABILITY_SCHEME] = NONE
- Prompt 5: remove when [INCLUDE_SCREENSHOTS] = NO
- Prompt 6: remove when [CAPABILITY_SCHEME] = NONE; Prompt 7 then writes no capability fields and Prompt 9 skips the layering; existing `generation` values stay
- After removal, renumber the remaining prompts and every Prompt Marker `[ NN / [TOTAL_PROMPTS] ]`

CRITICAL - Manual execution only:
- One prompt per turn, user review at each gate; the agent never executes several prompts in one response (PRMT-EX-01, PRMT-EX-02)
- The **STOP.** marker ends every prompt

Generation ladder invariants (every prompt that touches model-registry.json):
- `generation` is written once by layer-generation-ladder.py and never edited by hand or by any other step; the only permitted change is `generation_estimated: true` -> measured (MDLRGUP-MDLINVNTRY-IG-01, IG-02)
- A `higher_than` entry needs `model`, `kind` (E1 | E4), `source`, `accessed` (YYYY-MM-DD), `statement` (quote); without all five the layering script and Gate 9.4 reject it (IG-03)
- Silence from the named source is a tie, never a judgment edge (MDLRGUP-MDLINVNTRY-DD-04)
- Vendor pages are read with Playwright. Epoch ECI is the only benchmark that creates ladder edges; OpenOCR and FlowX are display-only OCR sources ([DESIGN_INFO] Section 2.2). Never use Artificial Analysis, LMArena, gap-to-frontier, aggregators, or model recollection (QS-12)

Standing constraints (copied into `__CARD_00-Rules.md`; every prompt from Prompt 2 on references this section):
- File writes stay inside the paths the prompt names; never write into [SESSION_FOLDER]\model-sources\; [AGENT_FOLDER] changes only through Distribute in Prompt 10
- Re-running a prompt must not corrupt state: overwrite run-folder artifacts cleanly, keep JSON updates idempotent, skip outputs that exist and pass their check
- Hang safety: commands per `agent-behavior.md` Terminal Hang Prevention (supervised runner for network, script, and test commands); banned commands and expected runtimes in `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`; no command waits for stdin, a pager, or an unbounded child
- Playwright: viewport 1920x1080; dismiss cookie and modal overlays; expand "All models", "View more", "Show all", "Expand" before reading tables; max 2 attempts per URL, second failure = `[SESSION_FOLDER]\PROBLEMS.md` entry with the URL, continue with the next source; isolated `browser.newContext()` on concurrent navigation; `browser_close` at the end of every prompt that opened a page
- Runtime check: before each command state the expected seconds and check the "Never again" list in `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`; while it runs read the `ALIVE` lines in the runner log and end it only on a hang verdict, never for its runtime; after it compare with `elapsed=`; on KILLED, ERROR, unexpected exit, or elapsed above both 3x expected and expected + 30 s, write a Fails card entry at once, fix the root cause, continue (a finished slow command is never re-run); same failure twice in one prompt: stop with a `[SESSION_FOLDER]\PROBLEMS.md` entry naming the Fails entry ID
- Findings card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`: read `## Unresolved` at prompt start; before the STOP report append one Partition Observations line and file every glitch with title, severity, expected, actual, root cause, resolution, prevention; also record URL redirects, DOM selector changes, Devin tab row counts, the Epoch fallback, OCR row-count deviations, corrected sourced values, price changes, new effort methods, API test failures, squeezes, contradictions, and silent-source ties (inputs for the RunReport)
- Filing: command failure or hang -> Fails card; other glitch -> Findings card; a deferred problem or a prompt stopped by a repeated failure -> `[SESSION_FOLDER]\PROBLEMS.md` entry naming the card entry

Context management:
- PRICES and NEWMODEL (~200k tokens over all prompts) run in one session when [CONTEXT_WINDOW_SIZE] >= 400k; otherwise start a fresh session before Prompt 7; every output of Prompts 2-6 is on disk in [RUN_FOLDER]
- FULL: start a fresh session before Prompt 7 when context exceeds 50% of [CONTEXT_WINDOW_SIZE]
- A prompt never re-reads a large file that an earlier prompt already read in the same session; it reads the named JSON keys only

Remove template-instruction XML comments (this block, Conditional comments, and the EXAMPLE block at the end) when instantiating _PROMPTS_01-MdlInv-[RUN_MODE].md; keep the opening load-grouping comment and the 1-sentence commentary comment under each ## Prompt N heading (PRMT-FT-04, PRMT-SC-05, PRMT-SC-07).
-->

<!-- Model: [MODEL] (effort: [EFFORT], context: [CONTEXT_WINDOW_SIZE]); sized for Generation G06 at High: step-level explicitness, Items 5, max 2 hand-edited canonical files and one heavy workflow per prompt, gate checkpoint at the end of every prompt, scope guard strict. Load grouping (PRMT-SC-07): the 10 phases of the model inventory update partitioned into [TOTAL_PROMPTS] prompts so Playwright DOM scraping, screenshot transcription, benchmark matching, vendor edge research, JSON updates, layering, API testing, and distribution each stay within one run budget. -->

## Prompt 1 - Bootstrap: Detect Context, Create Run Folder and Cards, Generate Instance

<!-- Detects [RUN_MODE] and [DATE], creates [RUN_FOLDER] with the four run cards, and instantiates _PROMPTS_01-MdlInv-[RUN_MODE].md. -->

```
01-MdlInv-[RUN_MODE] [ 01 / 10 ] - P3-Bootstrap Detect run parameters, initialize run folder and cards, and generate prompts instance

Session: `[SESSION_FOLDER]`
Working folder: `[SESSION_FOLDER]`

Read `[SESSION_FOLDER]\NOTES.md` (Key Decisions), `[SESSION_FOLDER]\_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` (template comment block and all prompts), and `[SESSION_FOLDER]\_agentwork\__CARD_MDLINVNTRY-Robustness.md` (when it exists). Treat earlier conversation as compacted. Step P3-Bootstrap.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 1 Bootstrap.

Goal: a run folder with four run cards and a ready-to-run prompts instance; no JSON in `[SKILL_FOLDER]` changes.

1. Resolve the parameters and check the registry:
   - Paths: `[WORKSPACE_FOLDER]`, active `[PROMPTSYSTEM_FOLDER]` (e.g., `PromptSystemV4.7`), `[AGENT_FOLDER]` (`.devin`), `[SKILL_FOLDER]`, `[INVENTORY_FILE]`, `[DESIGN_INFO]`, `[SOURCES_INFO]`
   - `[DATE]` from request metadata; `[RUN_MODE]` (default `PRICES` unless the user names another); `[TARGET_PROVIDERS]` (FULL and PRICES: `Anthropic, OpenAI, Google, Z.AI, xAI, DeepSeek, Moonshot, Devin`; NEWMODEL: providers of `[TARGET_MODELS]`, plus `Devin` only when named); `[TARGET_MODELS]`; `[INCLUDE_SCREENSHOTS]` (`YES` for FULL, else `NO`); `[CAPABILITY_SCHEME]` (NOTES.md `DD-10`, default `LADDER`)
   - `git status --porcelain -- "[SKILL_FOLDER]\model-registry.json"` must be empty (Gate 9.4 compares `generation` with git HEAD); not empty: stop and report
2. Create `[RUN_FOLDER]` and `[RUN_FOLDER]\_agentwork\`; when `[INCLUDE_SCREENSHOTS] = YES` also `[RUN_FOLDER]\[DATE]_screenshots\` with subfolders `Anthropic-Pricing`, `Anthropic-ModelOverview`, `Anthropic-Deprecations`, `OpenAI-Standard`, `OpenAI-Batch`, `OpenAI-Compare`, `OpenAI-Deprecations`, `Google-Pricing`, `Google-Models`, `ZAI-Pricing`, `ZAI-Models`, `xAI-Pricing`, `xAI-Models`, `DeepSeek-Pricing`, `Moonshot-Pricing`, `Moonshot-Models`
3. Create the four run cards in `[RUN_FOLDER]\_agentwork\`:
   - `__CARD_MDLRGUP-Robustness.md` = copy of `[SESSION_FOLDER]\_agentwork\__CARD_MDLINVNTRY-Robustness.md`; when that file is missing, build it from `[AGENT_FOLDER]\skills\terminal-robustness\ROBUSTNESS_CARD_SKELETON.md` (section "Robustness card") and `[AGENT_FOLDER]\skills\terminal-robustness\DevinCascade\ROBUSTNESS_CARD_TEMPLATE.md`, add expected runtimes for Playwright pages, `match-epoch-eci.py`, `match-ocr-benchmarks.py`, `test-call-llm.py`, and `verify-and-distribute-registry.ps1`, and save a copy as the session card for later runs
   - `__CARD_MDLRGUP-Fails.md` from the skeleton section "Fails card" (`## Never again`, `## Entries`)
   - `__CARD_00-Rules.md` = sections `## Field semantics`, `## Generation ladder invariants`, and `## Standing constraints` copied verbatim from the template comment block, placeholders resolved
   - `__CARD_MDLRGUP-Findings.md` with `# Findings Card: MDLRGUP ([DATE] [RUN_MODE])`, `## Partition Observations` (first line: Bootstrap), `## Unresolved`, `## Resolved`
4. Generate `[RUN_FOLDER]\_agentwork\_PROMPTS_01-MdlInv-[RUN_MODE].md` from the template: exclude Prompt 1; remove conditional prompts and items per the template section "Conditional prompts"; resolve every `[PLACEHOLDER]`; strip template-instruction XML comments but keep the opening load-grouping comment and the 1-sentence comment under each prompt heading; renumber the Prompt Markers up to `[TOTAL_PROMPTS]`

/write-prompts

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- File writes only inside `[SESSION_FOLDER]`; do NOT run DOM extraction or modify any file in `[SKILL_FOLDER]`
- Re-running: reuse an existing `[RUN_FOLDER]`, create only missing cards, and overwrite `_PROMPTS_01-MdlInv-[RUN_MODE].md`
- Hang safety: commands per `agent-behavior.md` Terminal Hang Prevention; bans and expected runtimes in `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md` once item 3 created it
- Runtime check: per the template section "Standing constraints" line "Runtime check"; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md` once item 3 created it

Verify: `[RUN_FOLDER]` exists; the four cards exist in `[RUN_FOLDER]\_agentwork\`; `__CARD_00-Rules.md` has the three sections; the generated prompts file has zero unresolved `[PLACEHOLDER]` tokens and `[TOTAL_PROMPTS]` Prompt Markers; `model-registry.json` has no uncommitted changes.

**STOP.** Report: resolved `[DATE]`, `[RUN_MODE]`, `[TARGET_PROVIDERS]`, `[INCLUDE_SCREENSHOTS]`, `[CAPABILITY_SCHEME]`, `[TOTAL_PROMPTS]`, removed prompts and items, `[RUN_FOLDER]` path, and generated prompts file path. Do NOT execute Prompt 2.
```

---

<!-- Conditional: include Prompt 2 when Anthropic, OpenAI, or Google is in [TARGET_PROVIDERS]; keep only the items of target providers plus items 1 and 5; remove otherwise and renumber. -->

## Prompt 2 - Phase 1 Pre-Flight and Phase 2 DOM Extraction Part A (Anthropic, OpenAI, Google)

<!-- Expected state: [RUN_FOLDER] and run cards exist; writes the part A DOM files into [RUN_FOLDER]. -->

```
01-MdlInv-[RUN_MODE] [ 02 / 10 ] - Phase 1 + Phase 2A Pre-flight check and DOM extraction (Anthropic, OpenAI, Google)

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, and `[SOURCES_INFO]` Sections 1-5 and 9. Treat earlier conversation as compacted. Step Phase 1 + Phase 2A.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 2.

Goal: one non-empty `[DATE]_*-DOM.json` set per part A provider in `[TARGET_PROVIDERS]` (rows for `[TARGET_MODELS]`), each with a `released[]` array per the Rules card `release_date` semantics.

1. Run Gate 1: `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate1 -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]" -AllowSameDateReRun`
2. Anthropic into `[DATE]_Anthropic-Pricing-DOM.json` and `[DATE]_Anthropic-ModelIDs-DOM.json`:
   - `A1` `https://platform.claude.com/docs/en/about-claude/pricing`: columns `Base Input Tokens`, `Cache Hits & Refreshes`, `Output Tokens`
   - `A2`/`A3` `https://platform.claude.com/docs/en/models/overview`: API IDs, context window, max output, thinking support
   - `A4` `https://platform.claude.com/docs/en/about-claude/model-deprecations`: deprecated and retired models with notice and shutdown dates
   - Undated alias: `GET https://api.anthropic.com/v1/models`, else `"_note_<alias>": "date suffix pending"`
3. OpenAI into `[DATE]_OpenAI-Standard-DOM.json`, `[DATE]_OpenAI-Batch-DOM.json`, `[DATE]_OpenAI-Compare-DOM.json`:
   - `O1` `https://developers.openai.com/api/docs/pricing?latest-pricing=standard`: Standard tables only (Batch is about 50% of Standard), short and long context columns
   - `O2` `https://developers.openai.com/api/docs/pricing?latest-pricing=batch`
   - `O3` `https://developers.openai.com/api/docs/models/compare`: div cards, not `<table>`; search `document.body.innerText` around `Window` and `max output`
   - `O4` `https://developers.openai.com/api/docs/deprecations` table "Upcoming deprecations": one entry per affected model; `Shutdown date` -> `retires_date`, `Notice date` -> `deprecated_date`, plus `Status` and `Recommended replacement` (stored in the Compare file)
4. Google into `[DATE]_Google-Pricing-DOM.json` and `[DATE]_Google-Models-DOM.json`:
   - `G1` `https://ai.google.dev/gemini-api/docs/pricing`: per `<h2>` model heading take `sectionTables[0]` (Standard tier); current price before any scheduled increase; separate `<=200k` and `>200k` rows
   - `G2` `https://ai.google.dev/gemini-api/docs/models` plus each `/models/<slug>` page for `Token limits`; `G3` `https://ai.google.dev/gemini-api/docs/thinking` table `Levels Supported`
5. Close Playwright (`browser_close`) and check that every DOM file of this prompt is valid JSON with a `released[]` array whose `released` values are `YYYY-MM-DD`, `YYYY-MM`, or `null`

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]` and `[SESSION_FOLDER]\PROBLEMS.md`; no change to `[SKILL_FOLDER]` or `[INVENTORY_FILE]`

Verify: Gate 1 PASS; the item 5 check passes for every part A provider in `[TARGET_PROVIDERS]`; Playwright is closed.

**STOP.** Report: items DONE / NOT DONE, DOM files with model counts per provider and the count with a printed release date, new or changed models seen in the DOM.
```

---

<!-- Conditional: include Prompt 3 when Z.AI, xAI, DeepSeek, or Moonshot is in [TARGET_PROVIDERS]; keep only the items of target providers plus item 5; remove otherwise and renumber. -->

## Prompt 3 - Phase 2 DOM Extraction Part B (Z.AI, xAI, DeepSeek, Moonshot)

<!-- Expected state: part A DOM files exist; writes the part B DOM files into [RUN_FOLDER]. -->

```
01-MdlInv-[RUN_MODE] [ 03 / 10 ] - Phase 2B DOM extraction (Z.AI, xAI, DeepSeek, Moonshot)

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, `[SOURCES_INFO]` Sections 1-5, and `[SESSION_FOLDER]\T03_MDLPRVEXT_DeepSeekKimiIntegration_2026-11-17\_INFO_MDLRGUP-MDLPRVEXT-01_DeepSeekKimiIntegration.md` Sections 1 and 2.4. Treat earlier conversation as compacted. Step Phase 2B.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 3.

Goal: one non-empty `[DATE]_*-DOM.json` set per part B provider in `[TARGET_PROVIDERS]` (rows for `[TARGET_MODELS]`), each with a `released[]` array per the Rules card `release_date` semantics.

1. Z.AI into `[DATE]_ZAI-Pricing-DOM.json` and `[DATE]_ZAI-Models-DOM.json`: `Z1` `https://docs.z.ai/guides/overview/pricing` (dual promo prices such as `$0.15 $0.075`: first list price only; `Free` = `0.00`; implicit caching = 50% of input); `Z2` `https://docs.z.ai/guides/overview/overview` (text and vision tables: context window, thinking and reasoning_effort support)
2. xAI into `[DATE]_xAI-Pricing-DOM.json` and `[DATE]_xAI-Models-DOM.json`: `X1` `https://docs.x.ai/developers/pricing` (table index 0, text models, `<200k` and `>=200k` tiers); `X2` `https://docs.x.ai/developers/models`; `X3` `https://docs.x.ai/developers/model-capabilities/text/reasoning`
3. DeepSeek into `[DATE]_DeepSeek-Pricing-DOM.json` and `[DATE]_DeepSeek-Models-DOM.json`:
   - `D1` `https://api-docs.deepseek.com/quick_start/pricing`: flat text of `Model Details` or the `.md` endpoint (the table uses `rowspan`; never read cell positions): API names with the footnote `(1)` alias text, `MODEL VERSION`, context, max output, features, PEAK and OFF-PEAK prices for cache hit, cache miss, output, and the peak-hours footnote
   - `D2` `https://api-docs.deepseek.com/updates`: newest entries until every registered DeepSeek model has a release month; status of legacy names. `D3` `https://api-docs.deepseek.com/guides/thinking_mode`: effort values and mapping table
4. Moonshot into `[DATE]_Moonshot-Pricing-DOM.json` and `[DATE]_Moonshot-Models-DOM.json`:
   - `M1` `https://platform.kimi.ai/docs/pricing/chat`: both tables from the DOM (the `.md` tables are empty) plus the prose line above each table (series context window, K2 retirement notice)
   - `M2` `https://platform.kimi.ai/docs/models` (available and deprecated tables) and `https://platform.kimi.ai/docs/platform-changelog.md` (release months); `M3` `https://platform.kimi.ai/docs/api/models-overview.md` (`reasoning_effort`, `thinking`, fixed `temperature`)
5. Close Playwright (`browser_close`) and check that every DOM file of this prompt is valid JSON with a `released[]` array whose `released` values are `YYYY-MM-DD`, `YYYY-MM`, or `null`

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]` and `[SESSION_FOLDER]\PROBLEMS.md`; no change to `[SKILL_FOLDER]` or `[INVENTORY_FILE]`

Verify: the item 5 check passes for every part B provider in `[TARGET_PROVIDERS]`; Playwright is closed.

**STOP.** Report: items DONE / NOT DONE, DOM files with model counts per provider and the count with a printed release date (DeepSeek and Moonshot: months), new or changed models seen in the DOM.
```

---

<!-- Conditional items: remove item 1 when Devin is not in [TARGET_PROVIDERS]; remove item 3 when [CAPABILITY_SCHEME] = NONE. The prompt itself is always kept. -->

## Prompt 4 - Devin DOM Extraction, Gate 2, and Benchmark Matches (Epoch ECI, OCR)

<!-- Expected state: provider DOM files exist; adds the Devin DOM file, passes Gate 2, and writes the Epoch and OCR match files without touching the registry. -->

```
01-MdlInv-[RUN_MODE] [ 04 / 10 ] - Phase 2C + P3-Benchmarks Devin DOM extraction, Gate 2, Epoch ECI and OCR benchmark matches

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, and `[DESIGN_INFO]` Section 5.7 (Devin) and Section 5.9.3 (OCR matching). Treat earlier conversation as compacted. Step Phase 2C + P3-Benchmarks.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 4.

Goal: `[DATE]_Devin-Models-DOM.json` (when `Devin` is a target), Gate 2 PASS or SKIPPED, `[DATE]_Epoch-ECI-Match.json` (when `[CAPABILITY_SCHEME] = LADDER`), and `[DATE]_OCR-Match.json` with four dated CSVs. No registry file changes in this prompt.

1. Devin `DV1` `https://docs.devin.ai/desktop/models` into `[DATE]_Devin-Models-DOM.json`:
   - Wait for `networkidle`; for EACH tab (`role=tab`: `Self-serve`, `Enterprise (ACUs)`, `Legacy enterprise (credits)`) click it, wait 2 s, read every row of the visible `table` as printed (`$0.50`, `Free`, `—`, `*`, credits)
   - From `https://docs.devin.ai/desktop/models.md` record every free period, discount, and dated price change as `promotions[]` (`model`, `tab`, `kind` free | discount | change, `list_input`, `list_cache_read`, `list_output`, `until` or `from`, `quote`) plus `page_price_date` from the sentence `prices as of [date]`
   - Keys: `tabs`, `promotions`, `page_price_date`, `released[]` (one entry per model family row); a tab without data rows = NOT DONE
   - Playwright MCP reports `Browser is already in use`: run the same steps with Python Playwright (`p.chromium.launch(channel="chrome", headless=True)`) from `[VENV_PYTHON]` in `[RUN_FOLDER]\_agentwork\.tmp_devin_[HHmmss].py` through the supervised runner; close Playwright afterwards
2. Run Gate 2: `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate2 -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]" -RunMode "[RUN_MODE]" -Providers "[TARGET_PROVIDERS]"` (PASS for FULL and PRICES, SKIPPED for NEWMODEL)
3. Run `[VENV_PYTHON] "[SESSION_FOLDER]\match-epoch-eci.py" --run-folder "[RUN_FOLDER]" --date "[DATE]" --registry-file "[SKILL_FOLDER]\model-registry.json" --download` (writes `[DATE]_eci-leaderboard.csv` and `[DATE]_Epoch-ECI-Match.json`); CSV download fails twice: `[SESSION_FOLDER]\PROBLEMS.md` entry, copy the newest `*_Epoch-ECI-Match.json` of `[SESSION_FOLDER]` and note the fallback
4. Run `[VENV_PYTHON] "[SESSION_FOLDER]\match-ocr-benchmarks.py" --run-folder "[RUN_FOLDER]" --date "[DATE]" --registry-file "[SKILL_FOLDER]\model-registry.json"` (no `--write-registry`): writes the four dated OCR CSVs and `[DATE]_OCR-Match.json`
5. Check the match files: both are valid JSON; the OCR report summary shows every source row count within the expected range; `claude-opus-5-5` in `[DATE]_OCR-Match.json` shows OpenOCR values close to the `[DESIGN_INFO]` Section 5.9.4 example (a large jump = Findings card entry, no fix); list the OCR `suggestions` (they stay unmatched; never accept a suggestion as a match)

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]` and `[SESSION_FOLDER]\PROBLEMS.md`; no change to `[SKILL_FOLDER]` or `[INVENTORY_FILE]`
- ECI only from the Epoch CSV (QS-12); OCR only from `match-ocr-benchmarks.py`

Verify: Gate 2 PASS or SKIPPED; `[DATE]_Devin-Models-DOM.json` has 3 non-empty tabs when `Devin` is a target; the item 5 check passes; Playwright is closed.

**STOP.** Report: items DONE / NOT DONE; Devin rows per tab and promotion count; Gate 2 status; Epoch matched / unmatched counts, `new_models[]`, `release_conflicts[]` count; OCR summary (source rows, registry models evaluated, matched, joined, with both sources) and suggestions.
```

---

<!-- Conditional: include Prompt 5 only when [INCLUDE_SCREENSHOTS] = YES (default for FULL; remove for PRICES and NEWMODEL and renumber). -->

## Prompt 5 - Phases 3 and 4 Screenshot Archive and Markdown Transcription

<!-- Expected state: DOM files are authoritative; adds the visual archive and stitched transcriptions to [RUN_FOLDER]. -->

```
01-MdlInv-[RUN_MODE] [ 05 / 10 ] - Phase 3 + Phase 4 Full-page screenshot capture and markdown transcription

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, and `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`. Treat earlier conversation as compacted. Step Phase 3 + Phase 4.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 5.

Goal: screenshots in every `[RUN_FOLDER]\[DATE]_screenshots\<SourceFolder>\` and one stitched `[RUN_FOLDER]\[DATE]_<Source>.md` per captured source. The archive is historical only; it never feeds a JSON value.

1. Capture full pages (viewport `1920x1080`, JPEG quality 90; scroll `window`, or `.docs-scroll-container` on OpenAI `O1`/`O2`, by viewport height) for `A1`, `A3`, `A4`, `O1`, `O2`, `O3`, `O4`, `G1`, `G2`, `Z1`, `Z2`, `X1`, `X2`, `D1`, `M1`, `M2`; copy the `.jpg` files from the Playwright output directory into `[RUN_FOLDER]\[DATE]_screenshots\<SourceFolder>\`
2. Gate 3: every screenshot subfolder has at least one `.jpg`; spot-check that output price columns are not clipped; close Playwright (`browser_close`)
3. Transcribe each populated subfolder: `& "[VENV_PYTHON]" "[TRANSCRIPTION_SCRIPT]" --input-folder <folder> --output-folder <folder> --model gpt-5-mini --initial-candidates 1 --keys-file "[KEYS_FILE]" --force`
4. Stitch the sorted per-page `.md` files into `[RUN_FOLDER]\[DATE]_<Source>.md`, delete the per-page `.md` and `_batch_summary.json` files, and run Gate 4 (one stitched file per captured source)

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]` and `[SESSION_FOLDER]\PROBLEMS.md`; a failed folder is recorded and skipped (Gate 4 does not block Prompt 6)

Verify: Gates 3 and 4 PASS or every failed folder is recorded in `[SESSION_FOLDER]\PROBLEMS.md`; Playwright is closed.

**STOP.** Report: items DONE / NOT DONE, screenshot count per folder, stitched files, Gate 3-4 status.
```

---

<!-- Conditional: include Prompt 6 when [CAPABILITY_SCHEME] = LADDER; remove when NONE and renumber. -->

## Prompt 6 - Capability Evidence: New-Model Metadata, Release Corrections, and Generation Edge Research

<!-- Expected state: DOM files and [DATE]_Epoch-ECI-Match.json exist; writes [DATE]_Generation-Edges.json from vendor pages without touching the registry. -->

```
01-MdlInv-[RUN_MODE] [ 06 / 10 ] - P3-CapEvidence Research new-model metadata, release corrections, and generation edge cases

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, `[SOURCES_INFO]` Sections 5 and 6, `[DESIGN_INFO]` Sections 2.2 and 2.6, and the keys `new_models`, `new_model_releases`, `release_conflicts`, `released_in_dom` of `[RUN_FOLDER]\[DATE]_Epoch-ECI-Match.json`. Treat earlier conversation as compacted. Step Capability Evidence.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 6.

Goal: `[RUN_FOLDER]\[DATE]_Generation-Edges.json` gives every new model a `release_date` (or an `unresolved[]` line), a `uc_class`, and at least one edge-case outcome, each with page URL and access date. New models = `new_models[]` of the match file, plus every `[TARGET_MODELS]` entry in NEWMODEL mode.

1. New-model metadata into `new_models` (open each vendor model overview with Playwright):
   - `release_date`: first `new_model_releases{}` of the match file, else the vendor "Released" field, release note, or announcement; `YYYY-MM-DD` when the page prints the day, `YYYY-MM` when only the month; no page prints a date = key absent plus an `unresolved[]` line
   - `uc_class`: `UC-1 Apex` | `UC-2 Flagship` | `UC-3 Balanced` | `UC-4 Efficient` from the vendor tier wording, checked against the price order within the point version; rolling alias: also `snapshot` = vendor `MODEL VERSION`
2. Release corrections into `release_corrections[]` as `{model_id, old, new, source, accessed}` (EC-9):
   - Every `release_conflicts[]` entry of the match file, decided by the vendor page; two pages disagree = `[SESSION_FOLDER]\PROBLEMS.md` entry, no correction
   - Month-only registry dates with `released_in_dom` `null`: FULL = every such model, other modes = `[TARGET_MODELS]` only; open the overview, release note, or announcement and record the day when printed (same month = refinement, other month = correction). DeepSeek and Moonshot print months only: keep `YYYY-MM`
3. Edge cases of `[DESIGN_INFO]` Section 2.6 for every new model and every model whose `eci_ci` appears for the first time:
   - EC-1 Apex or Flagship of a new point version: escalation statement in the vendor model-selection guidance = `higher_than_candidates[]` entry `{x, model, kind: "E1", source, accessed, statement}`; parity or silence = `ties[]` entry `{x, model, source, accessed, reason}`
   - EC-2 new member of a tier family: "extends" / "succeeds" at same tier and price = inherit the predecessor's edges as candidates with that page as source
   - EC-3 restricted twin ("same underlying model", "same capabilities") = `ties[]` entry with `kind: "E5"`; EC-4 specialized Apex without score: more capable and higher price = `E1` candidate over the base, domain variant at equal price = `E5` tie; EC-5 unscored Efficient or vision model = `estimates[]` entry `{model, sibling, note: "E6"}`
   - Quote statements verbatim; record "source silent -> tie" with URL and access date; never leave a new model without an entry
4. Close Playwright (`browser_close`) and check `[DATE]_Generation-Edges.json`: valid JSON; every new model has `uc_class`, an entry in `higher_than_candidates[]`, `ties[]`, or `estimates[]`, and a `release_date` matching `YYYY-MM-DD` or `YYYY-MM` or an `unresolved[]` line; every `higher_than_candidates[]` entry has all five fields; every `release_corrections[]` entry has `source` and `accessed`

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]` and `[SESSION_FOLDER]\PROBLEMS.md`; no change to `[SKILL_FOLDER]` or `[INVENTORY_FILE]`
- Vendor pages with Playwright only; silence = tie (MDLRGUP-MDLINVNTRY-DD-04); vendor page unreachable after 2 attempts = `ties[]` entry with `reason: "source unreachable"` plus a `[SESSION_FOLDER]\PROBLEMS.md` entry

Verify: the item 4 check passes; `release_conflicts[]` of the match file is empty or fully covered by `release_corrections[]` or PROBLEMS.md entries; Playwright is closed.

**STOP.** Report: items DONE / NOT DONE; new models with `release_date` (day or month) and `uc_class`; month-only dates refined; `higher_than` candidates (x > model, kind, source); ties; E6 estimates; EC-9 corrections; unresolved lines.
```

---

## Prompt 7 - Phase 5 Registry Update (Change Set, Model Fields, OCR Merge) and Gate 5.5

<!-- Expected state: DOM, match, and edge files exist in [RUN_FOLDER]; updates model-registry.json only and passes Gate 5.5 and the layout check. -->

```
01-MdlInv-[RUN_MODE] [ 07 / 10 ] - Phase 5 Derive change set, update model-registry.json, merge OCR objects, Gate 5.5

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, and `[DESIGN_INFO]` Section 5.1. Treat earlier conversation as compacted. Step Phase 5.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 7.

Goal: `[SKILL_FOLDER]\model-registry.json` carries every DOM, match, and edge result of this run, passes Gate 5.5 and `format-model-registry.py --check`; `[RUN_FOLDER]\[DATE]_ChangeSet.json` exists. `model-pricing.json` and `model-parameter-mapping.json` are Prompt 8. `generation`, `generation_evidence`, `generation_estimated` are Prompt 9.

1. Phase 5.0: compare the `[DATE]_*-DOM.json` files with `model-registry.json` and `model-pricing.json`; write `newRegistryIds` (in DOM, not in `models[]`), `newPricingIds` (in DOM, not in pricing), and `changedPricingIds` (DOM price differs) to `[RUN_FOLDER]\[DATE]_ChangeSet.json`
2. Phase 5.1-5.3 model entries:
   - Insert each `newRegistryIds` model at the top of its provider group (`"enabled": false, "status": "untested"`, or `"enabled": true` for testable text models) with `release_date` and `uc_class` from `new_models` of `[DATE]_Generation-Edges.json`; a new model without `release_date` or `uc_class` there = this sub-step NOT DONE for that model plus a `[SESSION_FOLDER]\PROBLEMS.md` entry
   - Set `context_window` per the Rules card; `snapshot` and `point_version` for rolling aliases and DeepSeek and Moonshot generations; new provider prefix = new `model_id_startswith[]` row with integer `max_output`
   - Re-read `context_window` of EVERY registry model with a row on a page read in this run and correct differing values; write `{model_id, vendor_context_window, source, checked}` per model to `contextChecks` and models without a vendor value to `contextUnverified` in `[DATE]_ChangeSet.json`
   - Newly deprecated models: `"status": "deprecated", "enabled": false`, `deprecated_date` and `retires_date` from A4 or O4 (key absent when the page prints no date); never remove a model
3. Capability and date fields (skip the Epoch and `higher_than` parts when `[CAPABILITY_SCHEME] = NONE`):
   - `eci_score` and `eci_ci` `[low, high]` of every matched model from `[DATE]_Epoch-ECI-Match.json`; `eci_ci: null` for unmatched models
   - Copy every `higher_than_candidates[]` entry onto its `x` model as `higher_than` item `{model, kind, source, accessed, statement}`
   - `release_date` from `release_corrections[]` and from a DOM `released[]` value more exact than the registry value (day for a month of the same month; another month needs the correction `source` and a RunReport Section 4 note in the Findings card); never write `release_date_assumed`
   - Update `model_id_startswith[]` prefixes if needed; bump `_version` patch and set `_updated` to `[DATE]`
4. OCR merge and checks: run `[VENV_PYTHON] "[SESSION_FOLDER]\match-ocr-benchmarks.py" --run-folder "[RUN_FOLDER]" --date "[DATE]" --registry-file "[SKILL_FOLDER]\model-registry.json" --write-registry`, then `[VENV_PYTHON] "[SESSION_FOLDER]\format-model-registry.py" --registry-file "[SKILL_FOLDER]\model-registry.json"`, then `... format-model-registry.py --registry-file "[SKILL_FOLDER]\model-registry.json" --check`, then Gate 5.5: `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate55 -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]"`

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]`, `[SKILL_FOLDER]\model-registry.json`, and `[SESSION_FOLDER]\PROBLEMS.md`
- Never remove a model; never write, edit, or delete `generation`, `generation_evidence`, `generation_estimated` (IG-01); never write a `higher_than` item without all five fields (IG-03); never type an `ocr` value by hand

Verify: `[DATE]_ChangeSet.json` exists with `contextChecks`; Gate 5.5 PASS; `format-model-registry.py --check` PASS; registry `_updated` = `[DATE]`; `git --no-pager diff -U0 -- "[SKILL_FOLDER]\model-registry.json"` shows no changed `"generation":` value.

**STOP.** Report: items DONE / NOT DONE; `newRegistryIds`, `newPricingIds`, `changedPricingIds` counts; context corrections; `eci_ci` refreshed; `higher_than` items written; release dates refined or corrected; OCR objects merged (matched / absent); Gate 5.5 result.
```

---

## Prompt 8 - Phases 6 and 7 Pricing and Parameter Mapping and Gates 5-7

<!-- Expected state: registry updated and Gate 5.5 PASS; updates model-pricing.json and model-parameter-mapping.json and passes Gates 5, 5.2, 5.3, 5.4, 5.5, 6, 7 together. -->

```
01-MdlInv-[RUN_MODE] [ 08 / 10 ] - Phase 6 + Phase 7 Update model-pricing.json and model-parameter-mapping.json, Gates 5-7

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, and `[RUN_FOLDER]\[DATE]_ChangeSet.json`. Treat earlier conversation as compacted. Step Phase 6 + Phase 7.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 8.

Goal: `[SKILL_FOLDER]\model-pricing.json` holds the Standard prices of every `newPricingIds` and `changedPricingIds` model, `model-parameter-mapping.json` covers every effort method, and Gate567 passes.

1. Phase 6 (`model-pricing.json`): add `newPricingIds` and update `changedPricingIds` with Standard prices from the DOM files across `openai`, `anthropic`, `google`, `zai`, `xai`, `deepseek`, `moonshot`:
   - Entry format: `{input_per_1m, cached_per_1m (omit if null), output_per_1m, long_context (omit if no long tier), context_window_k, currency: "USD"}`; `context_window_k` = floor(registry `context_window` / 1000)
   - Z.AI: first list price, `0.00` for free models; DeepSeek: PEAK prices plus `off_peak_factor`; never remove legacy entries
   - Set `last_updated` to `[DATE]` also when no price changed (Gate 6 compares it with `[DATE]`); update `sources` when URLs changed
2. Phase 7 (`model-parameter-mapping.json`): every `method` in the registry `model_id_startswith[]` maps to a key in `effort_mapping`; add a missing key; bump `_version` and `_updated` only when the file changed
3. Run `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate567 -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]"`; on FAIL fix the named value in the file it names (registry fixes allowed for Gates 5, 5.2, 5.4) and re-run once

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]`, `[SKILL_FOLDER]\model-pricing.json`, `[SKILL_FOLDER]\model-parameter-mapping.json`, `[SKILL_FOLDER]\model-registry.json` (Gate 567 fixes only), and `[SESSION_FOLDER]\PROBLEMS.md`
- Never remove a pricing entry; never touch `generation` fields; prices only from this run's DOM files

Verify: Gate567 exits 0 (Gates 5, 5.2, 5.3, 5.4, 5.5, 6, 7 PASS); `model-pricing.json` `last_updated` = `[DATE]`.

**STOP.** Report: items DONE / NOT DONE; pricing entries added and changed; mapping changes; Gate 5-7 results.
```

---

## Prompt 9 - Phase 8 API Tests, Phase 9.4 Layering and Inventory Regeneration, Phase 10 Report

<!-- Expected state: the three canonical JSONs pass Gates 5-7; tests new models, layers new rungs, regenerates MODEL_INVENTORY.md, passes Gate 9.4, and writes the RunReport. -->

```
01-MdlInv-[RUN_MODE] [ 09 / 10 ] - Phase 8 + Phase 9.4 + Phase 10 Test new models, layer generation ladder, regenerate MODEL_INVENTORY.md, write report

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, `[RUN_FOLDER]\[DATE]_ChangeSet.json`, the keys `ties`, `estimates`, `devin_only` of `[RUN_FOLDER]\[DATE]_Generation-Edges.json`, and `[DESIGN_INFO]` Section 2.6 EC-6 to EC-8. Treat earlier conversation as compacted. Step Phase 8 + Phase 9.4 + Phase 10.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 9.

Goal: new models tested, new rungs layered insert-only, `[INVENTORY_FILE]` regenerated by script and Gate 9.4 PASS, `[RUN_FOLDER]\[DATE]_RunReport.md` with 13 sections.

1. Phase 8: for each enabled model in `newRegistryIds` run `[VENV_PYTHON] "[SKILL_FOLDER]\test-call-llm.py" --keys-file [KEYS_FILE] --model <modelId>` (add a minimal test entry to `test-call-llm.py` if absent; provider key missing from `[KEYS_FILE]` = skip, keep `"status": "untested"`, report API untested); apply Gate 8 in the registry: `200` -> `"status": "available", "enabled": true`; `401`/`403` -> `"status": "no_access", "enabled": false`; `429 Insufficient balance` -> `no_access` on paid models, free models stay `available`; `400` -> adjust the `effort` list in `model_id_startswith[]`
2. Layering (skip when `[CAPABILITY_SCHEME] = NONE`): run `[VENV_PYTHON] "[SESSION_FOLDER]\layer-generation-ladder.py" --registry-file "[SKILL_FOLDER]\model-registry.json" --match-file "[RUN_FOLDER]\[DATE]_Epoch-ECI-Match.json" --log-file "[RUN_FOLDER]\[DATE]_GenerationLadder.log"` and act on the log:
   - Rejected `higher_than` item: complete the missing field from `[DATE]_Generation-Edges.json`, re-run
   - Cycle (run aborted) or `CONTRADICTION` line: EC-8, re-check `uc_class` of both models on the vendor page; wrong class = fix and re-run; right class = Findings card entry for RunReport Section 9 (never change `uc_class` to silence a contradiction)
   - Squeeze: EC-7, Findings card entry `squeezed by X` for RunReport Section 9, no action
3. Registry follow-ups, then layout:
   - Models with `observed.sequences >= 3`: `items` = `observed.items` (lower it when a skip observation says so); `scope_guard: "strict"` only with a FAILS or ledger reference; never change `generation`
   - Devin-only rungs (only when `[DATE]_Devin-Models-DOM.json` exists): each Devin table model without a registry match and without a Section 3.2 row gets its rung once from a vendor statement (EC-6), appended to `devin_only[]` of `[DATE]_Generation-Edges.json` as `{model, generation, release_date (optional), efforts (optional), evidence, source, accessed, statement}`; no statement = `generation` 1 with `evidence` `unplaced`; create the file when absent; never change a recorded rung
   - Run `[VENV_PYTHON] "[SESSION_FOLDER]\format-model-registry.py" --registry-file "[SKILL_FOLDER]\model-registry.json"`
4. Regenerate and check the inventory: run `[VENV_PYTHON] "[SESSION_FOLDER]\update-model-inventory.py" --skill-folder "[SKILL_FOLDER]" --inventory-file "[INVENTORY_FILE]" --today "[DATE]" --devin-dom-file "[RUN_FOLDER]\[DATE]_Devin-Models-DOM.json" --generation-edges-file "[RUN_FOLDER]\[DATE]_Generation-Edges.json"` (omit both Devin arguments when no Devin DOM file exists; Section 3.2 then stays unchanged), then Gate 9.4: `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Gate94 -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]"`
5. Write `[RUN_FOLDER]\[DATE]_RunReport.md` with these 13 sections, filled from the ChangeSet, the Findings card, the ladder log, the script output, and `[DATE]_OCR-Match.json`: 1 Added models; 2 Price changes; 3 Unchanged count; 4 Registry additions and corrected sourced values; 5 Prefix gaps; 6 Parameter mapping; 7 Test results; 8 Long context; 9 Pending resolution (squeezes, contradictions, silent-source ties, announced Devin price changes); 10 Sources archived in `[RUN_FOLDER]`; 11 `MODEL_INVENTORY.md` changes (Value, Released, Deprecated, OCR columns; Section 3.2 rows added, removed, repriced); 12 Generation ladder (inserted rungs with evidence, `higher_than` added, E6 estimates, `items` / `scope_guard` changes, Top rung before and after); 13 OCR benchmark (snapshot dates, matched, unmatched with reasons, `ocr` value changes)

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]`, `[SKILL_FOLDER]\model-registry.json`, `[SKILL_FOLDER]\test-call-llm.py`, `[INVENTORY_FILE]` (script output only), and `[SESSION_FOLDER]\PROBLEMS.md`
- `generation` only via `layer-generation-ladder.py`; never `--bootstrap`; never edit `[INVENTORY_FILE]` by hand (IG-01, IG-02, IG-04); no distribution in this prompt
- API test fails twice for one model: RunReport Section 7 and `[SESSION_FOLDER]\PROBLEMS.md` entry, continue

Verify: Gate 9.4 PASS; `[DATE]_GenerationLadder.log` ends with `OK:` (0 cycles, 0 rejected) when `[CAPABILITY_SCHEME] = LADDER`; `[DATE]_RunReport.md` has all 13 sections; `format-model-registry.py --check` PASS.

**STOP.** Report: items DONE / NOT DONE; Phase 8 pass / fail per model; inserted rungs (model, `G[nn]`, evidence); squeezes and contradictions; Gate 9.4 status; `Top rung`; RunReport path.
```

---

## Prompt 10 - Phase 9 Distribution and Final Verification Checkpoint

<!-- Expected state: Gate 9.4 PASS and the RunReport exists; distributes, verifies every gate and deliverable, commits, and records the run. -->

```
01-MdlInv-[RUN_MODE] [ 10 / 10 ] - Phase 9 + Final Checkpoint Distribute, verify all gates and deliverables, commit, record run

Session: `[SESSION_FOLDER]`
Working folder: `[RUN_FOLDER]`

Read `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Robustness.md`, `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Findings.md`, and `[RUN_FOLDER]\[DATE]_RunReport.md`. Treat earlier conversation as compacted. Step Phase 9 + Final Checkpoint.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 10.

Goal: every target holds identical copies (Gate 9), VerifyAll and the regression tests pass, an independent spot check finds no unreported difference, the run is committed, and `[SESSION_FOLDER]\NOTES.md` records it.

/verify

the run against Gates 1-9.4, the generation ladder invariants, and the RunReport:

1. Distribution: when `[CAPABILITY_SCHEME] = LADDER` and `[DATE]_GenerationLadder.log` does not end with `OK:`, stop and report; otherwise run `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode Distribute -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]" -AgentFolder "[AGENT_FOLDER]" -PromptSystemFolder "[PROMPTSYSTEM_FOLDER]" -IncludeExternal` (3 JSONs, `test-call-llm.py`, and `MODEL_INVENTORY.md` to `[AGENT_FOLDER]\skills\llm-tools\`; 3 JSONs to `e:\Dev\Lana-V1\.agent-data\config`, pre-authorized by DD-14); append targets and SHA-256 match count to RunReport Section 10
2. Run `& "[SESSION_FOLDER]\verify-and-distribute-registry.ps1" -Mode VerifyAll -RunFolder "[RUN_FOLDER]" -Date "[DATE]" -SkillFolder "[SKILL_FOLDER]" -InventoryFile "[INVENTORY_FILE]" -AgentFolder "[AGENT_FOLDER]" -PromptSystemFolder "[PROMPTSYSTEM_FOLDER]" -RunMode "[RUN_MODE]" -IncludeExternal`, then `[VENV_PYTHON] "[SESSION_FOLDER]\test-ocr-gates.py"` and `[VENV_PYTHON] "[SESSION_FOLDER]\test-layer-generation-ladder.py"`
3. Independent spot check (trust no earlier prompt): per target provider pick 3 registry models that are NOT in `contextChecks`, re-read their vendor pages with Playwright, and compare `context_window`, `max_output`, and input / output prices with `model-registry.json` and `model-pricing.json`; a difference is corrected, added to `contextChecks`, reported as a systematic defect, and widens the sample to every model of that provider; close Playwright
4. `## Unresolved` of the Findings card and every RunReport Section 9 item have a `[SESSION_FOLDER]\PROBLEMS.md` entry; promote every "Never again" line of `__CARD_MDLRGUP-Fails.md` to the banned list of `__CARD_MDLRGUP-Robustness.md` and of the session card `[SESSION_FOLDER]\_agentwork\__CARD_MDLINVNTRY-Robustness.md`
5. After the fixes below (max 2 gate cycles; second failure = `[SESSION_FOLDER]\PROBLEMS.md` entry and stop; after a correction re-run Distribute): commit `[SKILL_FOLDER]`, `[AGENT_FOLDER]\skills\llm-tools\`, and `[RUN_FOLDER]` as `chore(llm-tools): model inventory [RUN_MODE] run [DATE]`; in `e:\Dev\Lana-V1` commit only the 3 model JSONs in `.agent-data/config/` as `chore(config): model registry update [DATE]` (skip when unchanged); add one line to `[SESSION_FOLDER]\NOTES.md`: `[DATE] [RUN_MODE]` done, `Top rung`, `[RUN_FOLDER]`

/fix

every gap the verification and items 1-4 found, before the commit of item 5.

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- Standing constraints: `[RUN_FOLDER]\_agentwork\__CARD_00-Rules.md` section "Standing constraints"
- Runtime check: per the "Runtime check" line of that section; Fails card `[RUN_FOLDER]\_agentwork\__CARD_MDLRGUP-Fails.md`
- File writes only in `[RUN_FOLDER]`, `[SESSION_FOLDER]\NOTES.md`, `[SESSION_FOLDER]\PROBLEMS.md`, `[SKILL_FOLDER]`, `[AGENT_FOLDER]\skills\llm-tools\`, and the 3 model JSONs in `e:\Dev\Lana-V1\.agent-data\config` (never `agent-config.json`, `.api-keys.txt`, or other files there)
- In `e:\Dev\Lana-V1` stage the 3 JSONs by explicit path; never `git add -A`

Verify: Gate 9 PASS (zero SHA-256 mismatches); VerifyAll PASS; both regression tests pass; the spot check found zero differences or every difference is corrected and reported; zero `.tmp_*` files in `[RUN_FOLDER]\_agentwork\`; `git status --porcelain -- "[SKILL_FOLDER]"` is empty; `[SESSION_FOLDER]\NOTES.md` lists the run.

**STOP.** Report: verify findings fixed / open, commit hashes, total net time from the Findings card, final run status, and a clickable summary artifact list with separate headings for each output group formatted as: heading, summary of what was done and what the files contain, and bulleted clickable file paths with file purpose/content (`- `relative/path/to/file` - <description>`). Do not wrap the list in code fences, and never use file:/// links or raw HTML.
```

<!-- EXAMPLE: Reference only. Do not copy into new documents. Shows a NEWMODEL run instance for two Anthropic models: Prompt 3 (no part B provider) and Prompt 5 (screenshots) removed, Prompt 4 without its Devin item; Bootstrap marker [ 01 / 08 ], generated instance [ 01 / 07 ] - [ 07 / 07 ]. Model IDs and statements are illustrative.

## Example (NEWMODEL Run Instance - Prompt 1 Resolved, STOP Reports of Prompts 4 and 6)

`````markdown
---
intended_model: glm-5.2
context_window_size: 200k
effort: high
prompt_system: IPPS
---

<!-- Model: glm-5.2 (effort: high, context: 200k); sized for Generation G06 at High: step-level explicitness, Items 5, max 2 hand-edited canonical files and one heavy workflow per prompt, gate checkpoint at the end of every prompt, scope guard strict. Load grouping (PRMT-SC-07): the 10 phases of the model inventory update partitioned into 07 prompts so Playwright DOM scraping, benchmark matching, vendor edge research, JSON updates, layering, API testing, and distribution each stay within one run budget. -->

## Prompt 1 - Bootstrap: Detect Context, Create Run Folder and Cards, Generate Instance

<!-- Detects NEWMODEL and 2026-12-14, creates _2026-12-14_NEWMODEL with the four run cards, and instantiates _PROMPTS_01-MdlInv-NEWMODEL.md. -->

```
01-MdlInv-NEWMODEL [ 01 / 08 ] - P3-Bootstrap Detect run parameters, initialize run folder and cards, and generate prompts instance

Session: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate`
Working folder: `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate`

Read `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\NOTES.md` (Key Decisions), `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` (template comment block and all prompts), and `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_agentwork\__CARD_MDLINVNTRY-Robustness.md` (when it exists). Treat earlier conversation as compacted. Step P3-Bootstrap.
Planning document: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`, Prompt 1 Bootstrap.

Goal: a run folder with four run cards and a ready-to-run prompts instance; no JSON in `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools` changes.

1. Resolve the parameters and check the registry: `NEWMODEL`, `2026-12-14`, `Anthropic`, `claude-opus-5-6, claude-sonnet-5-6`, `NO` (screenshots), `LADDER`; `git status --porcelain` of `model-registry.json` must be empty
2. Create `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_2026-12-14_NEWMODEL` and its `_agentwork\`
3. Create `__CARD_MDLRGUP-Robustness.md`, `__CARD_MDLRGUP-Fails.md`, `__CARD_00-Rules.md`, and `__CARD_MDLRGUP-Findings.md` in `_2026-12-14_NEWMODEL\_agentwork\`
4. Generate `_2026-12-14_NEWMODEL\_agentwork\_PROMPTS_01-MdlInv-NEWMODEL.md`: remove Prompt 3 (no part B provider), Prompt 5 (`INCLUDE_SCREENSHOTS = NO`), and the Devin item of Prompt 4; keep Prompts 2, 4, 6, 7, 8, 9, 10 as `[ 01 / 07 ]` to `[ 07 / 07 ]`

/write-prompts

Constraints:
- Do ONLY the numbered items above. Do not refactor, rename, add tests, or touch files not listed. Report any item you could not complete as NOT DONE
- Execute without asking for confirmation
- File writes only inside `e:\dev\IPPS\_Sessions\!ModelRegistryUpdate`; do NOT run DOM extraction or modify any file in `e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools`

Verify: run folder and four cards exist; zero unresolved placeholders; `model-registry.json` has no uncommitted changes.

**STOP.** Report: resolved parameters, `[TOTAL_PROMPTS]` = `07`, removed prompts and items, run folder path, generated prompts file path. Do NOT execute Prompt 2.
```

Prompt 4 STOP report (illustrative):

```
DONE 2-5 (Devin item removed). Gate 2 SKIPPED (NEWMODEL). Epoch: matched 93 / 96; unmatched claude-opus-5-6, claude-sonnet-5-6, grok-build-0.1 (no Epoch row); new_models[] = claude-opus-5-6, claude-sonnet-5-6; release_conflicts[] = 0.
OCR: rows 178 / 217 / 189 / 190 within range; 124 registry models evaluated, 45 matched, 37 joined, 1 with both sources; claude-opus-5-5 unchanged; suggestions: claude-opus-5-6 -> Anthropic: Claude Opus 5.5 (0.91, false sibling, stays unmatched).
```

Prompt 6 STOP report (illustrative):

```
DONE 1-4. New models: claude-opus-5-6 (2026-11-20, UC-2 Flagship, $4 / $20), claude-sonnet-5-6 (2026-11-20, UC-3 Balanced, $1.50 / $7.50).
higher_than candidates: none (EC-1: the Anthropic model overview names Opus 5.6 as the default start and Fable 5.1 for demanding reasoning; no statement ranks Opus 5.6 against Fable 5.1 -> tie).
Ties: claude-opus-5-6 ~ claude-fable-5-1 (https://platform.claude.com/docs/en/models/overview, accessed 2026-12-14, reason: parity statement only).
E6 estimates: none. EC-9 corrections: none. Unresolved: none.
Expected Prompt 9 result: claude-opus-5-6 G11 or G12 by E2 >= claude-opus-5-5 and E1 > claude-sonnet-5-6; claude-sonnet-5-6 by E2 >= claude-sonnet-5-5.
```
`````
-->
