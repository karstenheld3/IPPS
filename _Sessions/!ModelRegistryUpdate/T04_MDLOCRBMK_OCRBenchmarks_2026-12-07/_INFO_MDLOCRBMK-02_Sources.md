# INFO: OCR Benchmark Sources

**Doc ID**: MDLOCRBMK-IN02
**Goal**: Curated source list for OCR benchmark research
**Strategy**: MCPI
**Access date**: 2026-12-07
**Timeline**: Created 2026-12-07, Updated 1 time (2026-12-07 - 2026-12-07)
**Used in the final design**: `MDLOCRBMK-SC-OPN-RNKS`, `MDLOCRBMK-SC-FLX-MODELS`, `MDLOCRBMK-SC-FLX-MTHD` (cited in `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9 with IDs `LLMCAPCLS-IN01-SC-*`); OpenOCR engines JSON `https://api.open-ocr.com/v1/engines` is listed in `[MDLOCRBMK-IN09]`

## Benchmarks and Leaderboards

- **MDLOCRBMK-SC-RBF-EVALS** - Roboflow Vision Evals (RF-OCRv2) - https://playground.roboflow.com/evals/ocr
  - Ground-truth OCR benchmark across single value, transcription, structured JSON, and text localization tasks. Updated 2026-11-27, pricing 2026-12-06.
- **MDLOCRBMK-SC-RBF-MTHD** - Roboflow Vision Evals Methodology - https://playground.roboflow.com/evals
  - Methodology: one run per configuration, deterministic scoring, token and cost measured per sample.
- **MDLOCRBMK-SC-RBF-OPN** - Roboflow Open-Source OCR Models - https://playground.roboflow.com/models/task/ocr
  - 36 open-weight models with downloadable weights; includes GLM, Qwen, MiMo, Muse Spark, Mistral Large 4, Kimi K3.
- **MDLOCRBMK-SC-OPN-RNKS** - OpenOCR Benchmark Rankings - https://open-ocr.com/rankings
  - 178 models measured on 20 hard scanned pages (141 rule tests). Clean-corpus snapshot 2026-11-14; hard-corpus measurements continue after it (e.g. 2026-11-28).
- **MDLOCRBMK-SC-OPN-MTHD** - OpenOCR Methodology - https://open-ocr.com/benchmark
  - Hard corpus calibration, four categories (tables, multi-column, old scans, math), blank-page hallucination penalty.
- **MDLOCRBMK-SC-OPN-CHANGELOG** - OpenOCR Changelog - https://open-ocr.com/changelog
  - Automated model discovery via OpenRouter, models added within days of release, dead stubs disabled.
- **MDLOCRBMK-SC-OPN-COMPARE** - OpenOCR OCR API Comparison - https://open-ocr.com/docs/ocr-api-comparison
  - 185 available engines; 196 models in comparison set; shared-corpus snapshot with 188 complete offerings.
- **MDLOCRBMK-SC-FLX-OCR** - FlowX GAUGE Document OCR - https://research.flowx.ai/benchmarks/ocr
  - 100 synthetic document pages, field-accuracy scoring, 95% Agresti-Coull margins.
- **MDLOCRBMK-SC-FLX-MTHD** - FlowX GAUGE Methodology - https://research.flowx.ai/benchmarks/methodology
  - Synthetic page generation, ground truth drawn first, identical prompts and settings per model.
- **MDLOCRBMK-SC-FLX-CHANGELOG** - FlowX GAUGE Changelog - https://research.flowx.ai/benchmarks/changelog
  - Models added and case-set versions. The stated claim "major model releases run within days" is not supported: all entries 2026-11-08 to 2026-11-13, nothing added after that by 2026-12-07 (IN08 section 2).
- **MDLOCRBMK-SC-FLX-MODELS** - FlowX GAUGE All Models - https://research.flowx.ai/benchmarks/models
  - Full model list with Document OCR scores, API/local distinction, latency, and cost.
- **MDLOCRBMK-SC-OCRB-V2** - OCRBench v2 - https://99franklin.github.io/ocrbench_v2/
  - English and Chinese tasks: recognition, referring, spotting, extraction, parsing, calculation, understanding, reasoning.
- **MDLOCRBMK-SC-OCRB-LDR** - OCRBench Leaderboard (LLMLearner) - https://llmlearner.com/rankings/ocrbench
  - 1,000 human-verified questions, text recognition, scene-text VQA, document VQA, KIE, handwritten formula.
- **MDLOCRBMK-SC-LMA-OCR** - LMArena Vision: reading text - https://llmbenchmark.ai/benchmarks/lmarena-vision-ocr
  - Human preference-based reading-text leaderboard. Updated 2026-12-06.
- **MDLOCRBMK-SC-LMB-OCR** - llmbench.site vision/ocr - https://llmbench.site/benchmarks/arena/vision-ocr/
  - Aggregated Arena OCR Elo ratings.

## Model-Specific Evidence Pages

- **MDLOCRBMK-SC-OPN-LUNA** - OpenOCR: GPT-6 Luna evidence - https://open-ocr.com/rankings/openai/gpt-6-luna
  - Hard-document score 38.2%, clean documents 98.5%, per-category breakdown.
- **MDLOCRBMK-SC-RBF-LUNA** - Roboflow: GPT-6 Luna Vision Evals - https://playground.roboflow.com/models/openai/gpt-6-luna
  - RF-OCRv2 low 59.8%, high 62.5%, transcription 80-84%, cost and speed.
- **MDLOCRBMK-SC-RBF-CPRB** - Roboflow: Gemini 4 Carbon / GPT-6.2 Sol RF-OCRv2 scores - https://playground.roboflow.com/evals/ocr
  - Top scores: Gemini 4 Carbon high 89.7%, GPT-6.2 Sol high 89.0%.
- **MDLOCRBMK-SC-OPN-CPRB** - OpenOCR: Claude Opus 5.5 evidence - https://open-ocr.com/rankings/anthropic/claude-opus-5-5
  - Hard score 55.6%, old scans 61.5%, math 0.0%, tables 80.0%, columns 81.0%.
- **MDLOCRBMK-SC-FLX-CPRB** - FlowX GAUGE: top model scores - https://research.flowx.ai/benchmarks/ocr
  - Claude Opus 5.5 97.8%, Claude Sonnet 5.5 97.5%, Gemini 4 Argon 96.6%, GPT-6.1-terra 94.9%, GPT-6-luna 87.8%.

## Provider Image Input and Token Documentation

- **MDLOCRBMK-SC-OAI-IMGS** - OpenAI Images and vision guide - https://developers.openai.com/api/docs/guides/images-vision
  - File types, 512 MB payload, up to 1,500 images per request, 30,000-patch rejection limit, detail levels.
- **MDLOCRBMK-SC-OAI-CALC** - OpenAI image cost calculator - https://developers.openai.com/api/docs/guides/image-cost-calculator
  - Compute tokens from dimensions and detail level.
- **MDLOCRBMK-SC-ANT-VISN** - Anthropic Claude vision - https://platform.claude.com/docs/en/build-with-claude/vision
  - Image limits: 600 images per request, 8000x8000 px max, 10 MB base64, tokens = ceil(width/28) * ceil(height/28).
- **MDLOCRBMK-SC-ANT-CRDS** - Anthropic coordinates and bounding boxes - https://platform.claude.com/docs/en/build-with-claude/vision-coordinates
  - Standard tier max long edge 1568 px / 1568 tokens; high-resolution tier 2576 px / 4784 tokens.
- **MDLOCRBMK-SC-GEM-IMGS** - Google Gemini image understanding - https://aistudio.google.com/docs/image-understanding
  - Up to 3,600 images per request, 258 tokens for <=384 px, tiled 768x768 tiles at 258 tokens each.
- **MDLOCRBMK-SC-GEM-MRES** - Google Gemini media resolution - https://aistudio.google.com/docs/media-resolution
  - Resolution levels low/medium/high/ultra_high: 280/560/1120/2240 tokens per image for Gemini 4/3.

## Resolution and DPI Research

- **MDLOCRBMK-SC-ARX-RES** - arXiv: Context-Independent OCR with Multimodal LLMs: Effects of Image Resolution and Visual Complexity - https://arxiv.org/abs/2503.23667
  - MLLMs match conventional OCR at ~300 ppi; performance drops significantly below 150 ppi.
- **MDLOCRBMK-SC-NUL-BNCH** - nullmirror local VLM OCR benchmark - https://nullmirror.com/en/blog/2026-05-24-local-vision-language-ocr-benchmark/
  - Pages rendered at 150/200/300 DPI; best default was 150 DPI with qwen2.5vl:7b.
- **MDLOCRBMK-SC-PRS-DPI** - The Parse Layer: Document Image Resolution Thresholds for Reliable OCR - https://theparselayer.com/posts/document-image-resolution-thresholds-for-reliable-ocr
  - GPT-4.1 word accuracy: 1.1% at 15 DPI, 64.4% at 30 DPI, 82.1% at 60 DPI, 93.4% at 120 DPI, 98.5% at 150 DPI, 99.0% at 300 DPI.

## Related / Background

- **MDLOCRBMK-SC-HFG-OLM** - AI2 olmOCR-bench dataset - https://huggingface.co/datasets/allenai/olmOCR-bench
  - 1,403 pages used by OpenOCR hard-corpus methodology.

## Discovery Platform Notes

- Google Search: selected; browser session locked by another process on 2026-12-07, so Playwright Google search could not run.
- search_web: used for initial URL discovery; results are secondary summaries, content verified by clicking source pages where possible.
- Roboflow Playground, OpenOCR, FlowX Research, LMArena, llmbench.site: FREE, selected.

## Document History

**[2026-12-07 16:30]**
- Fixed: OpenOCR rankings date (clean snapshot vs ongoing hard runs) and FlowX changelog cadence claim per IN08
- Added: Timeline and the list of sources used in the final design

**[2026-12-07 11:40]**
- Initial source list
