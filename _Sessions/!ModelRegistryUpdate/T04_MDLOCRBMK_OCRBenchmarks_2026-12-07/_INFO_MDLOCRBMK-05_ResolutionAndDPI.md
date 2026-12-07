# INFO: Resolution and DPI for OCR

**Doc ID**: MDLOCRBMK-IN05
**Goal**: Define minimum image resolution (DPI / PPI) that preserves OCR quality for the transcribe.md workflow
**Timeline**: Created 2026-12-07, Updated 2 times (2026-12-07 - 2026-12-07)
**Depends on**: `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]`
**Status**: research finding; not applied to `transcribe.md`, which keeps its 120 DPI rule for PDF to JPG (decision open, `[MDLOCRBMK-IN07]` section 6). Some `[VERIFIED]` labels rest on search excerpts only (`[MDLOCRBMK-IN08]` section 1)

## Summary

Empirical sweeps show that OCR accuracy improves sharply with resolution up to about 150 DPI, then flattens. [VERIFIED] For GPT-4.1, word accuracy rose from 1.1% at 15 DPI to 98.5% at 150 DPI and 99.0% at 300 DPI ([MDLOCRBMK-SC-PRS-DPI](https://theparselayer.com/posts/document-image-resolution-thresholds-for-reliable-ocr)). [VERIFIED] For context-independent single-character recognition with MLLMs, performance matches conventional OCR around 300 ppi and drops significantly below 150 ppi ([MDLOCRBMK-SC-ARX-RES](https://arxiv.org/abs/2503.23667)). [VERIFIED] A local-VLM benchmark found 150 DPI to be the best default for qwen2.5vl:7b across text, tables, and math, beating 200 DPI and 300 DPI on speed/accuracy trade-off ([MDLOCRBMK-SC-NUL-BNCH](https://nullmirror.com/en/blog/2026-05-24-local-vision-language-ocr-benchmark/)). [ASSUMED] For the transcribe.md workflow, 150 DPI is the practical minimum; 120 DPI may be acceptable for clean, large text; 300 DPI is overkill for most web pages.

## Key Findings

### GPT-4.1 DPI sweep (May 2025)

| DPI | Word accuracy |
|-----|---------------|
| 15  | 1.1% |
| 30  | 64.4% |
| 60  | 82.1% |
| 120 | 93.4% |
| 150 | 98.5% |
| 300 | 99.0% |

[VERIFIED] ([MDLOCRBMK-SC-PRS-DPI](https://theparselayer.com/posts/document-image-resolution-thresholds-for-reliable-ocr))

### MLLM single-character recognition

- At 300 ppi, MLLMs match conventional OCR accuracy.
- Below 150 ppi, MLLM performance drops significantly.
- Conventional OCR (Azure OCR) remains stable at lower resolutions.

[VERIFIED] ([MDLOCRBMK-SC-ARX-RES](https://arxiv.org/abs/2503.23667))

### Local VLM benchmark (nullmirror, 2026-05)

- Tested at 150, 200, 300 DPI on general text, tables, formulas, diagrams, and manga.
- Recommended default: 150 DPI + qwen2.5vl:7b.
- Higher DPI increased processing burden without proportional accuracy gains.

[VERIFIED] ([MDLOCRBMK-SC-NUL-BNCH](https://nullmirror.com/en/blog/2026-05-24-local-vision-language-ocr-benchmark/))

## Provider Guidance

- **OpenAI**: For OCR, use `detail: original` when supported. Images are still resized to fit patch budgets, so very high DPI increases token cost without quality gain. [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision))
- **Anthropic**: Standard tier downscales to <=1568 px long edge / 1568 tokens; high-res tier to <=2576 px / 4784 tokens. A 150-DPI A4 scan (1075x1520 px) exceeds standard token budget and is resized to 924x1307. [VERIFIED] ([MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates))
- **Google Gemini**: Fixed tokens per image by `media_resolution` setting; choose `high` (1120 tokens) for documents. Resolution above the downscale limit does not help. [VERIFIED] ([MDLOCRBMK-SC-GEM-MRES](https://aistudio.google.com/docs/media-resolution))

## Practical Guidance for transcribe.md

1. **Default render DPI**: 150 DPI for web-page screenshots and PDF-to-JPG conversion. The current transcribe.md GLOBAL-RULE uses 120 DPI for PDFs; 150 DPI would raise it for a larger OCR safety margin (GPT-4.1: 93.4% at 120 DPI, 98.5% at 150 DPI).
2. **Minimum acceptable DPI**: 120 DPI for clean, large text; 150 DPI for mixed layouts, tables, or smaller fonts.
3. **Maximum useful DPI**: 300 DPI for archival scans; beyond 300 DPI, token cost grows while accuracy gains are marginal.
4. **When to deviate**: Use 300 DPI for old scans, fax, or degraded documents; use 120 DPI or lower for clean screenshots where text is already large.

## DPI and Part Height

- At a fixed part height of 2000 px, a 150-DPI part covers 13.3 inches of page height and a 120-DPI part 16.7 inches (2000 / DPI), so higher DPI means more parts per page. The trade-off is accuracy against number of parts and tokens.

## Sources

- [MDLOCRBMK-SC-PRS-DPI](https://theparselayer.com/posts/document-image-resolution-thresholds-for-reliable-ocr) | theparselayer.com
- [MDLOCRBMK-SC-ARX-RES](https://arxiv.org/abs/2503.23667) | arxiv.org
- [MDLOCRBMK-SC-NUL-BNCH](https://nullmirror.com/en/blog/2026-05-24-local-vision-language-ocr-benchmark/) | nullmirror.com
- [MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision) | developers.openai.com
- [MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates) | platform.claude.com
- [MDLOCRBMK-SC-GEM-MRES](https://aistudio.google.com/docs/media-resolution) | aistudio.google.com

## Document History

**[2026-12-07 16:30]**
- Fixed: contradictory sentence about the 120 DPI transcribe.md rule; answered open question moved to section "DPI and Part Height" with the computed page heights
- Added: Timeline and status line

**[2026-12-07 12:30]**
- Added inline markdown links to all source IDs

**[2026-12-07 11:55]**
- Initial resolution and DPI guidance documented
