---
description: Transcribe PDFs, web pages, and images/screenshots to complete markdown with 100% content preservation
auto_execution_mode: 3
---

# Transcribe Workflow

Convert Portable Document Format (PDF) files, web pages, and standalone images (screenshots, photos, scans) to complete markdown files. **Nothing may be omitted.**

**Goal**: Complete markdown transcription with 100% content preservation

**Why**: Downstream analysis requires full text access without PDF rendering dependencies

## Scope

Transcription only; no summarization or content analysis. For exact counts, verbatim text, or a full inventory, transcribe first so the result can be re-verified.

## Trigger

- `/transcribe [PDF]` - PDF path, folder, PDF URL, or HTML web page URL
- `/transcribe [IMAGE]` - single JPG or image folder

## Required Skills

- @skills:pdf-tools for PDF to image conversion
- @skills:ms-playwright-mcp for web page screenshots
- @skills:llm-tools (`transcription/`) for script-backed transcription

## MUST-NOT-FORGET

- GLOBAL-RULES apply to ALL transcription contexts (rule 6: content rules live in `prompts/transcription.md`, not inlined here)
- Ensure complete file is stitched together and file path is noted
- Keep source images (rebuildable, not required for cleanup)
- `/verify` is OPTIONAL and is not expected to run. Page file deletion is NEVER gated on it
- `[SOURCE_FOLDER]/_markdown/` (folder of the original PDF; web page: working folder) contains ONLY the final stitched `[DocName].md`. Page files NEVER go there
- PDF page files live in `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/` and are deleted by the script after the byte-size check passes. Do not delete them manually; image-part markdown files stay available for `parts_stitched`
- Split only single JPGs and web screenshots, never PDF pages (GLOBAL-RULES rule 2)
- Chunked images require `parts_created` and `parts_stitched` guards; `/verify` remains optional (Step 2)

## Mandatory Re-read

- `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md` - content and formatting rules (Mode B and Image splitting)
- `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/judge.md` - quality criteria (CONTENT RULES)

## Prerequisites

- @skills:pdf-tools available for PDF to JPG conversion
- Script path: `[AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py`
- Image-splitting script: `[AGENT_FOLDER]/skills/llm-tools/transcription/split-image-into-parts.py`
- API keys file: `[WORKSPACE_FOLDER]/../.tools/.api-keys.txt` (Mode A)

## GLOBAL-RULES

Apply to ALL contexts before any context-specific steps.

1. **120 DPI** for PDF to JPG conversion - optimal balance of quality and processing speed
2. **6000 px parts with 200 px overlap** for single JPGs and web screenshots taller than 6000 px; leave images at or below 6000 px unchanged; never split PDF pages
3. **Write output immediately** after each chunk - do not wait until end
4. **No omissions** - every piece of content must be transcribed
5. **Keep source images** - rebuildable, useful for optional `/verify`
6. **Content rules apply** - read and follow `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md`

## Parameters

- **[PDF]** - Invocation argument: path or URL to a PDF file, folder containing PDFs, or HTML web page URL; no default
- **[IMAGE]** - Invocation argument: single JPG (`--input-file`) or folder of images (`--input-folder`); no default; the source image is never modified; a tall single JPG produces ordered parts
- **[WORKING_FOLDER]** - Session folder if active, otherwise workspace folder
- **[SOURCE_FOLDER]** - Parent folder of the local PDF or JPG; for a web page, `[WORKING_FOLDER]`
- **[DocName]** - Input filename stem; for a web page, `[domain]`
- **[domain]** - Hostname of the web page URL
- **[KEYS_FILE]** - Default `[WORKSPACE_FOLDER]/../.tools/.api-keys.txt`
- **[MODEL]** - Default `gpt-6-luna`
- **[WORKERS]** - Default `48`; use `12` per PDF when 2+ PDFs run in parallel
- **[MIN_SCORE]** - Default script value (`4.8`)

Precedence: invocation argument → derived input value → documented default

## Modes

- **Mode A - Script (default)** - API keys file exists. One runner call per PDF runs `transcribe-image-to-markdown.py --phase run` and returns the stitched `[DocName].md`.
- **Mode B - Prompt** - No API keys file. Run `--phase prepare` to convert to page images, then transcribe each page with `prompts/transcription.md`, then `--phase finish` to stitch and clean up.
- **Mode C - Web page** - Input is a URL to HTML. Screenshot the full page with Playwright, split it when taller than 6000 px, and transcribe using Mode A or B based on the keys fact.
- **Mode D - Standalone image** - Input is one JPG. Split it when taller than 6000 px, then transcribe the unchanged image or ordered parts using Mode A or B. Image folders remain unchanged and use Mode A or B directly.
- **2+ PDFs** - Mode A per PDF; launch up to 4 runner calls in parallel, largest PDF first.
- **PDF URL** - Download into `[WORKING_FOLDER]/_download_gitignore/` through a supervised runner, then apply Mode A or B.

# EXECUTION

## Step 1: Detect Mode

1. Determine the input: `[PDF]` file path, folder, or URL, or `[IMAGE]` single JPG or image folder.
2. Resolve `[WORKING_FOLDER]` (session folder if active, else workspace folder).
3. Check `[KEYS_FILE]` exists.
   - Exists → Mode A (default for all PDF inputs).
   - Missing → Mode B.
4. If `[PDF]` is a URL ending in `.pdf`, use the PDF URL route.
5. If `[PDF]` is a URL to HTML, use Mode C.
6. If `[PDF]` is 2+ PDFs, use the Multiple PDFs route.
7. If `[IMAGE]` is a single JPG, use Mode D. If it is an image folder, transcribe the folder unchanged using Mode A or B.

## Step 2: Execute by Mode

### Mode A - Script (single PDF)

Run the transcription script through the supervised runner. The script performs prepare, run, and finish in one call.

```text
[AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py --input-pdf [PDF] --phase run --working-folder [WORKING_FOLDER] --keys-file [KEYS_FILE] --model [MODEL] --workers [WORKERS] --min-score [MIN_SCORE]
```

1. Read the `GUARD` lines from runner stdout.
2. If `RESULT: PASSED`, the output is `[SOURCE_FOLDER]/_markdown/[DocName].md`.
3. On any `FAIL`, follow On Guard Failure.

### Mode B - Prompt (single PDF)

Use when the API keys file is missing.

1. **Prepare**: runner call `--phase prepare`.
   ```text
   [AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py --input-pdf [PDF] --phase prepare --working-folder [WORKING_FOLDER]
   ```
2. Read `GUARD` lines. If `pages_converted OK`, proceed.
3. Judgement: read `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md` once, then transcribe each JPG in `[WORKING_FOLDER]/_agentwork/.tmp_jpg_[DocName]/` into `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/page_NNN.md`. Max 4 pages per call.
4. **Finish**: runner call `--phase finish`.
   ```text
   [AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py --input-pdf [PDF] --phase finish --working-folder [WORKING_FOLDER]
   ```
5. If `RESULT: PASSED`, optionally run `/verify` as a Quality Gate (FR-14).
6. On any `FAIL`, follow On Guard Failure.

### Image splitting (Modes C and D)

Run the image-splitting script through the supervised runner. `[IMAGE_FILE]` is the standalone JPG or full-page web screenshot. `[IMAGE_PARTS_FOLDER]` is `[WORKING_FOLDER]/_agentwork/transcribe_image/[DocName]_parts` for Mode D or `[WORKING_FOLDER]/_agentwork/transcribe_web/[domain]_parts` for Mode C. `[FINAL_OUTPUT]` is the output path stated by the calling mode.

```text
[AGENT_FOLDER]/skills/llm-tools/transcription/split-image-into-parts.py --input-file [IMAGE_FILE] --output-folder [IMAGE_PARTS_FOLDER] --part-height 6000 --overlap 200
```

1. Read `GUARD: parts_created`. Continue only when `expected == actual`; otherwise follow On Guard Failure.
2. If `split=false`, transcribe `[IMAGE_FILE]` unchanged with `--input-file`. If `split=true`, transcribe `[IMAGE_PARTS_FOLDER]` with `--input-folder`; filenames define reading order.
3. Mode A, unchanged image: run `transcribe-image-to-markdown.py --input-file [IMAGE_FILE] --output-file [FINAL_OUTPUT] --keys-file [KEYS_FILE] --model [MODEL] --workers [WORKERS] --min-score [MIN_SCORE]`.
4. Mode A, split image: run `transcribe-image-to-markdown.py --input-folder [IMAGE_PARTS_FOLDER] --output-folder [WORKING_FOLDER]/_agentwork/transcribe_[DocName] --keys-file [KEYS_FILE] --model [MODEL] --workers [WORKERS] --min-score [MIN_SCORE]`.
5. Judgement (Mode B): transcribe the unchanged image or each part per `prompts/transcription.md`, maximum five image parts per call. Write an unchanged image directly to `[FINAL_OUTPUT]`. For split images, write each part transcription immediately to `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/[DocName]_part_NNN.md`.
6. Judgement: for split images, stitch part transcriptions in part-number order into `[FINAL_OUTPUT]`; preserve the formatting rules of `prompts/transcription.md`. Remove only content duplicated by the 200 px overlap between adjacent parts; preserve all other content.
7. For split images, emit `GUARD: parts_stitched OK expected=[N] actual=[N] output_bytes=[B]` only when all N contiguous part markdown files exist and the final output exists and is non-empty. Otherwise emit `GUARD: parts_stitched FAIL expected=[N] actual=[N]` and follow On Guard Failure. N = expected part count from `parts_created`; actual = contiguous part markdown file count; B = final output byte size.

### Mode C - Web page

Input is a URL to HTML.

1. Navigate with `mcp0_browser_navigate`.
2. Scroll full page and take a full-page screenshot to `[WORKING_FOLDER]/_agentwork/transcribe_web/[domain].png`.
3. Apply Image splitting with `[IMAGE_FILE]` set to the screenshot, then transcribe the unchanged screenshot or its ordered parts using Mode A or B based on the keys fact.
4. Output: `[WORKING_FOLDER]/_markdown/[domain].md`.
5. If any screenshot or part transcription score remains below `[MIN_SCORE]` after the normal refinement retry, the agent may re-take the screenshot once using 150 DPI equivalent (device scale factor `1.5625` at 96 CSS DPI) or another browser zoom factor. After recapture, repeat splitting and transcription for the complete page so part boundaries stay aligned. If no recapture is made or the retry still fails, follow On Guard Failure. PDF conversion remains 120 DPI.

### Mode D - Standalone image

Input is one JPG. Image folders skip splitting and use Mode A or B directly.

1. Apply Image splitting with `[IMAGE_FILE]` set to `[IMAGE]`, then transcribe the unchanged image or its ordered parts using Mode A or B based on the keys fact.
2. Output: `[SOURCE_FOLDER]/_markdown/[DocName].md`.
3. On any failed guard, follow On Guard Failure.

### Multiple PDFs

If `[PDF]` resolves to 2+ PDFs, sort by page count descending and process in parallel.

1. For the first 4 PDFs, launch 4 runner calls in one tool block (`Blocking: false`, `WaitMsBeforeAsync: 2000`) with `--workers 12` each.
2. Monitor with `command_status`.
3. When a terminal finishes and reports `RESULT: PASSED`, that PDF is done; launch the next unprocessed PDF in the freed terminal.
4. Continue until all PDFs report `RESULT: PASSED` or are handled via On Guard Failure.

### PDF URL

If `[PDF]` is a URL ending in `.pdf`:

1. Download the PDF into `[WORKING_FOLDER]/_download_gitignore/` through a supervised runner.
2. Then process the downloaded file with Mode A or B.

## Step 3: Report

- State the final output path(s).
- Summarize guard results and any pages or image parts that scored below `[MIN_SCORE]`.
- Log metadata to session NOTES.md (source, pages, model, score) per core-conventions.md.
- Next step: use the final markdown for downstream analysis; optionally run `/verify` for content review.

# On Guard Failure

Retry policy per failed guard:

- **input_found** (`file_not_found`, `no_pages_or_encrypted`), **parameters_valid**, **temp_removed** → Stop and report. Do not retry.
- **pages_converted**, **pages_transcribed**, **stitch_complete**, **parts_created** → Retry once (resume). The scripts skip or regenerate already-completed work.
- **parts_stitched** → Restore any missing part transcription and stitch once more; then stop and report if the guard still fails.
- **quality_scored** → Retry once with `--max-refinements` increased by 1. For Mode C, if the score still fails, apply the screenshot recapture retry in Mode C. Then stop and report the failing page or part list.
- Exit code 2 (`poppler_found` FAIL or script `--help` issue) → Show script `--help` once, correct the runner call, then retry.
- Any guard failing in 3 runs → Stop and report; add a PROBLEMS.md entry with the failing step and last error.

# Output

- Page images: `[WORKING_FOLDER]/_agentwork/.tmp_jpg_[DocName]/` (rebuildable; deleted on successful finish)
- Page and image-part markdown files: `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/` (PDF page files are deleted on successful finish)
- Final merged output: `[SOURCE_FOLDER]/_markdown/[DocName].md` (local PDF or JPG: next to the source; web page: working folder; `_markdown/` holds only final files)
- Downloaded PDFs: `[WORKING_FOLDER]/_download_gitignore/`
- Web screenshots: `[WORKING_FOLDER]/_agentwork/transcribe_web/[domain].png`
- Web screenshot parts: `[WORKING_FOLDER]/_agentwork/transcribe_web/[domain]_parts/`
- Standalone image parts: `[WORKING_FOLDER]/_agentwork/transcribe_image/[DocName]_parts/`

## Agent-Created Folders

- `_markdown/` - role: markdown; parent: `[SOURCE_FOLDER]`; content: ONLY the final stitched `[DocName].md` files
- `_agentwork/.tmp_jpg_[DocName]/` - role: agentwork; content: JPG page images; deleted after successful finish
- `_agentwork/transcribe_[DocName]/` - role: agentwork; content: one markdown file per page or image part; PDF page files are deleted after successful finish
- `_agentwork/transcribe_web/[domain]_parts/` - role: agentwork; content: ordered web screenshot parts
- `_agentwork/transcribe_image/[DocName]_parts/` - role: agentwork; content: ordered standalone image parts
- `_download_gitignore/` - role: download; parent: working folder; content: downloaded PDFs

# CONTENT RULES

Apply to ALL transcription output regardless of mode. All content formatting rules live in `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md`. Read that file for the exact format; do not duplicate it here. Quality criteria for scoring a transcription: `prompts/judge.md`.
