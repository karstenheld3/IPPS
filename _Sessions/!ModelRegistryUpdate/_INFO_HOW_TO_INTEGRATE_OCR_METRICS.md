# INFO: How to Integrate OCR Metrics into the Model Registry

**Doc ID**: MDLOCRBMK-IN10
**Goal**: Define how OCR capability, speed and cost metrics from two public benchmarks enter the model registry and MODEL_INVENTORY.md on each update run
**Timeline**: Created 2026-12-07, Updated 1 time (2026-12-07 - 2026-12-07)
**Target file**: `PromptSystemV4.7/skills/llm-tools/model-registry.json`, `PromptSystemV4.7/skills/llm-tools/MODEL_INVENTORY.md`, `_Sessions/!ModelRegistryUpdate/update-model-inventory.py`, `_Sessions/!ModelRegistryUpdate/verify-and-distribute-registry.ps1`, new `_Sessions/!ModelRegistryUpdate/match-ocr-benchmarks.py`

**Depends on:**
- `T04_MDLOCRBMK_OCRBenchmarks_2026-12-07/_INFO_MDLOCRBMK-09_OpenOCRSpeedAndMetrics.md [MDLOCRBMK-IN09]` for benchmark methodology, speed definitions and the acquisition test
- `_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` for registry and inventory structure

## Summary

- **Selected sources**: [OpenOCR rankings](https://open-ocr.com/rankings) for OCR capability (Quality, four categories, blank page, plus its price and speed), and the [FlowX GAUGE Document OCR task](https://research.flowx.ai/benchmarks/models) for a reliable speed cross-check (median latency, cost per 1,000 pages) [VERIFIED: MDLOCRBMK-IN09 sections 2 to 4a]
- **Both sources download with curl, no account, no key**: OpenOCR serves the full table in HTML plus a public JSON API; FlowX serves plain HTML tables; no CSV export and no data repository exists for either [TESTED: MDLOCRBMK-IN09 section 8]
- **The fetch and CSV conversion is reproducible**: `_poc/fetch_ocr_sources.py` produces 178 rankings rows, 217 engines, 189 canonical models and 190 FlowX rows in about 5 seconds; two runs gave identical row counts [TESTED]
- **Fuzzy matching works without any hard-coded name map**: a token-set matcher with vendor stripping matched 45 of 124 registry models in OpenOCR and 13 in FlowX; every checked unmatched enabled model has only false-sibling suggestions such as `gpt-5.6-sol` to `gpt-6.1-sol`, which the matcher correctly refuses [TESTED: `match_report.json`]
- **Registry change**: each text-capability model gets one inline `ocr` object; values stay null until a source supplies them; a source URL and measured date are mandatory for every non-null value [ASSUMED: design]
- **Inventory change**: one `OCR` column per rung row in MODEL_INVENTORY.md, generated from the registry in the user notation `Sc` `Ma` `Ta` `Co` `Sp` `$` plus `Bl` `Ba` [ASSUMED: design]
- **`transcribe.md` and the transcription scripts are untouched**: this INFO concerns the model registry only [ASSUMED: design]

## Table of Contents

1. [Selected Benchmarks](#1-selected-benchmarks)
2. [Data Acquisition](#2-data-acquisition)
3. [Fuzzy Matching](#3-fuzzy-matching)
4. [Registry Data Model](#4-registry-data-model)
5. [Target File Changes](#5-target-file-changes)
6. [Decisions](#6-decisions)
7. [Next Steps](#7-next-steps)
8. [Sources](#8-sources)
9. [Document History](#9-document-history)

## 1. Selected Benchmarks

Two sources cover the three needed dimensions; the other benchmarks are excluded for documented reasons:

- **OpenOCR rankings: capability, price, speed (its own route)** [MDLOCRBMK-SC-OPN-RNKS]
  - Capability is well documented: 20 hard pages, 141 rule tests, a 95% interval, four category scores (Scans, Math, Tables, Columns) and a blank-page hallucination penalty [VERIFIED]
  - Limitations: it sells access to the engines it ranks; speed has a one-sentence definition; token-billed prices are estimates for a 1,800-character standard page [VERIFIED]
- **FlowX GAUGE Document OCR: reliable speed** [MDLOCRBMK-SC-FLX-MODELS]
  - Speed is measured as "the request round trip, including network and queue", with thinking off or at its lowest level and identical settings across models [VERIFIED: MDLOCRBMK-SC-FLX-MTHD]
  - Limitations: each page runs once, no concurrency or percentile is stated, and the task is synthetic pages [VERIFIED]
- **Excluded**: Roboflow Vision Evals (page repeatedly returns HTTP 429, one run per configuration), OCRBench v2 (no speed), LMArena Vision (vote-based, no speed), Artificial Analysis (reliable speed but text prompts only) [TESTED, VERIFIED: MDLOCRBMK-IN09 section 4a]

## 2. Data Acquisition

Script `_poc/fetch_ocr_sources.py` in the T04 session folder downloads with `curl.exe` (three retries, 60 s limit) and parses with the Python standard library. Raw files and CSV files are dated by run day.

- **[OpenOCR](https://open-ocr.com/rankings)**
  - `/rankings`: HTML table, 178 rows. Carries Quality plus interval, Sc, Ma, Ta, Co, Speed, Price, Blank page, Basics. Only source for Sc/Ma/Ta/Co/speed/blank
  - [`api.open-ocr.com/v1/engines`](https://api.open-ocr.com/v1/engines) and `/v1/models`: public JSON, 217 engines and 189 canonical models. Carry `hard_score`, `easy_score`, `ci`, exact `measured_at`, price, and `canonical_model_id`
  - robots.txt allows these paths [VERIFIED]
- **[FlowX GAUGE](https://research.flowx.ai/benchmarks/models)**
  - `/benchmarks/models`: HTML tables, 190 rows across all tasks; the `ocr.document` block carries score, median latency (s and ms units), cost per 1,000 pages, mode
- **Produced CSV columns** (exact set, both plain text and derived numbers are kept):
  - `openocr_rankings.csv`: rank, model, vendor, route, quality, quality_ci, scans, math, tables, columns, speed_s_per_page, speed_s_per_100_pages, price_text, price_usd_per_page, price_usd_per_100_pages, token_estimate, blank_page, basics, raw_cells
  - `flowx_gauge_models.csv`: task, model, mode, note, type, score, margin, n, repeats, consistency, validity, latency_text, latency_s, latency_s_per_100_calls, cost_usd_per_1k_text, cost_usd_per_1k
- **Known parser limits**: OpenOCR annotations such as `Fails easy pages` land in the `route` column; two rows have no vendor; values stay as shown [TESTED]

## 3. Fuzzy Matching

No hard-coded name map. `_poc/test_fuzzy_ocr_match.py` implements a tolerant exact matcher; anything it cannot match exactly on tokens is reported as a suggestion, never matched. The three sources: [OpenOCR rankings](https://open-ocr.com/rankings) and [ engines JSON](https://api.open-ocr.com/v1/engines), [FlowX GAUGE models](https://research.flowx.ai/benchmarks/models).

### 3.1 Algorithm

1. **Exact id**: registry `model_id` equals a FlowX model string or an OpenOCR `canonical_model_id` (provider prefix after `/` removed)
2. **Token set**: normalize to lowercase alphanumeric tokens `re.findall(r'[a-z0-9.]+', ...)`, drop the trailing `.` from tokens, then compare token sets exactly. Registry name, `model_id` and the id without an 8-digit date suffix each form a candidate (`base_id`)
3. **Vendor stripping**: tokens of every provider name seen in the registry and both benchmarks (for example `openai`, `anthropic`, `google`, `openrouter`, `z ai`) are dropped from both sides, so `Anthropic: Claude Opus 5.5` equals `claude-opus-5-5`
4. **Guard**: the numeric token sets must be equal. `Claude Opus 5` (`{5}` can never equal `{5.5}`) never matches `Claude Opus 5.5`
   - Vendor stripping never removes model tokens: the vendor set is built only from provider names (`openai`, `anthropic`, `google`, `openrouter`, `z ai`, ...), never from canonical model ids [TESTED]
5. **Suggestions**: without a match the top 3 normalized-string ratios from `difflib.SequenceMatcher` (score 0.70 and above) go to the match report for manual decisions

### 3.2 Test results (2026-12-07, registry 1.16.0)

- 124 registry models evaluated, 39 enabled and current
- FlowX OCR matched: 13; OpenOCR engines matched: 45; rankings row joined (full metrics): 37
- Enabled models with any OCR data: 19 of 39; with both sources: 1
- Spot checks: `gpt-6-luna` to `OpenAI: GPT-6 Luna` (Quality 38.2, 7.9 s), `claude-opus-5-5` to `Anthropic: Claude Opus 5.5` (55.6, 4.8 s), `gemini-4-argon` to `Google: Gemini 4 Argon` (68.1, 3.5 s) [TESTED]
- All three name-variant traps pass: no `claude-opus-5` to `5.5`, `claude-sonnet-5` to `5.5`, `gemini-4-carbon` to `argon` match [TESTED]
- **Coverage is the data, not the matcher**: absent models such as `gpt-5.6-sol`, `gpt-5.2`, `glm-5.x` have no benchmark row (OpenOCR skips engines above $0.10 per page and models nobody listed; FlowX runs a fixed model set). Their only suggestions are false siblings with ratio 0.82 to 0.91, which must stay suggestions [TESTED]

### 3.3 Why this is safe

A full-text ratio matcher (a threshold on `difflib` alone) produced real false positives in the first test: `claude-opus-5` matched `claude-opus-5-5` and `gemini-4-carbon` matched `gemini-4-argon`. Token-set equality plus the numeric guard removed every false positive; no legitimate match was lost in the spot checks [TESTED]

## 4. Registry Data Model

One inline `ocr` object per model in `model-registry.json`. All values write-only from sources: null until a source supplies them, never copied from another model.

```json
"ocr": {
  "benchmark": "olmocr-hard-20/v2", "quality": 55.6, "quality_ci": 8.0, "scans": 62.0, "math": 0.0, "tables": 80.0, "columns": 81.0, "blank_page": 100.0, "basics": 99.0,
  "speed_s_per_page": 4.8, "speed_route": "OpenRouter", "cost_usd_per_page": 0.0143, "cost_basis": "estimate",
  "flowx_latency_s": 2.6, "flowx_mode": "minimum thinking",
  "measured_at": "2026-11-28", "rankings_snapshot": "2026-11-14", "source": "https://open-ocr.com/rankings/anthropic/claude-opus-5.5", "accessed": "2026-12-07", "absent_reason": null
}
```

All values above are the real Claude Opus 5.5 numbers of the 2026-12-07 fetch (engine row: hard_score 55.62, easy_score 99.4, interval 7.99, measured 2026-11-28; rankings row: Sc 62.0, Ma 0.0, Ta 80.0, Co 81.0, Sp 4.8 s, estimated $0.0143 per page, Bl 100, Ba 99; FlowX: 2.6 s at minimum thinking) [TESTED]

- **Naming**: keys follow the registry convention (`eci_score`, `release_date`): full words, no display codes. The short codes `Sc` `Ma` `Ta` `Co` `Sp` `Bl` `Ba` `Fx` are display-only and exist in the inventory cell, never in the JSON
- **Capability fields** (from OpenOCR rankings): `quality`, `quality_ci` 95% interval, `scans`, `math`, `tables`, `columns`, `blank_page`, `basics` (basics does not count toward quality; OpenOCR does not document what the Basics column tests, the registry `_comment` and the inventory legend must say so [ASSUMED: probably the returned-text pass rate])
- **OpenOCR speed and price**: `speed_s_per_page` on `speed_route`, `cost_usd_per_page` exact (store the full precision of `$0.000161`-class values; display rounds), `cost_basis` is `flat` or `estimate` (token models; dense pages cost 2 to 6 times more) [VERIFIED]
- **FlowX speed cross-check**: `flowx_latency_s` median seconds per page, `flowx_mode` (`minimum thinking` or empty); the reliable speed value per MDLOCRBMK-IN09 section 4a
- **Provenance**: two timestamps exist and both are stored: `measured_at` (per-engine benchmark run, `2026-11-28` above) and `rankings_snapshot` (the leaderboard publish date, one value for all rows, `2026-11-14`); plus `source` and `accessed`; every non-null metric needs all four
- **Missing data**: a model without a row keeps the object with all metrics null and `absent_reason` set (`openocr_not_measured`, `flowx_not_measured`, or `both`), so unmatched never looks like zero

Display in MODEL_INVENTORY.md, one `OCR` cell per row (user notation rounded to integers, speed as seconds per 100 pages):

```text
Opus 5.5: Sc62 Ma0 Ta80 Co81 Sp480s $1.4* Bl100 Ba99 Fx260s
Luna:     Sc65 Ma16 Ta24 Co48 Sp790s $0.07* Bl100 Ba99 Fx210s
```

- `Sp` = OpenOCR `speed_s_per_page` x 100 (sequential-equivalent latency on the OpenOCR route); a dash where OpenOCR reports none
- `Fx` = FlowX `flowx_latency_s` x 100 with mode note in the legend (minimum thinking where shown)
- `<$0.1` for values under $0.05; `*` marks `cost_basis: estimate`
- A legend under the inventory table defines the codes, the $ basis (standard page estimate), the Fx mode, both dates, and the undocumented meaning of `Ba`

## 5. Target File Changes

1. **`PromptSystemV4.7/skills/llm-tools/model-registry.json`**: add `ocr` per the section 4 schema; `_comment` documents the fields; version bump. `verify-and-distribute-registry.ps1` already copies the file to `e:/dev/IPPS/.devin/skills/llm-tools` in `Invoke-Distribute` [VERIFIED: script lines 450 to 460]
2. **New `_Sessions/!ModelRegistryUpdate/match-ocr-benchmarks.py`**: owns fetch, parse, match, and the match-file write, patterned after `match-epoch-eci.py` (the registry write happens in Prompt 6 like for the Epoch match). Steps: curl the four sources of section 2, write raw files to `_download_gitignore/`, write the dated CSVs and `[DATE]_OCR-Match.json` into the run folder, run the section 3 matcher, write metrics only for exact-id or token-set matches, print and store the report with unmatched and suggestions. The proof-of-concept (POC) scripts `fetch_ocr_sources.py` and `test_fuzzy_ocr_match.py` are test infrastructure and are deleted by `/cleanup`
3. **`_Sessions/!ModelRegistryUpdate/update-model-inventory.py`**: render the `OCR` cell and legend of section 4 from the registry
4. **`PromptSystemV4.7/skills/llm-tools/MODEL_INVENTORY.md`**: Section 3.1 header becomes `... | Value | Released | OCR | Notes` (the `OCR` cell sits before `Notes` like `Released`); Section 3.2 shows `-` in the `OCR` cell for rows without a matched model; no hand edits
5. **`_Sessions/!ModelRegistryUpdate/verify-and-distribute-registry.ps1`**: new **Gate 5.5** for the registry side (every non-null `ocr` metric has `measured_at`, `rankings_snapshot`, `source`, `accessed`; `absent_reason` set when all metrics are null), and Gate 9.4 extended — its header check learns the `OCR` column and every `OCR` cell of Section 3.1 must equal the value recomputed from the registry (same rule as the existing version/date checks)
6. **`_PROMPTS_ModelInventoryUpdate_TEMPLATE.md`**: follows the existing prompt split — **Prompt 5** runs `match-ocr-benchmarks.py` and writes `[DATE]_OCR-Match.json` into the run folder (beside `[DATE]_Epoch-ECI-Match.json`), **Prompt 6** item 2 merges the matched `ocr` into the registry, **Prompt 7** regenerates the inventory with the new column
7. **Run-folder artifacts**: `[DATE]_OCR-Match.json`, `[DATE]_openocr_rankings.csv`, `[DATE]_openocr_engines.csv`, `[DATE]_openocr_models.csv`, `[DATE]_flowx_gauge_models.csv`; no new folder type
8. **Not changed**: `transcribe.md`, the transcription skill scripts, `call-llm.py`, the workflow pipeline

## 6. Decisions

- **D1 (benchmarks)**: OpenOCR for capability and its route-bound speed and price; FlowX for the reliable speed cross-check. Roboflow, OCRBench, LMArena and Artificial Analysis are excluded per section 1
- **D2 (matching)**: token-set matcher with vendor stripping and the numeric guard; no hard-coded name map; unmatched stays unmatched with suggestions [TESTED]
- **D3 (storage)**: inline `ocr` object in the registry, not a separate file. Reason: one data source of truth per model, and Gate 9.4 can recompute the inventory cell from the single file. A separate CSV cache would duplicate ids and drift apart
- **D4 (speed semantics)**: speeds are stored as reported with route and mode. No conversion across benchmarks: GPT-6 Luna ranges 2.1 s to 26.3 s per page across OpenOCR, FlowX and Roboflow settings [TESTED: MDLOCRBMK-IN09 section 4]
- **D5 (cost)**: `cost_basis: estimate` is kept visible (`*`) because a dense page costs 2 to 6 times the standard-page figure; computed pages-per-dollar values are not stored
- **D6 (coverage)**: a model without a benchmark row keeps nulls with the absence reason; the matcher never fills it from a sibling
- **D7 (blank page and basics)**: stored and shown. OpenOCR marks `Qwen3.6 Flash` `Fails easy pages` (Bl33, Ba51 at quality 39.0); transcription picks need these fields [TESTED]. The Basics meaning is undocumented, so `basics` carries the caveat of section 4
- **D8 (registry naming)**: the JSON uses full-word keys matching the registry convention; the display codes live only in the inventory cell and its legend
- **D9 (inventory placement)**: `OCR` before `Notes` in Section 3.1; `-` in Section 3.2 when unmatched; Gate 9.4 header check includes the column

## 7. Next Steps

1. [ACTOR] reviews this document; open design question: none blocking
2. Implement per section 5 with `/write-impl-plan` then `/implement`
3. First live run inside the next model registry update (FULL run mode), then verify gates pass

## 8. Sources

**Primary Sources:**
- `MDLOCRBMK-IN10-SC-OPN-RNKS`: [https://open-ocr.com/rankings](https://open-ocr.com/rankings) - rankings table, 178 models, Quality, categories, speed, price [VERIFIED]
- `MDLOCRBMK-IN10-SC-OPN-API`: [https://api.open-ocr.com/v1/engines](https://api.open-ocr.com/v1/engines) - public JSON, `hard_score`, `easy_score`, `measured_at` [TESTED]
- `MDLOCRBMK-IN10-SC-FLX-MODELS`: [https://research.flowx.ai/benchmarks/models](https://research.flowx.ai/benchmarks/models) - GAUGE all-models tables, `ocr.document` block [TESTED]
- `MDLOCRBMK-IN10-SC-FLX-MTHD`: [https://research.flowx.ai/benchmarks/methodology](https://research.flowx.ai/benchmarks/methodology) - latency definition, settings, repeats [VERIFIED]
- `MDLOCRBMK-IN10-SC-MATCH`: `T04_MDLOCRBMK_OCRBenchmarks_2026-12-07/_poc/test_fuzzy_ocr_match.py` and `match_report.json` - matcher and test results [TESTED]
- `MDLOCRBMK-IN10-SC-VERIFY-PS1`: `_Sessions/!ModelRegistryUpdate/verify-and-distribute-registry.ps1` - gates and distribution [VERIFIED]

**Related session documents:**
- `T04_MDLOCRBMK_OCRBenchmarks_2026-12-07/_INFO_MDLOCRBMK-09_OpenOCRSpeedAndMetrics.md [MDLOCRBMK-IN09]` - methodology, speed reliability by source, acquisition test

## Document History

**[2026-12-07 15:20]**
- Changed: registry schema uses full-word keys with `measured_at` and `rankings_snapshot` (C2, C5); Basics caveat added (C6); inventory `OCR` column placed before `Notes` with Section 3.2 rule (C1); new Gate 5.5 and Prompt 5/6/7 split replace the single-step plan (C3, C4); run-folder artifacts renamed to the `[DATE]_` file convention (C7); decisions D8 and D9 added — all from the critique of `LLMCAPCLS-IN01` sections 5.2 to 5.4

**[2026-12-07 14:15]**
- Initial: benchmark selection, acquisition, matcher design and test, registry data model, target file changes, decisions
