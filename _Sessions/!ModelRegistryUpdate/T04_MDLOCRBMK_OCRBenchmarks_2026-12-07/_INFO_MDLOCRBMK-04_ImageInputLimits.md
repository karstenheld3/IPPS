# INFO: Image Input Limits for Vision Models

**Doc ID**: MDLOCRBMK-IN04
**Goal**: Document practical image input limits (pixels, patches, tokens, count, cost) for the providers whose models are in MODEL_INVENTORY.md
**Timeline**: Created 2026-12-07, Updated 2 times (2026-12-07 - 2026-12-07)
**Depends on**: `_INFO_MDLOCRBMK-02_Sources.md [MDLOCRBMK-IN02]`
**Status**: research finding; not applied to `transcribe.md` (decision open, `[MDLOCRBMK-IN07]` section 6). Some `[VERIFIED]` labels rest on search excerpts only (`[MDLOCRBMK-IN08]` section 1)

## Summary

Each major vision provider resizes and tokenizes images differently. [VERIFIED] For the transcribe.md workflow, which sends JPG document parts, the limiting factors are: (1) per-image pixel or patch budget, which determines whether the image is rejected or downscaled; (2) tokens per image, which drives cost and context-window consumption; and (3) images per request, which determines how many 2000 px page parts can be packed into one prompt. [ASSUMED] OpenAI's patch-based pricing, Anthropic's 28-px patch grid, and Google's tile-based pricing all reward sending fewer, appropriately sized images over many tiny crops.

## OpenAI

- **Formats**: PNG, JPEG, WebP, non-animated GIF [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).
- **Payload**: up to 512 MB per request [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).
- **Image count**: up to 1,500 images per request [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).
- **Patch limit**: up to 30,000 patches per image after model-specific resizing; images exceeding this are rejected, not rescaled [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).
- **Detail levels**: `low`, `high`, `original`, `auto`. For OCR, `original` is recommended when supported [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).
- **gpt-6-astra / gpt-6 family**: `low` fits in 512x512; `high` allows up to 2,500 patches and 65,535 px max dimension; `original` preserves dimensions but rejects if >30,000 patches [VERIFIED] ([MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).
- **Tokens**: patch-based; use calculator for exact values. Example: 1024x1024 at `high` = ~1,229 tokens; 2048x2048 at `high` = 3,000 tokens after resizing to fit 2,500-patch budget [VERIFIED] ([MDLOCRBMK-SC-OAI-CALC](https://developers.openai.com/api/docs/guides/image-cost-calculator), [MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision)).

## Anthropic Claude

- **Formats**: base64, URL, file_id [VERIFIED] ([MDLOCRBMK-SC-ANT-VISN](https://platform.claude.com/docs/en/build-with-claude/vision)).
- **Image count**: 600 per request for most models; 100 per request for 200k-context models [VERIFIED] ([MDLOCRBMK-SC-ANT-VISN](https://platform.claude.com/docs/en/build-with-claude/vision)).
- **Max dimensions**: 8000x8000 px per image [VERIFIED] ([MDLOCRBMK-SC-ANT-VISN](https://platform.claude.com/docs/en/build-with-claude/vision)).
- **Size**: 10 MB per image after base64 encoding [VERIFIED] ([MDLOCRBMK-SC-ANT-VISN](https://platform.claude.com/docs/en/build-with-claude/vision)).
- **Token formula**: ceil(width/28) * ceil(height/28), after downscaling to tier limit [VERIFIED] ([MDLOCRBMK-SC-ANT-VISN](https://platform.claude.com/docs/en/build-with-claude/vision), [MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates)).
- **Resolution tiers**:
  - Standard (Opus/Sonnet 4.6, 4.5, Haiku 4.5): max long edge 1568 px, max visual tokens 1568 [VERIFIED] ([MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates)).
  - High-resolution (Claude 4.7+, Opus 5, Sonnet 5, Fable/Mythos): max long edge 2576 px, max visual tokens 4784 [VERIFIED] ([MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates)).
- **Many-image limit**: if a request contains >20 image blocks, every image must be <= ~2000 px per side [VERIFIED] ([MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates)).

## Google Gemini

- **Image count**: up to 3,600 images per request [VERIFIED] ([MDLOCRBMK-SC-GEM-IMGS](https://aistudio.google.com/docs/image-understanding)).
- **Tokenization**: 258 tokens if both dimensions <= 384 px; otherwise tiled into 768x768 tiles, each 258 tokens [VERIFIED] ([MDLOCRBMK-SC-GEM-IMGS](https://aistudio.google.com/docs/image-understanding)).
- **Media resolution** (Gemini 4/3): `low` 280 tokens, `medium` 560, `high` 1120, `ultra_high` 2240 per image [VERIFIED] ([MDLOCRBMK-SC-GEM-MRES](https://aistudio.google.com/docs/media-resolution)).
- **Recommended**: `high` for most image analysis; `medium`/`low` for cost/latency when fine detail is less critical [VERIFIED] ([MDLOCRBMK-SC-GEM-MRES](https://aistudio.google.com/docs/media-resolution)).
- **Max scaled resolution**: images scaled to 3072x3072 while preserving aspect ratio [VERIFIED] ([MDLOCRBMK-SC-GEM-IMGS](https://aistudio.google.com/docs/image-understanding)).

## Practical Limit for 2000 px Page Parts

If transcribe.md splits a web-page screenshot into 2000 px high parts with a typical viewport width of ~1440 px:
- **OpenAI gpt-6-astra**: the patch size is not stated on the pages read, so the patch count of a 1440x2000 image cannot be computed here [ASSUMED: gap]. At `high` (2,500-patch budget) the image is downscaled; at `original` it keeps its dimensions when it stays under 65,535 px per side and under 30,000 patches, otherwise it is rejected.
- **Anthropic standard tier**: ceil(1440/28)*ceil(2000/28) = 52*72 = 3744 tokens, exceeding 1568 token budget; image would be downscaled. High-res tier (4784 tokens) would accept it but is more expensive.
- **Gemini high**: fixed 1120 tokens per image regardless of dimensions (within limits), so a 1440x2000 image costs 1120 tokens.

This means the 2000 px split strategy is viable but the same physical page content costs different token amounts per provider.

## Recommendations

1. **Max part size**: keep each JPG part <= 2000 px height and <= 1440 px width to stay within common downscaling budgets.
2. **Max parts per prompt**: 5 parts per prompt fits easily within all provider image-count limits and leaves room for system/user text.
3. **Detail setting**: use provider default (`auto` for OpenAI, standard tier for Anthropic, `high` for Gemini) unless the page has very fine text; higher detail rarely pays off for OCR on clean web pages.
4. **DPI control**: render/scan pages at the lowest DPI that still gives good OCR; higher DPI increases pixel dimensions and token cost without proportional accuracy gains (see IN05).

## Sources

- [MDLOCRBMK-SC-OAI-IMGS](https://developers.openai.com/api/docs/guides/images-vision) | developers.openai.com
- [MDLOCRBMK-SC-OAI-CALC](https://developers.openai.com/api/docs/guides/image-cost-calculator) | developers.openai.com
- [MDLOCRBMK-SC-ANT-VISN](https://platform.claude.com/docs/en/build-with-claude/vision) | platform.claude.com
- [MDLOCRBMK-SC-ANT-CRDS](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates) | platform.claude.com
- [MDLOCRBMK-SC-GEM-IMGS](https://aistudio.google.com/docs/image-understanding) | aistudio.google.com
- [MDLOCRBMK-SC-GEM-MRES](https://aistudio.google.com/docs/media-resolution) | aistudio.google.com

## Document History

**[2026-12-07 16:30]**
- Fixed: OpenAI paragraph of "Practical Limit for 2000 px Page Parts" (removed a self-contradicting patch estimate; patch size stated as unknown)
- Added: Timeline and status line

**[2026-12-07 12:30]**
- Added inline markdown links to all source IDs

**[2026-12-07 11:50]**
- Initial image input limits documented
