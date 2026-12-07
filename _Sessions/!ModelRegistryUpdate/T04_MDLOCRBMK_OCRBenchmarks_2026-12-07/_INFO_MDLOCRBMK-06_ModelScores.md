# INFO: Model OCR Scores

**Doc ID**: MDLOCRBMK-IN06
**Goal**: Collect OCR scores for the models tracked in MODEL_INVENTORY.md from the selected benchmarks
**Timeline**: Created 2026-12-07, Updated 4 times (2026-12-07 - 2026-12-07)
**Depends on**: `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]`, `_INFO_MDLOCRBMK-03_BenchmarkLandscape.md [MDLOCRBMK-IN03]`
**Label caveat**: some `[VERIFIED]` labels below rest on search excerpts only (`_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md [MDLOCRBMK-IN08]` section 1). Current per-model values come from the scripted fetch (`../_2026-12-07_OCR/2026-12-07_OCR-Match.json`) and are shown in the `MODEL_INVENTORY.md` `OCR` column

## Summary

I extracted OCR scores for inventory models from FlowX GAUGE Document OCR, OpenOCR, and Roboflow RF-OCRv2. [VERIFIED] FlowX GAUGE gives the cleanest document-transcription signal, while OpenOCR shows hard-document failure modes. [ASSUMED] Scores are not directly comparable across benchmarks because each uses a different corpus and metric.

## FlowX GAUGE Document OCR Scores

| Model | Score | 95% margin | Latency | $/1k pages |
|-------|-------|------------|---------|-------------|
| claude-opus-5-5 (minimum thinking) | 97.8 | ±3.8 | 2.6 s | $12.2 |
| claude-sonnet-5-5 | 97.5 | ±3.9 | 2.2 s | $6.1 |
| gemini-4-argon (minimum thinking) | 96.6 | ±4.3 | 7.5 s | $4.4 |
| gemini-3.8-flash | 95.0 | ±4.8 | 3.8 s | $1.6 |
| gpt-6.1-terra | 94.9 | ±4.9 | 2.9 s | $2.5 |
| gpt-6.1-sol (minimum thinking) | 94.6 | ±4.9 | 8.3 s | $5.4 |
| grok-4.7 (minimum thinking) | 94.4 | ±5.0 | 7.4 s | $9.0 |
| claude-haiku-5-5 | 93.3 | ±5.3 | 1.4 s | $0.30 |
| grok-4.3 (minimum thinking) | 93.0 | ±5.4 | 10.4 s | $3.9 |
| gpt-6-luna | 87.8 | ±6.6 | 2.1 s | $0.25 |
| gpt-5.4 | 89.2 | ±6.3 | 2.6 s | $6.6 |

[VERIFIED] ([MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr))

## OpenOCR Hard-Document Scores

| Model | Quality | Old scans | Math | Tables | Columns | Measured |
|-------|---------|-----------|------|--------|---------|----------|
| Mistral OCR 4.1 | 84.0 ±6.3 | 69 | 80 | 92 | 95 | not read |
| Claude Opus 4.5 | 67.5 ±7.5 | 58 | 78 | 72 | 62 | not read |
| Gemini 4 Argon | 68.1 ±7.4 | 65 | 80 | 56 | 71 | not read |
| Qwen3.7 Flash | 70.2 ±7.5 | 73 | 72 | 40 | 95 | not read |
| Claude Opus 5.5 | 55.6 ±8.0 | 61.5 | 0.0 | 80.0 | 81.0 | 2026-11-28 |
| GPT-6.2 Sol | 37.5 ±7.5 | - | - | - | - | 2026-11-28 |
| GPT-6 Luna | 38.2 ±7.7 | 65.4 | 15.9 | 24.0 | 47.6 | 2026-10-22 |

[VERIFIED] ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings), [MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5-5), [MDLOCRBMK-SC-OPN-G6S](https://open-ocr.com/rankings/openai/gpt-6.2-sol))

Notes:
- Measurement dates are verified only for Claude Opus 5.5, GPT-6.2 Sol and GPT-6 Luna (evidence pages read 2026-12-07). Category values of rows other than GPT-6.2 Sol come from the earlier session read and were not re-read on 2026-12-07
- Quality score is the mean of the four category pass rates; blank-page penalty can subtract up to 15 points.
- Claude Opus 5.5 math score of 0.0 on the hard corpus is an outlier compared with its clean-document average of 99.4%; treat as a possible harness failure on that page group.
- GPT-6.2 Sol has no published per-category breakdown or clean-document run yet.
- GPT-6 Luna clean-document average on the 11-image corpus is 98.5% [VERIFIED].

## Roboflow RF-OCRv2 Scores

| Model | Effort | Overall | Single value | Transcription | Structured JSON | Text localization | $/sample | Speed |
|-------|--------|---------|--------------|---------------|-----------------|-------------------|----------|-------|
| Gemini 4 Carbon | high | 89.7% | 85.2% | 99.1% | 93.9% | 85.2% | $0.102 | 91.4s |
| GPT-6.2 Sol | high | 89.0% | - | - | - | - | - | - |
| GPT-6 Luna | low | 59.8% | 41.7% | 80.0% | 78.2% | 47.4% | $0.0004 | 9.31s |
| GPT-6 Luna | high | 62.5% | 44.4% | 84.0% | 81.0% | 50.0% | $0.0013 | 26.3s |

[VERIFIED] ([MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr), [MDLOCRBMK-SC-RBF-LUNA](https://playground.roboflow.com/models/openai/gpt-6-luna))

## Inventory Notes to Add

**Status 2026-12-07**: not applied. `MODEL_INVENTORY.md` shows OCR values in the generated `OCR` column (OpenOCR capability plus FlowX latency, `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9), not in Notes. The proposal below is kept as history.

Based on these scores, the following `MODEL_INVENTORY.md` Notes additions were proposed (see IN07):

- `gpt-6-luna`: FlowX GAUGE 87.8% clean documents; OpenOCR hard 38.2% (tables 24%, math 16%); Roboflow RF-OCRv2 low 59.8%. Good for clean web pages; avoid for tables/scanned math/old scans.
- `claude-sonnet-5-5`: FlowX GAUGE 97.5%; hard documents strong across categories. Best all-around document OCR in inventory.
- `gemini-4-argon`: FlowX GAUGE 96.6%; hard documents 68.1% (math 80%, tables 56%). Strong on clean and math; tables weaker.
- `gpt-6.1-terra`: FlowX GAUGE 94.9%; cost-effective clean-document OCR.
- `claude-opus-5-5`: FlowX GAUGE 97.8%; hard-document math 0% in OpenOCR (likely an outlier or configuration issue).

## Sources

- [MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr) | research.flowx.ai
- [MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings) | open-ocr.com
- [MDLOCRBMK-SC-OPN-CPRB](https://open-ocr.com/rankings/anthropic/claude-opus-5-5) | open-ocr.com
- [MDLOCRBMK-SC-OPN-G6S](https://open-ocr.com/rankings/openai/gpt-6.2-sol) | open-ocr.com
- [MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr) | playground.roboflow.com
- [MDLOCRBMK-SC-RBF-LUNA](https://playground.roboflow.com/models/openai/gpt-6-luna) | playground.roboflow.com

## Document History

**[2026-12-07 16:30]**
- Changed: "Inventory Notes to Add" marked not applied (replaced by the generated `OCR` column)
- Added: Timeline and label caveat with pointer to the scripted match file

**[2026-12-07 13:25]**
- Added GPT-6.2 Sol hard-document score and measurement date
- Added measurement dates to OpenOCR table
- Added clean-document averages and outlier note for Claude Opus 5.5
- Added source MDLOCRBMK-SC-OPN-G6S

**[2026-12-07 12:30]**
- Added inline markdown links to all source IDs

**[2026-12-07 12:00]**
- Initial model scores collected
