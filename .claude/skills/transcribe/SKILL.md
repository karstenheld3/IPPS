---
name: transcribe
description: Transcribe PDFs, web pages, and images/screenshots to complete markdown with 100% content preservation
disable-model-invocation: true
---

# Transcribe Workflow

Convert Portable Document Format (PDF) files, web pages, and standalone images (screenshots, photos, scans) to complete markdown files. **Nothing may be omitted.**

**Use this when**: a task needs exact counts, verbatim text, or a full inventory from images, scans, or PDFs. Transcribe first - OCR-and-count in one pass overloads the agent and leaves nothing to re-verify.

**Goal**: Complete markdown transcription with 100% content preservation

**Why**: Downstream analysis requires full text access without PDF rendering dependencies

## Required Skills

- @skills:pdf-tools for PDF to image conversion
- @skills:ms-playwright-mcp for web page screenshots
- @skills:llm-tools (`transcription/`) for script-backed transcription
- Transcription content and formatting instructions live in `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md` and `prompts/judge.md`. Reference these files, never copy their content into this workflow

## MUST-NOT-FORGET

- GLOBAL-RULES apply to ALL transcription contexts (rule 5: content rules live in `prompts/transcription.md`, not inlined here)
- Ensure complete file is stitched together and file path is noted
- Keep source images (rebuildable, not required for cleanup)
- `/verify` is OPTIONAL and is not expected to run. Page file deletion is NEVER gated on it
- `[SOURCE_FOLDER]/_markdown/` (folder of the original PDF; web page: working folder) contains ONLY the final stitched `[DocName].md`. Page files NEVER go there
- Page files live in `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/` and are deleted by the script after the byte-size check passes. Do not delete them manually

## Prerequisites

- @skills:pdf-tools available for PDF to JPG conversion
- Script path: `[AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py`
- API keys file: `[WORKSPACE_FOLDER]/../.tools/.api-keys.txt` (Mode A)

## GLOBAL-RULES

Apply to ALL contexts before any context-specific steps.

1. **120 DPI** for PDF to JPG conversion - optimal balance of quality and processing speed
2. **Write output immediately** after each chunk - do not wait until end
3. **No omissions** - every piece of content must be transcribed
4. **Keep source images** - rebuildable, useful for optional `/verify`
5. **Content rules apply** - read and follow `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md`

## Parameters

- **[PDF]** - Path or URL to a PDF file, or a folder containing PDFs
- **[IMAGE]** - Single image file (`--input-file`) or folder of images (`--input-folder`) for direct transcription; uses the existing image path unchanged
- **[WORKING_FOLDER]** - Session folder if a session is active, otherwise workspace folder
- **[KEYS_FILE]** - Default `[WORKSPACE_FOLDER]/../.tools/.api-keys.txt`
- **[MODEL]** - Default `gpt-6-luna` (switched 2026-12-02 from `gpt-5.4-nano` after `GLOB-FL-0011`)
- **[WORKERS]** - Default `48`; use `12` per PDF when 2+ PDFs run in parallel
- **[MIN_SCORE]** - Default script value (`4.8`)

## Modes

- **Mode A - Script (default)** - API keys file exists. One runner call per PDF runs `transcribe-image-to-markdown.py --phase run` and returns the stitched `[DocName].md`.
- **Mode B - Prompt** - No API keys file. Run `--phase prepare` to convert to page images, then transcribe each page with `prompts/transcription.md`, then `--phase finish` to stitch and clean up.
- **Mode C - Web page** - Input is a URL to HTML. Screenshot the full page with Playwright and transcribe the single image using Mode A or B based on the keys fact.
- **2+ PDFs** - Mode A per PDF; launch up to 4 runner calls in parallel, largest PDF first.
- **PDF URL** - Download into `[WORKING_FOLDER]/_download_gitignore/` through a supervised runner, then apply Mode A or B.

# EXECUTION

## Step 1: Detect Mode

1. Determine `[PDF]`: file path, folder, or URL.
2. Resolve `[WORKING_FOLDER]` (session folder if active, else workspace folder).
3. Check `[KEYS_FILE]` exists.
   - Exists → Mode A (default for all PDF inputs).
   - Missing → Mode B.
4. If `[PDF]` is a URL ending in `.pdf`, use the PDF URL route.
5. If `[PDF]` is a URL to HTML, use Mode C.
6. If `[PDF]` is 2+ PDFs, use the Multiple PDFs route.

## Step 2: Execute by Mode

### Mode A - Script (single PDF)

Run the transcription script through the supervised runner. The script performs prepare, run, and finish in one call.

```text
[AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py --input-pdf [PDF] --phase run --working-folder [WORKING_FOLDER] --keys-file [KEYS_FILE] --model [MODEL] --workers [WORKERS] --min-score [MIN_SCORE]
```

1. Read the `GUARD` lines from runner stdout.
2. If `RESULT: PASSED`, the output is `[PDF folder]/_markdown/[DocName].md`.
3. On any `FAIL`, follow On Guard Failure.

### Mode B - Prompt (single PDF)

Use when the API keys file is missing.

1. **Prepare**: runner call `--phase prepare`.
   ```text
   [AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py --input-pdf [PDF] --phase prepare --working-folder [WORKING_FOLDER]
   ```
2. Read `GUARD` lines. If `pages_converted OK`, proceed.
3. **Transcribe pages**: read `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md` once, then transcribe each JPG in `[WORKING_FOLDER]/_agentwork/.tmp_jpg_[DocName]/` into `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/page_NNN.md`. Max 4 pages per call.
4. **Finish**: runner call `--phase finish`.
   ```text
   [AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py --input-pdf [PDF] --phase finish --working-folder [WORKING_FOLDER]
   ```
5. If `RESULT: PASSED`, optionally run `/verify` as a Quality Gate (FR-14).
6. On any `FAIL`, follow On Guard Failure.

### Mode C - Web page

Input is a URL to HTML.

1. Navigate with `mcp0_browser_navigate`.
2. Scroll full page and take a full-page screenshot to `[WORKING_FOLDER]/_agentwork/transcribe_web/[domain].png`.
3. Transcribe the screenshot using Mode A or B based on the keys fact.
4. Output: `[WORKING_FOLDER]/_markdown/[domain].md`.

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
- Summarize guard results and any pages that scored below `[MIN_SCORE]`.
- Log metadata to session NOTES.md (source, pages, model, score) per core-conventions.md.

# On Guard Failure

Retry policy per failed guard:

- **input_found** (`file_not_found`, `no_pages_or_encrypted`), **temp_removed** → Stop and report. Do not retry.
- **pages_converted**, **pages_transcribed**, **stitch_complete** → Retry once (resume). The script skips already-completed work.
- **quality_scored** → Retry once with `--max-refinements` increased by 1, then stop and report the failing page list.
- Exit code 2 (`poppler_found` FAIL or script `--help` issue) → Show script `--help` once, correct the runner call, then retry.

# Output

- Page images: `[WORKING_FOLDER]/_agentwork/.tmp_jpg_[DocName]/` (rebuildable; deleted on successful finish)
- Page markdown files: `[WORKING_FOLDER]/_agentwork/transcribe_[DocName]/` (deleted on successful finish)
- Final merged output: `[SOURCE_FOLDER]/_markdown/[DocName].md` (default: next to the original PDF; `_markdown/` holds only final files)
- Downloaded PDFs: `[WORKING_FOLDER]/_download_gitignore/`
- Web screenshots: `[WORKING_FOLDER]/_agentwork/transcribe_web/[domain].png`

## Agent-Created Folders

- `_markdown/` - role: markdown; parent: `[SOURCE_FOLDER]`; content: ONLY the final stitched `[DocName].md` files
- `_agentwork/.tmp_jpg_[DocName]/` - role: agentwork; content: JPG page images; deleted after successful finish
- `_agentwork/transcribe_[DocName]/` - role: agentwork; content: one markdown file per page; deleted after successful finish
- `_download_gitignore/` - role: download; parent: working folder; content: downloaded PDFs

# CONTENT RULES

Apply to ALL transcription output regardless of mode. All content formatting rules live in `[AGENT_FOLDER]/skills/llm-tools/transcription/prompts/transcription.md`. Read that file for the exact format; do not duplicate it here. Quality criteria for scoring a transcription: `prompts/judge.md`.

## Document History

**[2026-11-24 19:15]**
- Rewrote workflow per IS-26: Parameters, Modes A/B/C, single runner call for Mode A, Mode B prepare/Judgement/finish, On Guard Failure, removed PowerShell stitch and long-document strategy.

**[2026-09-12 09:00]**
- Initial transcription workflow created
