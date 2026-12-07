# INFO: OCR Recommendations for transcribe.md and MODEL_INVENTORY.md

**Doc ID**: MDLOCRBMK-IN07
**Goal**: Recommend one benchmark, define practical JPG limits, and propose MODEL_INVENTORY.md updates
**Timeline**: Created 2026-12-07, Updated 2 times (2026-12-07 - 2026-12-07)
**Status 2026-12-07 16:30**: section 1 superseded (final choice: OpenOCR capability, FlowX latency cross-check, `../_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md [LLMCAPCLS-IN01]` Section 5.9); section 5 replaced by the generated `OCR` column; section 6 not applied (`transcribe.md` unchanged). Sections 3 and 4 remain valid research findings. Some `[VERIFIED]` labels rest on search excerpts only (`[MDLOCRBMK-IN08]` section 1)
**Depends on**: `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]`, `_INFO_MDLOCRBMK-03_BenchmarkLandscape.md [MDLOCRBMK-IN03]`, `_INFO_MDLOCRBMK-04_ImageInputLimits.md [MDLOCRBMK-IN04]`, `_INFO_MDLOCRBMK-05_ResolutionAndDPI.md [MDLOCRBMK-IN05]`, `_INFO_MDLOCRBMK-06_ModelScores.md [MDLOCRBMK-IN06]`

## Recommendations

### 1. Benchmark Strategy

**Status 2026-12-07**: superseded by `_INFO_MDLOCRBMK-08_MethodologyFreshnessSocas.md [MDLOCRBMK-IN08]` and the final design in `[LLMCAPCLS-IN01]` Section 5.9: OpenOCR for capability, speed and price; FlowX GAUGE latency as cross-check; Roboflow excluded. FlowX GAUGE fails the freshness and open-model criteria (IN08 section 2); the text below is kept as the earlier proposal.

[RECOMMENDED] Use a **hybrid scoring model**, not a single benchmark.

- **Primary accuracy signal**: **FlowX GAUGE Document OCR** for the document-transcription score. It has 100 synthetic pages with known ground truth, tight 95% margins (±3.8), and direct cost/latency per 1k pages. It covers OpenAI, Anthropic, Gemini, Grok, Mistral, and some local/open-weight models (Qwen, Gemma). Its claim that major releases are added within days is not supported by its changelog (IN08 section 2) ([MDLOCRBMK-SC-FLX-CHANGELOG](https://research.flowx.ai/benchmarks/changelog)).
- **Coverage fallback**: **OpenOCR** for inventory models not scored by FlowX. It ranks 178 models via automated OpenRouter discovery, including Kimi, Qwen, GLM, and many open-source offerings ([MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings), [MDLOCRBMK-SC-OPN-CHANGELOG](https://open-ocr.com/changelog)).
- **Real-image / cost context**: **Roboflow RF-OCRv2** for token/cost/speed and real-world image tasks, but treat single-run scores as preliminary.

[ASSUMED] Do not mix scores from FlowX, OpenOCR, and Roboflow into one index. Label every score with its benchmark so users compare like-for-like.

### 2. Why the model list is inventory-driven

The models selected for OCR notes in `MODEL_INVENTORY.md` are the vision-capable models already present in the inventory, not a new list invented for this research. The benchmark research determines which of those inventory models have public OCR scores and which benchmark provides them.

### 3. Practical JPG Material Limits

For the transcribe.md workflow, define these limits per prompt:

- **Part height**: 2000 px
- **Overlap**: 100 px
- **Part width**: <= 1440 px (viewport width) to stay within common downscaling budgets
- **Max parts per prompt**: 5 images
- **Detail/quality setting**: provider default (`auto`/`standard`/`high`); use `original`/higher only for fine text
- **Format**: JPG (not PNG) for web screenshots
- **DPI**: 150 DPI default; 120 DPI acceptable for clean large text; 300 DPI for degraded scans

[ASSUMED] These limits balance token cost, context-window consumption, and OCR quality across providers.

### 4. Minimum Resolution Guidance

- **Clean web pages / screenshots**: 120-150 DPI
- **Mixed layouts / tables / small fonts**: 150 DPI
- **Old scans / fax / degraded documents**: 300 DPI
- **Maximum useful DPI**: 300 DPI for most VLM OCR; higher DPI increases tokens without proportional accuracy gains

[VERIFIED] ([MDLOCRBMK-SC-PRS-DPI](https://theparselayer.com/posts/document-image-resolution-thresholds-for-reliable-ocr), [MDLOCRBMK-SC-NUL-BNCH](https://nullmirror.com/en/blog/2026-05-24-local-vision-language-ocr-benchmark/))

### 5. Proposed MODEL_INVENTORY.md Notes Additions

**Status 2026-12-07**: not applied. `MODEL_INVENTORY.md` carries OCR values in a generated `OCR` column from the registry `ocr` object (OpenOCR plus FlowX latency), not in Notes. The proposal below is kept as history.

Add OCR scores only for inventory models that appear in the selected benchmarks. Format: `OCR: [benchmark] [score]; [context]; [caveat]`.

#### FlowX GAUGE Document OCR (primary signal)

| Model | Proposed Note addition |
|-------|------------------------|
| claude-opus-5-5 | OCR: FlowX 97.8% ±3.8; hard-doc math 0% in OpenOCR (possible outlier). |
| claude-sonnet-5-5 | OCR: FlowX 97.5% ±3.9; best all-around doc OCR in inventory. |
| gemini-4-argon | OCR: FlowX 96.6% ±4.3; strong clean docs; OpenOCR hard 68.1% (math 80, tables 56). |
| gpt-6.1-terra | OCR: FlowX 94.9% ±4.9; cost-efficient clean-document OCR. |
| gpt-6.1-sol | OCR: FlowX 94.6% ±4.9; hard-document capability unverified. |
| grok-4.7 | OCR: FlowX 94.4% ±5.0; hard-document capability unverified. |
| claude-haiku-5-5 | OCR: FlowX 93.3% ±5.3; fast and cheap clean-document OCR. |
| gpt-6-luna | OCR: FlowX 87.8% ±6.6 clean; OpenOCR hard 38.2% ±7.7 (tables 24%, math 16%); Roboflow RF-OCRv2 low 59.8%. Best for clean web pages; weak on tables, scanned math, old scans. |
| gpt-5.4 | OCR: FlowX 89.2% ±6.3; older generation; consider newer GPT-6 family. |

#### OpenOCR (coverage fallback for models not in FlowX)

Use OpenOCR hard-document scores for inventory models such as Kimi, GLM, Qwen variants, and smaller open-source models that FlowX does not yet score. Example format: `OCR: OpenOCR hard [score]±[margin] ([category breakdown])`.

### 6. Proposed transcribe.md Workflow Updates

**Status 2026-12-07**: not applied; `transcribe.md` still holds its own 120 DPI rule and no part-splitting or `[OCR_DPI]` parameter. Open for a separate decision.

- Add a new GLOBAL-RULE: "Web-page screenshots: one full-page JPG, split into 2000 px parts with 100 px overlap; transcribe max 5 parts per turn."
- Update Mode C to specify JPG output, part splitting, and max 5 parts per prompt.
- Add a parameter `[OCR_DPI]` defaulting to 150 for web pages and 120 for PDFs.
- Mention that the default model `gpt-6-luna` suits clean pages; for tables or scanned content pick a model with high `Ta` or `Sc` values in the inventory `OCR` column.

## Risks and Limitations

- All scores are from public leaderboards, not from our own measurements.
- FlowX GAUGE uses synthetic documents; real-world performance may differ. It does not cover Kimi or GLM.
- OpenOCR hard scores have wide margins (±6-8) due to n=20 and only test hard documents.
- Roboflow RF-OCRv2 results are marked preliminary (one run per configuration).
- Many inventory models are `API untested` or `no_access`; their OCR scores could not be verified.

## Sources

- [MDLOCRBMK-SC-PRS-DPI](https://theparselayer.com/posts/document-image-resolution-thresholds-for-reliable-ocr) | theparselayer.com
- [MDLOCRBMK-SC-NUL-BNCH](https://nullmirror.com/en/blog/2026-05-24-local-vision-language-ocr-benchmark/) | nullmirror.com
- [MDLOCRBMK-SC-FLX-OCR](https://research.flowx.ai/benchmarks/ocr) | research.flowx.ai
- [MDLOCRBMK-SC-FLX-CHANGELOG](https://research.flowx.ai/benchmarks/changelog) | research.flowx.ai
- [MDLOCRBMK-SC-FLX-MODELS](https://research.flowx.ai/benchmarks/models) | research.flowx.ai
- [MDLOCRBMK-SC-OPN-RNKS](https://open-ocr.com/rankings) | open-ocr.com
- [MDLOCRBMK-SC-OPN-CHANGELOG](https://open-ocr.com/changelog) | open-ocr.com
- [MDLOCRBMK-SC-RBF-EVALS](https://playground.roboflow.com/evals/ocr) | playground.roboflow.com
- See `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]` for the full source list.

## Document History

**[2026-12-07 16:30]**
- Changed: status header, section 1 status to the final decision; sections 5 and 6 marked not applied; FlowX cadence claim marked unsupported; model-selection bullet points to the `OCR` column

**[2026-12-07 12:35]**
- Revised benchmark recommendation to hybrid model with coverage and cadence evidence
- Clarified that inventory model list comes from existing MODEL_INVENTORY.md, not from this research
- Added OpenOCR as coverage fallback for Kimi, Qwen, GLM, and open-source models

**[2026-12-07 12:05]**
- Initial recommendations created
