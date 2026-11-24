---
description: Transcribe PDFs, web pages, and images/screenshots to complete markdown with 100% content preservation
auto_execution_mode: 3
---

# Transcribe Workflow

Convert Portable Document Format (PDF) files, web pages, and standalone images (screenshots, photos, scans) to complete markdown files. **Nothing may be omitted.**

**Use this when**: a task needs exact counts, verbatim text, or a full inventory from images, scans, or PDFs. Transcribe first - OCR-and-count in one pass overloads the agent and leaves nothing to re-verify.

**Goal**: Complete markdown transcription with 100% content preservation

**Why**: Downstream analysis requires full text access without PDF rendering dependencies

## Required Skills

- @skills:pdf-tools for PDF to image conversion
- @skills:ms-playwright-mcp for web page screenshots
- @skills:llm-tools (optional, `transcription/`) for advanced LLM-based transcription
- Transcription content and formatting instructions live in `.devin/skills/llm-tools/transcription/prompts/transcription.md` and `prompts/judge.md`. Reference these files, never copy their content into this workflow

## MUST-NOT-FORGET

- GLOBAL-RULES apply to ALL transcription contexts (rule 5: content rules live in `prompts/transcription.md`, not inlined here)
- Ensure complete file is stitched together and file path is noted
- Keep source images (rebuildable, not required for cleanup)
- `/verify` is OPTIONAL and is not expected to run. Page file deletion is NEVER gated on it
- `[SOURCE_FOLDER]/_markdown/` (folder of the original PDF; web page: working folder) contains ONLY the final stitched `[DocName].md`. Page files NEVER go there
- Page files live in `[WORKING_FOLDER]/_agentwork/.tmp_pages_[DocName]/` and are deleted IMMEDIATELY after stitching once a byte-size check confirms the final file matches the sum of the page files. Mismatch: keep page files, re-stitch, recheck

## Prerequisites

- @skills:pdf-tools available for PDF to JPG conversion
- For TRANSCRIBE_SCRIPT: @skills:llm-tools skill + API keys file required
- For TRANSCRIBE_PROMPT: No additional prerequisites

## GLOBAL-RULES

Apply to ALL contexts before any context-specific steps.

1. **120 DPI** for PDF to JPG conversion - optimal balance of quality and processing speed
2. **Write output immediately** after each chunk - do not wait until end
3. **No omissions** - every piece of content must be transcribed
4. **Keep source images** - rebuildable, useful for optional `/verify`
5. **Content rules apply** - read and follow `.devin/skills/llm-tools/transcription/prompts/transcription.md`

## Source Types

- **Local PDF** - File path ends in `.pdf` → Convert to JPG, transcribe
- **URL to PDF** - URL ends in `.pdf` → Download first, then process
- **Web page** - URL to HTML → Screenshot, transcribe
- **Local image(s)** - One file or a folder of `.jpg`/`.jpeg`/`.png` → transcribe directly, no conversion step; a folder of related images is one TRANSCRIBE_SINGLE document

# CONTEXT-SPECIFIC

Two dimensions determine the execution path:

**Method** (detected in Step 1):
- **TRANSCRIBE_SCRIPT** - `transcribe-image-to-markdown.py` with ensemble + judge + refinement. Requires @skills:llm-tools skill + API keys.
- **TRANSCRIBE_PROMPT** - Agent reads `prompts/transcription.md` directly and follows it per page. Fallback when skill or keys unavailable.

**Scope** (determined by input):
- **TRANSCRIBE_SINGLE** - One PDF or web page
- **TRANSCRIBE_MULTI** - Multiple independent PDFs

## TRANSCRIBE_SCRIPT + TRANSCRIBE_SINGLE

Prepare source first (see Source Preparation Reference), then run script. Script handles page parallelism internally via `--workers` and loads `prompts/transcription.md` / `prompts/judge.md` automatically (default path, no flag needed; override with `--transcribe-prompt-file` / `--judge-prompt-file`).

```powershell
$venv = "../.tools/llm-venv/Scripts/python.exe"
$skill = "[AGENT_FOLDER]/skills/llm-tools/transcription"

# Single page transcription
& $venv "$skill/transcribe-image-to-markdown.py" `
    --input-file "../.tools/_pdf_to_jpg_converted/[NAME]/page_001.jpg" `
    --output-file "[WORKING_FOLDER]/_agentwork/.tmp_pages_[DocName]/page001.md" `
    --keys-file "[WORKSPACE_FOLDER]\..\.tools\.api-keys.txt" `
    --model gpt-5.4-nano `
    --workers 48

# Batch mode (entire folder, multiple pages = single document)
& $venv "$skill/transcribe-image-to-markdown.py" `
    --input-folder "../.tools/_pdf_to_jpg_converted/[NAME]/" `
    --output-folder "[WORKING_FOLDER]/_agentwork/.tmp_pages_[DocName]/" `
    --keys-file "[WORKSPACE_FOLDER]\..\.tools\.api-keys.txt" `
    --model gpt-5.4-nano `
    --initial-candidates 1 `
    --workers 48
```

After script completes, proceed to Step 3 (Stitch).

## TRANSCRIBE_SCRIPT + TRANSCRIBE_MULTI

Process multiple independent PDFs in parallel across agent terminals.

**Limits**: Max 4 concurrent agent terminals (Devin limit). Each runs `--workers 12` (12 per document, multi-document mode).

### Process

1. Convert ALL PDFs to JPG first (single terminal, sequential - fast I/O-bound step)
2. Count pages per PDF. Sort by page count descending.
3. Launch first 4 PDFs in 4 terminals (`run_command`, `Blocking: false`, `WaitMsBeforeAsync: 2000`)
4. Monitor with `command_status`. When a terminal finishes:
   - Stitch that PDF's pages into final .md file (Step 3)
   - If unprocessed PDFs remain, launch the next one in that terminal
5. Repeat until all PDFs are transcribed and stitched

### Rules

- One PDF per terminal at a time (script handles page parallelism internally)
- Start with the largest PDFs first so small ones fill gaps at the end
- No aggregation scripts - each `run_command` processes exactly one PDF
- Monitor and react: stitch immediately, then reuse freed terminal
- All 4 initial `run_command` calls in one tool call block (parallel launch)

## TRANSCRIBE_PROMPT + TRANSCRIBE_SINGLE

Prepare source first (see Source Preparation Reference), then process in 4-page chunks. **Maximum 4 pages per transcription call.** Read `.devin/skills/llm-tools/transcription/prompts/transcription.md` once before the first chunk and apply it to every page in every chunk.

### Create Output File

```markdown
# [Document Title]

<!-- TRANSCRIPTION PROGRESS
Chunk: 1 of [total_chunks]
Pages completed: 0 of [total]
-->

## Table of Contents
[Generate after first pass or from PDF Table of Contents (TOC)]
```

### For Each Chunk (pages 1-4, 5-8, 9-12, etc.)

1. Read up to 4 page images:
```
read_file(file_path: "[path]_page001.jpg")
read_file(file_path: "[path]_page002.jpg")
read_file(file_path: "[path]_page003.jpg")
read_file(file_path: "[path]_page004.jpg")
```

2. Transcribe each page per `prompts/transcription.md` - no omissions

3. Append to output file IMMEDIATELY - do not wait until end

4. Update progress marker:
```markdown
<!-- TRANSCRIPTION PROGRESS
Chunk: 2 of 5
Pages completed: 4 of 20
-->
```

5. Continue with next chunk until all pages processed

After all chunks complete, proceed to Step 3 (Stitch).

## TRANSCRIBE_PROMPT + TRANSCRIBE_MULTI

Process each PDF sequentially using the TRANSCRIBE_PROMPT + TRANSCRIBE_SINGLE process above. No terminal parallelism (agent transcribes inline).

## No Context Match

If method or scope is unclear, ask user:
1. Is `transcribe-image-to-markdown.py` available with API keys?
2. How many documents need transcription?

# EXECUTION

## Step 1: Detect Method and Scope

### Method Detection

```powershell
# Check for llm-tools skill (transcription function)
$skillPath = "[AGENT_FOLDER]/skills/llm-tools/transcription/transcribe-image-to-markdown.py"
$keysFile = "[WORKSPACE_FOLDER]\..\.tools\.api-keys.txt"
$hasSkill = Test-Path $skillPath
$hasKeys = Test-Path $keysFile

if ($hasSkill -and $hasKeys) {
    Write-Host "METHOD: TRANSCRIBE_SCRIPT (llm-tools skill)"
} else {
    Write-Host "METHOD: TRANSCRIBE_PROMPT (built-in)"
    if (-not $hasSkill) { Write-Host "  - Missing: $skillPath" }
    if (-not $hasKeys) { Write-Host "  - Missing: $keysFile" }
}
```

### Scope Detection

- **TRANSCRIBE_SINGLE**: User provides one PDF or web page
- **TRANSCRIBE_MULTI**: User provides multiple PDFs or a folder of PDFs

## Step 2: Route to Context-Specific Process

**STOP - Do NOT prepare sources or convert PDFs here.** Each context-specific section handles its own preparation, conversion, counting, and transcription.

Based on method and scope detected in Step 1, jump to:
- **TRANSCRIBE_SCRIPT + TRANSCRIBE_SINGLE** - Single PDF, script handles page parallelism
- **TRANSCRIBE_SCRIPT + TRANSCRIBE_MULTI** - Multiple PDFs, 4 parallel terminals
- **TRANSCRIBE_PROMPT + TRANSCRIBE_SINGLE** - Single PDF, manual 4-page chunks
- **TRANSCRIBE_PROMPT + TRANSCRIBE_MULTI** - Multiple PDFs, sequential inline

After the context-specific process completes, return here and continue with Step 3 (Stitch).

## Step 3: Stitch Transcribed Pages

After batch transcription completes, merge individual page files into single output.

For TRANSCRIBE_SCRIPT + TRANSCRIBE_MULTI, stitching happens inline during the context-specific process.

```powershell
$folder = "[WORKING_FOLDER]/_agentwork/.tmp_pages_[DocName]"

# Resolve SOURCE_FOLDER through the filesystem so _markdown shares its byte representation
$sourceFolderName = Split-Path "[SOURCE_FOLDER]" -Leaf
$sourceParent = Split-Path "[SOURCE_FOLDER]" -Parent
$sourceItem = Get-ChildItem -LiteralPath $sourceParent | Where-Object {
  $_.Name.Normalize([System.Text.NormalizationForm]::FormC) -eq $sourceFolderName.Normalize([System.Text.NormalizationForm]::FormC)
} | Select-Object -First 1
if (-not $sourceItem) { throw "Could not resolve [SOURCE_FOLDER]" }
$markdownFolder = Join-Path $sourceItem.FullName "_markdown"
if (-not (Test-Path -LiteralPath $markdownFolder)) {
  $null = New-Item -ItemType Directory -Path $markdownFolder
}
$verified = Get-ChildItem -LiteralPath $sourceItem.FullName | Where-Object { $_.Name -eq "_markdown" }
if (-not $verified) { throw "Failed to verify _markdown folder under $($sourceItem.FullName)" }

$output = Join-Path $markdownFolder "[DocName].md"  # No suffix like _COMPLETE
$files = Get-ChildItem $folder -Filter "*.md" | Where-Object { $_.Name -notlike "_*" } | Sort-Object Name
$content = @()
$pageNum = 1
foreach ($file in $files) {
    # Page marker BEFORE content (first page gets marker too)
    if ($pageNum -eq 1) {
        $content += "<!-- Page {0:D3} -->`n`n" -f $pageNum
    } else {
        $content += "`n---`n<!-- Page {0:D3} -->`n`n" -f $pageNum
    }
    $content += (Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8).TrimEnd()   # without -Encoding, PowerShell 5.1 reads UTF-8 as ANSI
    $pageNum++
}
$finalContent = ($content -join "").TrimEnd()
$outputFull = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($output)   # .NET resolves relative paths against the process directory
$utf8NoBom = New-Object System.Text.UTF8Encoding $false   # Out-File -Encoding UTF8 adds a BOM in 5.1
[System.IO.File]::WriteAllText($outputFull, $finalContent + "`n", $utf8NoBom)
Write-Output "Merged $($files.Count) files to $output"

# Byte-size check: expected = sum of page file bytes (as written, including markers) vs actual output bytes.
# This replaces /verify as the gate for deleting page files - /verify is optional and not expected to run.
$expectedBytes = $utf8NoBom.GetByteCount($finalContent + "`n")
$actualBytes = (Get-Item -LiteralPath $outputFull).Length
if ($expectedBytes -eq $actualBytes) {
    Remove-Item -LiteralPath $folder -Recurse -Force
    Write-Output "Size check OK ($actualBytes bytes) - deleted page folder $folder"
} else {
    Write-Output "SIZE MISMATCH: expected $expectedBytes, actual $actualBytes - keeping page files, re-stitch and recheck"
}
```

**Page marker format:**
```markdown
<!-- Page 001 -->

[Page 1 content...]

---
<!-- Page 002 -->

[Page 2 content...]
```

**Filename convention:** Use original document name without suffixes:
- Correct: `Enel-Integrated-Annual-Report-2023.md`
- Wrong: `Enel-Integrated-Annual-Report-2023_COMPLETE.md`

## Step 4: Finalize

1. Remove progress markers
2. Generate/verify Table of Contents
3. Log metadata to session NOTES.md (source, pages, figures, date) per core-conventions.md

## Stuck Detection

If 3 consecutive attempts fail on a page or chunk:
1. Document in PROBLEMS.md with page number and error
2. Mark page as `[TRANSCRIPTION FAILED: page N]` in output
3. Ask user for guidance

# FINALIZATION

## Verification (Optional)

Not required for cleanup (see Cleanup of Unstitched Pages). Run `/verify` only if deeper quality review is wanted, checking the final file against `prompts/transcription.md` (format) and `prompts/judge.md` (scoring dimensions):
1. Compare page count (final file page markers vs. page files)
2. Check all sections present
3. Cross-check text accuracy against source images

## Cleanup of Unstitched Pages

Goal: no page files remain once the stitched file is confirmed complete. Deletion happens INLINE in Step 3, immediately after stitching - never gated on `/verify`.

1. Gate: byte-size check in Step 3 (sum of page content + markers written == actual output file size)
2. Match: page folder `[WORKING_FOLDER]/_agentwork/.tmp_pages_[DocName]/` is deleted immediately; `[SOURCE_FOLDER]/_markdown/` keeps only the final file
3. Mismatch: keep the page files, re-run Step 3 (re-stitch), recheck. Three failed retries: follow Stuck Detection
4. `[TRANSCRIPTION FAILED: page N]` pending or run interrupted: skip the size check, keep page files for resume
5. Keep source images (`../.tools/_pdf_to_jpg_converted/[NAME]/`): rebuildable, not deleted here
6. TRANSCRIBE_MULTI: apply per PDF as soon as that PDF is stitched

## Output

- Converted images: `../.tools/_pdf_to_jpg_converted/[NAME]/` (default from convert-pdf-to-jpg.py, do NOT override)
- Transcribed pages: `[WORKING_FOLDER]/_agentwork/.tmp_pages_[DocName]/` (temporary: deleted immediately after stitching once the byte-size check passes, see Cleanup of Unstitched Pages)
- Rebuild: page images are rebuildable. If the image folder is missing (deleted by `/cleanup`), re-render it from the source PDF with `convert-pdf-to-jpg.py` before continuing; never fail because images are missing
- Final merged output: `[SOURCE_FOLDER]/_markdown/[DocName].md` (default: next to the original; `_markdown/` holds only final files). `[SOURCE_FOLDER]` = folder of the source PDF; downloaded or web sources: working folder. Override order, highest precedence last: 1) default above, 2) workspace NOTES.md, 3) session NOTES.md, 4) explicit output location in the user's prompt
- Web screenshots: `../.tools/_web_screenshots/[DOMAIN]/`

## Agent-Created Folders

- `_markdown/` - role: markdown; parent: `[SOURCE_FOLDER]`; creator: Step 3 stitch; content: ONLY the final stitched `[DocName].md` files
- `_agentwork/.tmp_pages_[DocName]/` - role: agentwork; parent: working folder; creator: Step 2 batch transcription; content: one markdown file per page; deleted immediately after stitching once the byte-size check passes (see Cleanup of Unstitched Pages)
- `_download_gitignore/` - role: download; parent: working folder; creator: Source Type "URL to PDF" download; content: downloaded PDF

# CONTENT RULES

Apply to ALL transcription output regardless of method or scope. All content formatting rules live in `.devin/skills/llm-tools/transcription/prompts/transcription.md`. Read that file for the exact format; do not duplicate it here. Quality criteria for scoring a transcription against this protocol: `prompts/judge.md`.

# REFERENCE

## Source Preparation Reference

Conversion and download commands used by context-specific sections.

### For Local PDF
```powershell
python [AGENT_FOLDER]/skills/pdf-tools/convert-pdf-to-jpg.py "path/to/document.pdf" --dpi 120  # 120 DPI - optimal for transcription
```

### For URL to PDF
```powershell
$url = "https://example.com/document.pdf"
$filename = [System.IO.Path]::GetFileName($url)
# Download to _download_gitignore (not checked in)
New-Item -ItemType Directory -Path "[SESSION_FOLDER]/_download_gitignore" -Force | Out-Null
Invoke-WebRequest -Uri $url -OutFile "[SESSION_FOLDER]/_download_gitignore/$filename"
# Then convert to JPG
python [AGENT_FOLDER]/skills/pdf-tools/convert-pdf-to-jpg.py "[SESSION_FOLDER]/_download_gitignore/$filename" --dpi 120
```

### For Web Page
```
mcp0_browser_navigate(url: "https://example.com/page")
mcp0_browser_evaluate(function: "window.scrollTo(0, document.body.scrollHeight)")
mcp0_browser_wait_for(time: 2)
mcp0_browser_evaluate(function: "window.scrollTo(0, 0)")
mcp0_browser_take_screenshot(fullPage: true, filename: "../.tools/_web_screenshots/[domain]/page-001.png")
```

### Count and Plan

```powershell
$images = Get-ChildItem "../.tools/_pdf_to_jpg_converted/[NAME]/" -Filter "*.jpg"
$totalPages = $images.Count
$chunks = [math]::Ceiling($totalPages / 2)
Write-Host "Total pages: $totalPages, Chunks needed: $chunks"
```

### Output Strategy (page count)

- **1-20 pages** - Single markdown file
- **21-50 pages** - Single file, write after each 4-page chunk
- **51-100 pages** - Multiple section files + index, merge optional
- **100+ pages** - Multiple chapter files + index

## Long Document Strategy (50+ pages)

For documents over 50 pages, create multiple files:

```
[SESSION_FOLDER]/
├── [DocName]_INDEX.md      # TOC and metadata
├── [DocName]_Part01.md     # Pages 1-20
├── [DocName]_Part02.md     # Pages 21-40
├── [DocName]_Part03.md     # Pages 41-60
└── ...
```

Index file format:
```markdown
# [Document Title] - Index

## Parts

1. [Part01](./[DocName]_Part01.md) - Pages 1-20: [Chapter names]
2. [Part02](./[DocName]_Part02.md) - Pages 21-40: [Chapter names]
...
```

## Best Practices

1. **4 pages max per call** - Prevents context overflow and ensures quality (TRANSCRIBE_PROMPT)
2. **Write immediately** - Append to file after each chunk
3. **Track progress** - Use progress markers for resumability (TRANSCRIBE_PROMPT)
4. **120 DPI for PDFs** - Optimal balance of quality and processing speed for transcription
5. **Keep source images** - rebuildable, useful for optional `/verify`
6. **No omissions** - Every piece of content must be transcribed
7. **Content formatting** - follow `prompts/transcription.md` exactly, every page, every chunk
