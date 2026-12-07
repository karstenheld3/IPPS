# INFO: OCR Benchmark Landscape

**Doc ID**: MDLOCRBMK-IN03
**Goal**: Survey public OCR benchmarks for vision-language models and short-list candidates for model-inventory scoring
**Timeline**: Created 2026-12-07, Updated 3 times (2026-12-07 - 2026-12-07)
**Depends on**: `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]`
**Label caveat**: some `[VERIFIED]` labels below rest on search excerpts only, not on a page read (`_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md [MDLOCRBMK-IN08]` section 1); IN08 holds the directly read values

## Summary

I surveyed six public OCR benchmark families that score vision-language models on text in images. [VERIFIED] Roboflow Vision Evals RF-OCRv2, OpenOCR, FlowX GAUGE Document OCR, OCRBench v2, and LMArena Vision reading-text are the most frequently cited public leaderboards in late 2026. [ASSUMED] Each measures a slightly different thing, so no single benchmark covers every transcription use case. For the transcribe.md workflow, which converts document and web-page screenshots to markdown, the most relevant benchmarks are those that test full-page document transcription, structured extraction, and real-world degradation.

## Benchmarks Profiled

### Roboflow Vision Evals (RF-OCRv2)

- **What it tests**: Single-value reading, full transcription, structured JSON extraction, and text localization with bounding boxes on real-world images (meters, labels, tickets, passports, comics, technical drawings) [VERIFIED] ([MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr)).
- **Scoring**: Deterministic ground-truth comparison. Overall is the mean across all questions; transcription uses character similarity; structured uses field matching; localization requires box overlap >50% and exact text [VERIFIED] ([MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr)).
- **Strengths**: Real images, token/cost/speed measured per sample, transparent methodology, one run per configuration (preliminary) [VERIFIED] ([MDLOCRBMK-SC-RBF-MTHD](https://playground.roboflow.com/evals)).
- **Weaknesses**: One run per configuration means no variance estimate; object-detection half of Vision Evals is irrelevant to pure OCR; leaderboard dominated by very recent frontier models.
- **Top scores (Dec 2026)**: Gemini 4 Carbon high 89.7%, Gemini 4 Neon high 89.2%, GPT-6.2 Sol high 89.0% [VERIFIED] ([MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr)).

### OpenOCR (olmocr-hard-20)

- **What it tests**: 20 deliberately hard scanned pages from AI2's olmOCR-bench: old scans, scanned math, tables, multi-column layouts, plus a blank-page hallucination test [VERIFIED] ([MDLOCRBMK-SC-OPN-MTHD](https://open-ocr.com/benchmark)).
- **Scoring**: 141 rule tests; quality = mean of four category pass rates; blank-page penalty up to 15 points; categories are Tables (25 checks), Multi-column layouts (21 checks), Hard-to-read scans (26 checks), Math (69 checks) [VERIFIED] ([MDLOCRBMK-SC-OPN-MTHD](https://open-ocr.com/benchmark), [MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings)).
- **Strengths**: Focuses on failure modes that matter for document transcription; separates categories; publishes every page image, ground truth, model output and per-page score; clean-corpus snapshot 2026-11-14 includes a real website screenshot, receipts, invoices, tables and dense paragraphs [VERIFIED] ([MDLOCRBMK-SC-OPN-CRPS](https://open-ocr.com/benchmark/corpus)).
- **Weaknesses**: Small n=20 gives wide 95% margins (±6-8 points); hard pages only, so top quality score does not reflect clean-document performance; clean-document scores are reported separately and do not affect rank.
- **Top scores (Dec 2026)**: Mistral OCR 4.1 84.0, LightOnOCR-3 1B 83.6, PaddleOCR-VL 1.6 79.5, Qwen3.7 Flash 70.2, Ministral 8B 2512 69.7 [VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings)).

### FlowX GAUGE Document OCR

- **What it tests**: 100 synthetic document images (invoices, hand-filled forms, discharge letters, till receipts, tick-box certificates) in Romanian, English, and Slovenian, rendered as clean, scanned, photographed, or faxed [VERIFIED] ([MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr)).
- **Scoring**: Exact field-value accuracy against ground truth; 95% Agresti-Coull margins; tied-with-best rule uses best-minus-margin [VERIFIED] ([MDLOCRBMK-SC-FLX-MTHD](https://research.flowx.ai/benchmarks/methodology)).
- **Strengths**: Known ground truth, controlled conditions, cost/latency per 1k pages, n=100 gives tighter margins (±3.8) than OpenOCR.
- **Weaknesses**: Synthetic pages, not real-world scans; limited to document intake-style layouts.
- **Top scores (Dec 2026)**: Claude Opus 5.5 minimum thinking 97.8, Claude Sonnet 5.5 97.5, Gemini 4 Argon 96.6, Gemini 3.8 Flash 95.0, GPT-6.1-terra 94.9, GPT-6-luna 87.8 [VERIFIED] ([MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr)).

### OCRBench (v1 leaderboard) and OCRBench v2

Two different benchmarks; the first version of this document mixed them (IN08 section 6).

- **OCRBench v1 (llmlearner.com leaderboard)**: 1,000 human-verified questions across text recognition, scene-text VQA (visual question answering), document-oriented VQA, key-information extraction, and handwritten mathematical expression recognition; score = correct answers out of 1,000 [VERIFIED] ([MDLOCRBMK-SC-OCRB-LDR](https://llmlearner.com/rankings/ocrbench)). Top scores (Dec 2026): JT-VL-Chat-V3.0 950, CongRong-v2.0 927, Step-1o 926, MUG-U-7B 911, Ovis2-4B 911 [VERIFIED] ([MDLOCRBMK-SC-OCRB-LDR](https://llmlearner.com/rankings/ocrbench))
- **OCRBench v2**: 10,000 human-verified question-answer pairs in 31 scenarios plus a private set of 1,500 images; English and Chinese; recognition, localization, extraction, parsing and reasoning; quarterly updates by its own statement [VERIFIED] ([MDLOCRBMK-SC-OCRB-V2](https://99franklin.github.io/ocrbench_v2/))
- **Strengths**: Large question sets, several OCR sub-tasks, used by the OpenCompass/OpenVLM leaderboard.
- **Weaknesses**: Mixes scene text and document text; some scores are provider-reported; not focused on full-page document transcription; v2 updates only quarterly.

### LMArena Vision: reading text

- **What it tests**: Human preference votes on which of two anonymous answers better reads the text in an image [VERIFIED] ([MDLOCRBMK-SC-LMA-OCR](https://llmbenchmark.ai/benchmarks/lmarena-vision-ocr)).
- **Scoring**: Elo-style rating; higher is better.
- **Strengths**: Reflects human perception of readability.
- **Weaknesses**: Not a ground-truth accuracy benchmark; subjective; hard to reproduce.

## Coverage and Update Cadence

### FlowX GAUGE Document OCR

- **Coverage**: 30+ models including OpenAI (gpt-5.4, gpt-6-luna, gpt-6.1-sol, gpt-6.1-terra), Anthropic (claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5), Google (gemini-3.8-flash, gemini-4-argon), xAI (grok-4.3, grok-4.7), Mistral, and local models (qwen3.5:9b, qwen3.8:27b-mlx, gemma4:31b-mlx) [VERIFIED] ([MDLOCRBMK-SC-FLX-MODELS](https://research.flowx.ai/benchmarks/models)).
- **Update cadence**: FlowX states "Each major model release is run within days"; its changelog does not support this. All 42 entries are dated 2026-11-08 to 2026-11-13 (one initial batch); the last change was 2026-11-13, and five releases of 2026-11-09 to 2026-11-18 were not listed on 2026-12-07 [VERIFIED: IN08 section 2] ([MDLOCRBMK-SC-FLX-CHANGELOG](https://research.flowx.ai/benchmarks/changelog)).
- **Gap**: No Kimi, no GLM, limited Qwen variants. Best for the big four API families plus local/open-weights.

### OpenOCR

- **Coverage**: 196 canonical models, 178 complete ranked runs, from OpenAI, Anthropic, Google, xAI, Mistral, Qwen, GLM, Kimi and many open-source offerings via OpenRouter [VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings)).
- **Update cadence**: Clean-corpus snapshot published 2026-11-14; hard-corpus measurements continue after that date (e.g. GPT-6.2 Sol and Claude Opus 5.5 measured 2026-11-28). Automated model discovery from OpenRouter lists new models within days, but hard-corpus scores can lag weeks to months [VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings), [MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5-5), [MDLOCRBMK-SC-OPN-G6S](https://open-ocr.com/rankings/openai/gpt-6.2-sol)).
- **Awaiting measurement (2026-12-07)**: Claude Fable 5.2, Kimi K3 (Fireworks), Qwen3.8 Max Prime, Kimi K2.6, Kimi K2.7 Code, GPT-4o (2024-11-20), Claude Opus 4.8 and others [VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings)).
- **Gap**: Hard-document corpus only (n=20); wide margins; clean-document scores are reported but do not affect rank.

### Roboflow RF-OCRv2

- **Coverage**: 58 models including OpenAI, Anthropic, Google, Qwen, and open-source weights (Muse Spark, Mistral Large 4, MiMo, GLM, Kimi K3) [VERIFIED] ([MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr), [MDLOCRBMK-SC-RBF-OPN](https://playground.roboflow.com/models/task/ocr)).
- **Update cadence**: Leaderboard evaluated 2026-11-27, pricing 2026-12-06/07; GPT-6.2 and Gemini 4 Neon appear at most 10 and 9 days after release, which makes it the freshest of the three [PARTIAL: IN08 section 2]. One run per configuration (preliminary).
- **Gap**: Preliminary results, no variance; object-detection half of Vision Evals is irrelevant to pure OCR.

## Exclusion Ledger

| Benchmark | Disposition | Rationale |
|-----------|-------------|-------------|
| TextVQA / DocVQA / InfographicsVQA / ChartQA | EXCLUDED | Academic VQA-style tasks, not full-page transcription; harder to map to transcribe.md output. |
| Tesseract / PaddleOCR classic benchmarks | EXCLUDED | Specialized OCR engines, not vision-language models; not in model inventory scope. |
| MMMU / MMMU-Pro | EXCLUDED | General multimodal reasoning, not OCR-focused. |

## Recommendation

**Status 2026-12-07 16:30**: final. Applied in `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9 (registry `ocr` object, inventory `OCR` column).

[RECOMMENDED] Use **OpenOCR** as the source for per-model OCR capability, speed and price:

- It has the broadest coverage (196 canonical models, 178 complete runs) and the closest task match to full-page document transcription.
- Its clean-corpus snapshot (2026-11-14) includes receipts, invoices, tables, dense paragraphs, handwritten notes and a real website screenshot.
- Its hard-corpus categories (tables, multi-column, scans, math) map directly to document-type grades the registry can expose.
- FlowX GAUGE is kept only as a latency cross-check (`flowx_latency_s` at minimum thinking), because its latency definition is disclosed (IN09 section 4a); its accuracy score is not used: it was 24 days without a change, lacks Kimi, GLM and recent releases, and does not separate the top 8 models.
- Roboflow RF-OCRv2 is not used: its pages returned HTTP 429 repeatedly, so no values could be read directly, and it reports one run per configuration.

[ASSUMED] Do not mix FlowX, OpenOCR and Roboflow scores into a single index. Label every stored score with its benchmark, version and measurement date.

## Sources

- [MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr) | playground.roboflow.com
- [MDLOCRBMK-SC-RBF-MTHD](https://playground.roboflow.com/evals) | playground.roboflow.com
- [MDLOCRBMK-SC-RBF-OPN](https://playground.roboflow.com/models/task/ocr) | playground.roboflow.com
- [MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings) | open-ocr.com
- [MDLOCRBMK-SC-OPN-MTHD](https://open-ocr.com/benchmark) | open-ocr.com
- [MDLOCRBMK-SC-OPN-CRPS](https://open-ocr.com/benchmark/corpus) | open-ocr.com
- [MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5-5) | open-ocr.com
- [MDLOCRBMK-SC-OPN-G6S](https://open-ocr.com/rankings/openai/gpt-6.2-sol) | open-ocr.com
- [MDLOCRBMK-SC-OPN-CHANGELOG](https://open-ocr.com/changelog) | open-ocr.com
- [MDLOCRBMK-SC-OPN-COMPARE](https://open-ocr.com/docs/ocr-api-comparison) | open-ocr.com
- [MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr) | research.flowx.ai
- [MDLOCRBMK-SC-FLX-MTHD](https://research.flowx.ai/benchmarks/methodology) | research.flowx.ai
- [MDLOCRBMK-SC-FLX-CHANGELOG](https://research.flowx.ai/benchmarks/changelog) | research.flowx.ai
- [MDLOCRBMK-SC-FLX-MODELS](https://research.flowx.ai/benchmarks/models) | research.flowx.ai
- [MDLOCRBMK-SC-OCRB-V2](https://99franklin.github.io/ocrbench_v2/) | 99franklin.github.io
- [MDLOCRBMK-SC-OCRB-LDR](https://llmlearner.com/rankings/ocrbench) | llmlearner.com
- [MDLOCRBMK-SC-LMA-OCR](https://llmbenchmark.ai/benchmarks/lmarena-vision-ocr) | llmbenchmark.ai

## Document History

**[2026-12-07 16:30]**
- Fixed: OCRBench entry split into the v1 leaderboard and OCRBench v2 (IN08 section 6); FlowX cadence claim replaced by the changelog evidence
- Changed: Roboflow cadence per IN08; recommendation marked final with FlowX as latency cross-check and Roboflow not used
- Added: Timeline and label caveat

**[2026-12-07 13:25]**
- Updated OpenOCR profile with verified 141-check breakdown, corpus contents and coverage numbers
- Updated OpenOCR cadence: clean snapshot 2026-11-14, hard-corpus measurements continue to 2026-11-28, 14 models awaiting measurement
- Replaced superseded hybrid recommendation with OpenOCR as primary source
- Added sources MDLOCRBMK-SC-OPN-CRPS, MDLOCRBMK-SC-OPN-CPRB, MDLOCRBMK-SC-OPN-G6S

**[2026-12-07 12:30]**
- Added inline markdown links to all source IDs

**[2026-12-07 11:45]**
- Initial benchmark landscape created
