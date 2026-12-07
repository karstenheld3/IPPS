# OCR Benchmarks for Model Inventory - Summary

**Doc ID**: MDLOCRBMK-IN01
**Goal**: Cross-document synthesis and master index for OCR benchmark research
**Timeline**: Created 2026-12-07, Updated 3 times (2026-12-07 - 2026-12-07)
**Version scope**: Public leaderboards and provider docs as of 2026-12-07
**Research stats**: ~45m net | 8 topic docs | 19+ sources
**Status 2026-12-07 16:30**: decided and applied. OpenOCR supplies OCR capability, speed and price; FlowX GAUGE supplies a latency cross-check; values live in the registry `ocr` object and the generated `OCR` column of `MODEL_INVENTORY.md`. Design: `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9 (supersedes `_INFO_HOW_TO_INTEGRATE_OCR_METRICS.md [MDLOCRBMK-IN10]`). The earlier hybrid choice with FlowX as primary is superseded by `[MDLOCRBMK-IN08]`

**Depends on:**
- `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]` for source references
- `_INFO_MDLOCRBMK-03_BenchmarkLandscape.md [MDLOCRBMK-IN03]`
- `_INFO_MDLOCRBMK-04_ImageInputLimits.md [MDLOCRBMK-IN04]`
- `_INFO_MDLOCRBMK-05_ResolutionAndDPI.md [MDLOCRBMK-IN05]`
- `_INFO_MDLOCRBMK-06_ModelScores.md [MDLOCRBMK-IN06]`
- `_INFO_MDLOCRBMK-07_Recommendations.md [MDLOCRBMK-IN07]`
- `_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md [MDLOCRBMK-IN08]`
- `_INFO_MDLOCRBMK-09_OpenOCRSpeedAndMetrics.md [MDLOCRBMK-IN09]`

## Goals

1. Pick one OCR benchmark for model-inventory scoring → [ACHIEVED] OpenOCR for capability, FlowX GAUGE as latency cross-check (IN08, IN09, LLMCAPCLS-IN01 Section 5.9)
2. Define how much JPG material each model can receive while keeping optimal OCR results → [ACHIEVED as research finding] (IN04); not applied to `transcribe.md`
3. Define minimum DPI for transcribe.md token optimization → [ACHIEVED as research finding] (IN05); not applied to `transcribe.md`
4. Extend MODEL_INVENTORY.md with practical OCR data → [ACHIEVED] as a generated `OCR` column, not as Notes text

## Questions

Q1: Which benchmark best measures the transcription use case?
A1: OpenOCR (olmocr-hard-20) for capability, because it covers OpenAI, Anthropic, Gemini, xAI, Qwen, GLM and Kimi and its checks match PDF-to-markdown transcription best; FlowX GAUGE only as a latency cross-check, because it was 24 days without a change and lacks Kimi and GLM. [VERIFIED] (IN08 sections 2 and 5, IN09). The earlier answer "FlowX primary, OpenOCR fallback" (IN03, IN07) is superseded

Q2: What image-input limits matter for the transcribe.md workflow?
A2: Per-image pixel/patch budgets, tokens per image, and images per request. OpenAI rejects images above 30,000 patches; Anthropic standard tier limits images to 1568 tokens; Gemini charges fixed tokens by resolution. A 1440x2000 JPG part fits all providers when using default settings. [VERIFIED] (IN04)

Q3: What is the lowest useful DPI for OCR with vision-language models?
A3: 120-150 DPI is the practical minimum; accuracy flattens after 150 DPI and 300 DPI is the maximum useful resolution. [VERIFIED] (IN05)

## Summary

We surveyed six public OCR benchmark families for vision-language models. A first pass chose FlowX GAUGE Document OCR as primary; the freshness and coverage probe of IN08 reversed this: FlowX had no change for 24 days, missed five releases of 2026-11-09 to 2026-11-18, and lacks Kimi and GLM. [VERIFIED] The final choice is **OpenOCR** for capability (quality, scans, math, tables, columns, blank page, basics) plus its route-bound speed and price, with **FlowX GAUGE** latency as a cross-check (IN09 section 4a). [VERIFIED] OpenOCR ranks 178 models via automated OpenRouter discovery, including Kimi, Qwen, GLM, and many open-source offerings. [VERIFIED] Roboflow RF-OCRv2 is excluded: its page returned HTTP 429 repeatedly and it reports one run per configuration. [VERIFIED]

For image input limits, we documented OpenAI's 30,000-patch rejection limit, Anthropic's 28-px patch grid and resolution tiers, and Gemini's fixed-token resolution levels. [VERIFIED] A 1440x2000 JPG part fits within all three providers' default settings, and 5 parts per prompt is well within image-count limits. [ASSUMED]

For resolution, empirical DPI sweeps show that OCR accuracy rises sharply from 30 DPI to 150 DPI and then flattens. [VERIFIED] We therefore recommend 150 DPI for web-page screenshots and 120 DPI for PDFs, with 300 DPI reserved for degraded scans. [ASSUMED: derived from the sweeps; not tested in `transcribe.md`]

OCR data now enters every model of `MODEL_INVENTORY.md` through the registry: `match-ocr-benchmarks.py` matches OpenOCR and FlowX rows to registry models without a name map and writes one `ocr` object per model; `update-model-inventory.py` renders the `OCR` column (for example `Sc62 Ma0 Ta80 Co81 Bl100 Ba99 Sp480s $1.43* Fx260s`); models the benchmarks do not measure show `-`. [TESTED] The Notes additions and the `transcribe.md` edits proposed in IN07 (JPG splitting, `[OCR_DPI]`, model selection) were not applied: on 2026-12-07 neither file contains them. [VERIFIED: file search]

## Table of Contents

1. [Topic Files](#1-topic-files)
2. [Conclusions](#2-conclusions)
3. [Per-Topic Summaries](#3-per-topic-summaries)
4. [Recommendations](#4-recommendations)
5. [Limitations](#5-limitations)
6. [Document History](#6-document-history)

## 1. Topic Files

### Benchmarks and limits (4 files)

- [`_INFO_MDLOCRBMK-03_BenchmarkLandscape.md`](./_INFO_MDLOCRBMK-03_BenchmarkLandscape.md) [[MDLOCRBMK-IN03]] - Survey of OCR benchmark families; recommendation updated to OpenOCR as primary source
- [`_INFO_MDLOCRBMK-04_ImageInputLimits.md`](./_INFO_MDLOCRBMK-04_ImageInputLimits.md) [[MDLOCRBMK-IN04]] - Provider image-input limits and practical constraints for 2000 px page parts
- [`_INFO_MDLOCRBMK-05_ResolutionAndDPI.md`](./_INFO_MDLOCRBMK-05_ResolutionAndDPI.md) [[MDLOCRBMK-IN05]] - Minimum useful DPI and resolution guidance
- [`_INFO_MDLOCRBMK-06_ModelScores.md`](./_INFO_MDLOCRBMK-06_ModelScores.md) [[MDLOCRBMK-IN06]] - OCR scores for inventory models from selected benchmarks

### Recommendations and decision basis (3 files)

- [`_INFO_MDLOCRBMK-07_Recommendations.md`](./_INFO_MDLOCRBMK-07_Recommendations.md) [[MDLOCRBMK-IN07]] - Practical JPG limits, DPI guidance, and inventory/transcribe.md update proposals (benchmark part superseded)
- [`_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md`](./_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md) [[MDLOCRBMK-IN08]] - Methodology, freshness and coverage probe, SOCAS scoring; reverses the FlowX-primary choice
- [`_INFO_MDLOCRBMK-09_OpenOCRSpeedAndMetrics.md`](./_INFO_MDLOCRBMK-09_OpenOCRSpeedAndMetrics.md) [[MDLOCRBMK-IN09]] - OpenOCR metrics, speed and cost definitions, speed reliability by source, curl acquisition test

## 2. Conclusions

1. Use OpenOCR for capability, speed and price, and FlowX GAUGE latency as cross-check; store both per model in the registry `ocr` object with benchmark, route, mode and dates; never mix them into one index. (IN08, IN09, LLMCAPCLS-IN01 Section 5.9)
2. A 1440x2000 px JPG part and a maximum of 5 parts per prompt are safe across OpenAI, Anthropic, and Gemini. (IN04)
3. 150 DPI is the optimal default for web-page screenshots; 120 DPI is acceptable for clean text; 300 DPI is the maximum useful resolution. (IN05)
4. Every text model in MODEL_INVENTORY.md gets an `OCR` cell; benchmark coverage determines which values it shows, `-` when neither benchmark measures the model. (LLMCAPCLS-IN01 Section 5.9)
5. `gpt-6-luna` is a good default for clean web pages but weak on tables, scanned math, and old scans (OpenOCR Sc65 Ma16 Ta24 Co48); `claude-sonnet-5-5` scored highest of the inventory models on FlowX (97.5), but FlowX does not separate the top 8 models (all within their margins). (IN06, IN08 section 3.1)

## 3. Per-Topic Summaries

### IN03: Benchmark Landscape

Surveyed six benchmark families. Roboflow RF-OCRv2 tests real-world images across four task types and measures cost/tokens. OpenOCR focuses on 20 hard scanned pages and penalizes hallucination. FlowX GAUGE Document OCR tests 100 synthetic document pages with known ground truth. OCRBench v2 covers English and Chinese OCR sub-tasks. LMArena Vision reading text is preference-based. Added a Coverage and Update Cadence section: FlowX covers OpenAI, Anthropic, Gemini, Grok, but its claim to add releases within days is not supported by its changelog (IN08); OpenOCR ranks 178 models via automated discovery including Kimi, Qwen, GLM; Roboflow covers open-source weights. The recommendation is now OpenOCR as primary source, FlowX as cross-check.

**Key Findings:**
- FlowX GAUGE: 100 synthetic pages, field accuracy, tight 95% margins (±3.8), cost/latency per 1k pages, covers big-four API families. [VERIFIED]
- OpenOCR: 20 hard pages, 141 rule tests, n=20 gives ±6-8 point margins, 178 models via OpenRouter, includes Kimi/Qwen/GLM. [VERIFIED]
- Roboflow RF-OCRv2: real images, deterministic scoring, token/cost measured per sample, one run per configuration (preliminary). [VERIFIED]

### IN04: Image Input Limits

Documented OpenAI's patch-based limits (max 30,000 patches per image, 1,500 images per request), Anthropic's 28-px patch grid and resolution tiers (standard 1568 tokens, high-res 4784 tokens, max 600 images), and Gemini's tile-based pricing (3,600 images per request, fixed tokens by `media_resolution`). A 1440x2000 px part fits within all providers at default settings; Anthropic standard tier would downscale it.

**Key Findings:**
- OpenAI `original` detail preserves dimensions up to 65,535 px but rejects if >30,000 patches. [VERIFIED]
- Anthropic standard tier resizes most screenshots to <=1568 px long edge. [VERIFIED]
- Gemini `high` resolution costs 1120 tokens per image regardless of dimensions. [VERIFIED]

### IN05: Resolution and DPI

Empirical evidence shows OCR accuracy improves steeply from 30 to 150 DPI and then flattens. Local VLM benchmark found 150 DPI to be the best default. Provider downscaling means extra resolution above provider limits wastes tokens.

**Key Findings:**
- GPT-4.1: 98.5% word accuracy at 150 DPI, 99.0% at 300 DPI. [VERIFIED]
- MLLMs match conventional OCR at ~300 ppi and drop significantly below 150 ppi. [VERIFIED]
- nullmirror benchmark: 150 DPI default for qwen2.5vl:7b. [VERIFIED]

### IN06: Model Scores

Collected scores for inventory models from FlowX GAUGE, OpenOCR, and Roboflow. Claude Sonnet 5.5 scores 97.5% on FlowX GAUGE; GPT-6 Luna scores 87.8% on FlowX GAUGE clean documents but only 38.2% on OpenOCR hard documents. Gemini 4 Argon scores 96.6% on FlowX GAUGE and 68.1% on hard documents.

**Key Findings:**
- Best all-around: Claude Sonnet 5.5 (FlowX 97.5%). [VERIFIED]
- Best cheap default: GPT-6 Luna (FlowX 87.8%, $0.25/1k pages) but weak on hard documents. [VERIFIED]
- Math-heavy: Gemini 4 Argon (OpenOCR math 80%). [VERIFIED]

### IN07: Recommendations

Recommended a hybrid benchmark strategy (FlowX primary, OpenOCR coverage fallback, Roboflow real-image context; superseded by IN08), defined JPG part limits, set DPI defaults, and proposed MODEL_INVENTORY.md Notes additions and transcribe.md edits. The proposals were not applied.

**Key Findings:**
- 2000 px part height, 100 px overlap, max 5 parts per prompt. [ASSUMED]
- Default 150 DPI for web pages, 120 DPI for PDFs, 300 DPI for degraded scans. [ASSUMED]
- Notes additions per benchmark source were proposed; replaced by the generated `OCR` column. [VERIFIED: MODEL_INVENTORY.md 2026-12-07]

### IN08: Methodology, Freshness and SOCAS

Read each benchmark's methodology, probed release-to-listing lag and model-family coverage, and scored the published methodology with SOCAS. No benchmark meets all four criteria; FlowX fails freshness and open-model coverage; OpenOCR leads on transcription fidelity and coverage.

**Key Findings:**
- FlowX: last change 2026-11-13, five releases of 2026-11-09 to 2026-11-18 missing, no Kimi or GLM. [VERIFIED]
- OpenOCR: automated discovery, hard-corpus measurements continue after the 2026-11-14 snapshot. [VERIFIED]
- Earlier documents IN03 to IN07 labelled search-excerpt content `[VERIFIED]`. [VERIFIED]

### IN09: OpenOCR Speed and Metrics

Defined the compact notation, how OpenOCR measures speed (end-to-end per page on one route) and cost (fixed per page, or a standard-page estimate for token-billed models), compared speed reliability across sources, and tested curl download plus CSV conversion of OpenOCR and FlowX.

**Key Findings:**
- Speed cannot be converted across benchmarks: GPT-6 Luna 2.1 s to 26.3 s per page. [VERIFIED]
- OpenOCR HTML table plus public JSON API and FlowX HTML tables download with curl, no key. [TESTED]

## 4. Recommendations

### For transcribe.md (proposals, not applied)

- Capture one full-page JPG, split into 2000 px parts with 100 px overlap, transcribe max 5 parts per prompt.
- Use 150 DPI for web pages, 120 DPI for PDFs, 300 DPI for degraded scans.
- Choose the model by the inventory `OCR` cell: `Ta` for tables, `Ma` for math, `Sc` for scans.

### For MODEL_INVENTORY.md (applied)

- OCR data lives in the generated `OCR` column, from the registry `ocr` object (LLMCAPCLS-IN01 Section 5.9), not in Notes.
- Refresh on every model inventory update run (`_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` Prompts 4, 7, 9).

## 5. Limitations

- Scores are from public leaderboards, not independent re-runs.
- FlowX GAUGE uses synthetic documents.
- OpenOCR hard-document margins are wide due to n=20.
- Roboflow RF-OCRv2 results are preliminary (one run per configuration).
- Browser-based Google search via Playwright was blocked by an existing browser session; discovery relied on search_web and direct source access.
- Many inventory models have no public OCR scores.
- IN03 to IN07 carry `[VERIFIED]` labels on some statements that rest only on search excerpts (IN08 section 1).

## 6. Document History

**[2026-12-07 16:30]**
- Changed: status, goals, Q1, summary, conclusions, and recommendations to the final decision (OpenOCR capability, FlowX latency cross-check, registry `ocr` object, generated `OCR` column)
- Fixed: claims that MODEL_INVENTORY.md Notes and transcribe.md were updated; neither file contains those edits
- Added: IN08 and IN09 to dependencies, topic files, and per-topic summaries; label caveat in Limitations

**[2026-12-07 12:35]**
- Updated Summary to reflect hybrid benchmark recommendation and coverage/update-cadence findings

**[2026-12-07 12:15]**
- Initial Summary created with 5 topic files
