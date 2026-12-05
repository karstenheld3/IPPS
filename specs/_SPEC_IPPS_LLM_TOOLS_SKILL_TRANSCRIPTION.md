# SPEC: LLM Tools - Image and Audio Transcription

**Doc ID**: LLMTR-SP01
**Goal**: Specify image-to-markdown transcription (ensemble, judge, refinement, folder mode, phased PDF mode) and audio-to-markdown transcription of `@skills:llm-tools` as currently implemented
**Timeline**: Created 2026-01-27, Updated 14 times (2026-01-27 - 2026-12-05)
**Target folder**: `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/transcription/` (model JSONs read from the `llm-tools/` root)

**Depends on:**
- `_SPEC_IPPS_LLM_TOOLS_SKILL_EVALUATION.md [LLMEV-SP01]` for the structure of `model-registry.json`, `model-parameter-mapping.json`, `model-pricing.json` and the effort level vocabulary
- `[PROMPTSYSTEM_FOLDER]/skills/pdf-tools/convert-pdf-to-jpg.py` for PDF page conversion (PDF mode only)

**Does not depend on:**
- `call-llm.py`, `call-llm-batch.py` (the transcription scripts call the provider APIs directly)

## MUST-NOT-FORGET

- Model JSONs come from the `llm-tools/` root or `--config-folder`; `model-registry.json` and `model-parameter-mapping.json` are required (exit code 1 when missing), `model-pricing.json` is optional
- Image transcription supports 2 providers: model IDs starting with `claude` use Anthropic, every other model ID uses OpenAI
- OpenAI models whose registry entry has method `reasoning_effort` use the Responses API; all other OpenAI models use Chat Completions
- Image defaults: model and judge model `gpt-6-luna`, 1 candidate, min score 4.8, max 1 refinement, 48 workers
- `--workers` applies to folder mode and to the PDF `run` phase
- PDF mode has 3 phases (`prepare`, `run`, `finish`); `run` repeats the conversion of `prepare` before transcribing
- PDF mode prints `MODE:`, `GUARD:`, `RESULT:` lines on stdout; agent workflows (`/transcribe`) read them
- API keys: environment variables first, then keys file lines override them; a missing keys file is not an error; no `OPENAI_API_KEY` and no `ANTHROPIC_API_KEY` exits with code 1
- The audio script has no `--keys-file`; it reads environment variables and `~/.llm-keys`

## Table of Contents

1. [Scenario](#1-scenario)
2. [Context](#2-context)
3. [Domain Objects](#3-domain-objects)
4. [Functional Requirements](#4-functional-requirements)
5. [Design Decisions](#5-design-decisions)
6. [Implementation Guarantees](#6-implementation-guarantees)
7. [Logging](#7-logging)
8. [Data Structures](#8-data-structures)
9. [Edge Cases](#9-edge-cases)
10. [Open Gaps](#10-open-gaps)
11. [Verification Checklist](#11-verification-checklist)
12. [Document History](#12-document-history)

## 1. Scenario

**Problem:** A single transcription call has variable quality: graphics are missed, text is misread, structure is lost. Without a score, every output needs manual review.

**Solution:**
- Generate 1 or more transcriptions of an image concurrently
- Score each with an LLM judge (text accuracy, page structure, graphics quality)
- Select the highest score; if it is below the threshold, refine once with the full judge feedback and re-judge
- Process folders in parallel and PDFs in resumable phases with machine-readable guard lines
- Transcribe audio with Whisper and optionally format it with an LLM

**What we don't want:**
- Hardcoded prompts (prompts are files)
- Losing finished pages when a run stops (each page or image is written when it completes)
- Copies of the model JSONs inside `transcription/`

## 2. Context

### Image Pipeline (per image)

```
[IMAGE] .jpg .jpeg .png .gif .webp
  │
  ├─> [TRANSCRIBE] x N concurrent (--initial-candidates, default 1)
  │     └─> failed candidates are dropped; all failed -> image fails
  ├─> [JUDGE] each candidate concurrently -> weighted score 0-5
  ├─> [SELECT] highest score
  ├─> score < --min-score and --max-refinements > 0?
  │     ├─> yes: [REFINE] once with judge JSON -> [RE-JUDGE] -> keep refined only if score is higher
  │     └─> no: keep selected
  └─> [OUTPUT] .md file (written immediately) + result entry
```

### Modes of `transcribe-image-to-markdown.py`

- **Single image**: `--input-file` (output default: same path with `.md`)
- **Folder**: `--input-folder` (output default: `<input-folder>/_markdown/`), images in parallel with `--workers`
- **PDF**: `--input-pdf` with `--phase prepare|run|finish`; takes precedence over the other modes

### PDF Phase Flow

```
--phase prepare
  ├─> resolve Poppler, count pages (input_found)
  └─> convert pages to JPG at 120 DPI (dots per inch) -> <working-folder>/_agentwork/.tmp_jpg_<doc>/ (pages_converted)

--phase run (default)
  ├─> prepare steps again (input_found, pages_converted)
  ├─> load configs, keys (api_keys), prompts (prompts)
  └─> transcribe pages in parallel (--workers) -> <working-folder>/_agentwork/transcribe_<doc>/page_NNN.md
        (pages_transcribed, quality_scored)

--phase finish
  ├─> check all page_NNN.md exist and are non-empty (pages_transcribed)
  ├─> stitch -> <output-folder>/<doc>.md, default output folder <pdf folder>/_markdown/ (stitch_complete)
  └─> delete JPG folder and page folder (temp_removed)
```

### Consumers

- `[PROMPTSYSTEM_FOLDER]/workflows/transcribe.md` runs the PDF phases and reads the guard lines
- `transcription/tests/test_transcribe_phases.py` tests the PDF phases with stubbed API calls

## 3. Domain Objects

### TranscriptionPrompt

Instructions for converting one image to markdown. **Storage:** `transcription/prompts/transcription.md` (override: `--transcribe-prompt-file`)

- Covers graphics handling (essential vs decorative, ASCII art plus JSON data extraction), structure (semantic hierarchy, multi-column layouts), text accuracy

### JudgePrompt

Instructions for scoring one transcription against its image. **Storage:** `transcription/prompts/judge.md` (override: `--judge-prompt-file`)

- Dimensions, each scored 1-5: `text_accuracy`, `page_structure`, `graphics_quality`
- The judge returns `weighted_score`; the prompt defines weights text=0.25, structure=0.35, graphics=0.40 for images with graphics and text=0.75, structure=0.25, graphics=0 for text-only images
- When the judge omits `weighted_score`, the script computes it with 0.25 / 0.35 / 0.40 (a missing dimension counts as 3)

### ImageResult

One entry per image, printed as a JSON list on stdout with `--json`. Keys: `input`, `output`, `model`, `judge_model`, `final_score`, `candidates`, `candidate_scores`, `selected_candidate` (1-based), `refinement_applied`, `total_input_tokens`, `total_output_tokens`, `total_cost_usd` (null without price), `elapsed_seconds`, `timestamp`. Failed image: `input`, `error`, `elapsed_seconds`, `timestamp`. Skipped image (folder mode): `input`, `skipped: true`.

### BatchSummary

`_batch_summary.json` in the folder-mode output folder; written when `--json` is not set and at least 1 image succeeded. Keys: `total_images`, `successful`, `failed`, `skipped`, `average_score`, `refinements_applied`, `total_input_tokens`, `total_output_tokens`, `total_cost_usd` (null when 0), `total_elapsed_seconds`.

### PDF Working Folders

- `<working-folder>/_agentwork/.tmp_jpg_<doc>/` - page images from `prepare`
- `<working-folder>/_agentwork/transcribe_<doc>/page_NNN.md` - one markdown file per page from `run` (NNN = 3-digit page index)
- `<output-folder>/<doc>.md` - stitched result from `finish`
- `<doc>` = PDF file name without extension

### AudioTranscript

Output of `transcribe-audio-to-markdown.py`: one `.md` file per audio file (raw Whisper text, or LLM-formatted markdown with `--format`).

## 4. Functional Requirements

**LLMTR-FR-01: Ensemble Generation**
- Generate `--initial-candidates` transcriptions (default 1) concurrently for each image, all with the same transcription prompt
- A failed candidate call (after retries) is dropped; when all candidates fail the image fails

**LLMTR-FR-02: Concurrent Judging**
- Judge every successful candidate concurrently; each call receives the image, the judge prompt, and the candidate text
- Parse the JSON in the judge response (leading markdown fence removed, text from first `{` to last `}`)
- Judge call failure or unparseable response gives score 3.0

**LLMTR-FR-03: Best Selection**
- Select the candidate with the highest weighted score (first one on ties)
- Record all candidate scores and the selected candidate number

**LLMTR-FR-04: Conditional Refinement**
- When the best score is below `--min-score` (default 4.8) and `--max-refinements` (default 1) is above 0: send the transcription prompt, the best transcription with its score, and the complete judge JSON as one refinement request
- Re-judge the refined text; keep it only if its score is strictly higher
- At most 1 refinement runs per image for any `--max-refinements` value above 0; a refinement error keeps the selected candidate

**LLMTR-FR-05: Folder Processing**
- `--input-folder`: top-level files with an image suffix, sorted by name; no image found exits with code 1
- Output: `<output-folder>/<stem>.md`; default output folder `<input-folder>/_markdown/`
- An existing output file is skipped (any size) unless `--force`
- Images run in parallel with `--workers` (default 48); every image writes its `.md` as soon as it finishes
- Writes BatchSummary after all images (see Section 3)

**LLMTR-FR-06: CLI**
- Input: `--input-file` + `--output-file` (default: input path with `.md`), or `--input-folder` + `--output-folder`, or `--input-pdf` + `--phase` + `--working-folder` (default `.`) + `--output-folder`
- `--input-file` and `--input-folder` together exit with code 1; neither (without `--input-pdf`) exits with code 1
- Models: `--model`, `--judge-model` (default `gpt-6-luna` for both)
- Pipeline: `--initial-candidates` (1), `--min-score` (4.8), `--max-refinements` (1), `--workers` (48)
- Effort: `--temperature`, `--reasoning-effort`, `--output-length` (default `medium` each; levels `none` to `xhigh`)
- Files: `--keys-file` (default `.env`), `--config-folder` (default `llm-tools/` root), `--transcribe-prompt-file`, `--judge-prompt-file`, `--temp-folder`
- Flags: `--force`, `--keep-temp`, `--json`

**LLMTR-FR-07: Prompt Files**
- Defaults: `prompts/transcription.md` and `prompts/judge.md` next to the script
- Missing prompt: exit code 1 (`ERROR: No transcription prompt` / `ERROR: No judge prompt`); PDF `run`: `GUARD: prompts FAIL` and exit code 1

**LLMTR-FR-08: Temp Folder**
- Temp folder: `--temp-folder`, default `<parent of current working directory>/.tools/_image_to_markdown/`; created when missing
- Each image gets a prefix `.tmp_YYYY-MM-DD_HH-MM-SS-mmm_` (mmm = milliseconds); after success all files with that prefix are deleted unless `--keep-temp`
- No intermediate files are written to the temp folder in the current implementation (Section 10)

**LLMTR-FR-09: PDF Run Phase Parallelism**
- `--phase run` transcribes page images in parallel with `--workers`
- Pages with a non-empty `page_NNN.md` are skipped before submission unless `--force`; an empty page file is transcribed again
- Pool size: `min(--workers, pages to transcribe)`; no pool when all pages are skipped
- Output names stay `page_NNN.md` by page index regardless of completion order
- An exception in one page worker marks only that page as failed; other pages continue
- `quality_scored` lists failed and low-score pages in page order

**LLMTR-FR-10: Phased PDF Transcription**
- Poppler bin folder: `poppler/Library/bin` next to the keys file, then a fixed location relative to the script, then the first `.tools` folder found walking upward (up to 12 levels) from the keys file folder or the script folder, scanned one level deep for `pdftoppm.exe`
- `input_found`: page count from `pdfinfo`; missing file, 0 pages, or unreadable PDF fails
- Conversion: `convert-pdf-to-jpg.py` of `pdf-tools` at 120 DPI with a 60 s timeout; nested per-PDF output is flattened into the JPG folder; `pages_converted` compares JPG count with page count
- `run` loads configs, keys, and prompts, then transcribes (LLMTR-FR-09); a page whose final score is below `--min-score` counts as failed in `quality_scored`
- `finish`: requires a non-empty `page_NNN.md` for every page, stitches them in name order, checks page count and byte count of the written file, then deletes the JPG folder and the page folder
- Stitched format: `<!-- Page 001 -->` before page 1; `\n---\n<!-- Page NNN -->` before every following page; one trailing newline; UTF-8

**LLMTR-FR-11: PDF Guard Output**
- Stdout lines: `MODE: <name> (reason='<reason>')`, `GUARD: <name> OK. <props>` or `GUARD: <name> FAIL: <props>`, `RESULT: PASSED (output='<path>')` or `RESULT: FAILED (guards_failed=N)`
- Property values: numbers and booleans plain, strings in single quotes, missing values `[UNKNOWN]`
- Guard names: `poppler_found`, `input_found`, `pages_converted`, `api_keys`, `prompts`, `pages_transcribed`, `quality_scored`, `stitch_complete`, `temp_removed`
- Exit codes: 0 all guards passed, 1 any guard failed, 2 Poppler not found

**LLMTR-FR-12: Model Parameters**
- The registry prefix entry `method` and ModelParameterMapping set the API parameters: `temperature` (factor x `temp_max`), `reasoning_effort`, or `thinking` (budget = factor x `thinking_max`); other methods send only the token limit
- Token limit = `output_length_factor` x entry `max_output` (default 16384), raised to thinking budget + 1024 when needed
- The judge uses the same `--temperature` and `--reasoning-effort` with output length fixed to `medium`
- HTTP: one shared async client per image, timeout 180 s, up to 100 connections

**LLMTR-FR-13: Cost Tracking**
- Price lookup: `pricing.{provider}.{model}` in `model-pricing.json`, exact model ID only
- Cost = all tokens of the image (transcription, judge, refinement) priced at the transcription model rate; null when no price exists

**LLMTR-FR-14: Audio Transcription (`transcribe-audio-to-markdown.py`)**
- Input: `--input`/`-i` + `--output`/`-o` (default: input path with `.md`), or `--input-dir` + `--output-dir` (default `<input-dir>/_markdown/`)
- Formats: `.mp3 .wav .m4a .ogg .flac .webm .mp4 .mpeg .mpga`
- Whisper model `--model`/`-m` (default `whisper-1`), `--language`/`-l` (auto-detect when omitted)
- `--format`/`-f` sends the raw transcript to `--format-model` (default `gpt-4o-mini`) with a built-in or `--format-prompt-file` prompt
- `--verbose`/`-v` prints progress and requests audio duration; `--json` prints the result list
- Batch mode processes files one after another, sorted by name; a failed file is logged and the batch continues
- Keys: `OPENAI_API_KEY` from the environment or `~/.llm-keys`; missing key exits with code 1

## 5. Design Decisions

**LLMTR-DD-01:** Default ensemble size is 1 candidate; larger ensembles are opt-in via `--initial-candidates`. Value [VERIFIED]; rationale (cost per page with judge and refinement already active) [ASSUMED].

**LLMTR-DD-02:** Transcription and judge default to `gpt-6-luna`. Rationale per `transcription/TRANSCRIPTION.md`: replaced `gpt-5.4-nano` on 2026-12-02 after numeric and text corruptions in a PDF batch; `gpt-6-luna` is a higher generation rung and cheaper. Not yet benchmarked for transcription accuracy [ASSUMED].

**LLMTR-DD-03:** Min score threshold is 4.8 of 5. Effect: refinement runs for every page that is not close to perfect. Value [VERIFIED]; rationale [ASSUMED].

**LLMTR-DD-04:** At most 1 refinement per image. Rationale: diminishing returns, bounded cost. [VERIFIED]

**LLMTR-DD-05:** Refinement sends the complete judge JSON, not extracted issues. Rationale: full context for the model, no parsing of judge feedback. [VERIFIED]

**LLMTR-DD-06:** Model JSONs are read from the `llm-tools/` root (one copy shared with `evaluation/`). [VERIFIED]

**LLMTR-DD-07:** Inner concurrency (candidates, judges) uses async calls on one shared HTTP client per image; outer concurrency (images, PDF pages) uses a thread pool. Rationale: I/O-bound API calls within an image, independent images in parallel. [VERIFIED]

**LLMTR-DD-08:** Progress always goes to stderr; the image script has no `--verbose` flag. PDF guard lines go to stdout. Rationale: humans read stderr, agent workflows parse stdout. [VERIFIED]

**LLMTR-DD-09:** Provider APIs are called over HTTP directly (OpenAI Chat Completions, OpenAI Responses, Anthropic Messages), not through provider SDKs. [VERIFIED]

**LLMTR-DD-10:** PDFs run in 3 phases with guard lines so an agent can run, check, and resume each phase separately; finished pages survive an interrupted `run`. [VERIFIED]

**LLMTR-DD-11:** Default `--workers` is 48. `/transcribe` passes its own worker count (default 48; 12 per PDF when 4 PDFs run at the same time). [VERIFIED]

## 6. Implementation Guarantees

**LLMTR-IG-01:** Scripts MUST NOT modify input images, PDFs, or audio files.

**LLMTR-IG-02:** Each image or PDF page MUST be written to its `.md` file as soon as it finishes, before later images complete.

**LLMTR-IG-03:** API calls MUST get 3 attempts (waits 1 s, 2 s). A failed candidate is dropped; an image fails only when all candidates fail. The audio script makes 1 attempt.

**LLMTR-IG-04:** Judge responses MUST be parsed with a leading markdown fence removed; unparseable responses score 3.0 and never stop the run.

**LLMTR-IG-05:** The image script MUST stop with exit code 1 when `model-registry.json` or `model-parameter-mapping.json` is missing or the model ID matches no registry prefix. A missing `model-pricing.json` only disables cost.

**LLMTR-IG-06:** Refinement MUST NOT run when `--max-refinements` is 0 and runs at most once otherwise.

**LLMTR-IG-07:** Every successful image result MUST include `final_score` (ImageResult and the `Done:` log line); the `.md` file contains only the transcription.

**LLMTR-IG-08:** PDF `finish` MUST delete intermediates only after `pages_transcribed` and `stitch_complete` passed.

**LLMTR-IG-09:** PDF page file `page_NNN.md` MUST contain the transcription of page NNN regardless of completion order.

## 7. Logging

**User-facing console output (stderr):**
- Audience: user or agent running a transcription from the terminal
- Goal: see per image or page which step runs, its score, tokens, cost, and duration; see the batch summary
- Key operations: batch start, candidate generation, judging, refinement, completion, summary

**Agent-facing contract output (stdout, PDF mode):**
- Audience: `/transcribe` workflow and tests
- Goal: decide pass or fail per phase without reading stderr
- Key operations: one `GUARD:` line per check, one `RESULT:` line per phase

**Expected stderr output for folder mode:**
```
Found 2 images, processing with 48 workers
[ worker 1 ] [ 1 / 2 ] Processing: page01.png
[ worker 2 ] [ 2 / 2 ] Processing: page02.png
[ worker 1 ] [ 1 / 2 ] Transcribing (1 candidates)...
[ worker 1 ] [ 1 / 2 ] Judging 1 candidates...
[ worker 1 ] [ 1 / 2 ] Best score: 4.55 (candidate 1)
[ worker 1 ] [ 1 / 2 ] Score 4.55 < 4.8, refining...
[ worker 1 ] [ 1 / 2 ] Refined score: 4.85
[ worker 1 ] [ 1 / 2 ] Done: page01.md (4.85 (refined), 15420+8230 tokens, $0.0057, 12.3s)
[ worker 2 ] [ 2 / 2 ] FAILED: page02.png - All transcription attempts failed

============================================================
Summary: 1 successful, 1 failed, 0 skipped
Average score: 4.85, 1 refined
Total tokens: 15420+8230 = 23650
Total cost: $0.0057
Total time: 12.3s
Batch summary: 'images/_markdown/_batch_summary.json'.
```

**Expected stdout output for `--phase run`:**
```
GUARD: input_found OK. path='docs/report.pdf' pages=3
GUARD: pages_converted OK. expected=3 actual=3
MODE: transcription (reason='agent_transcribed')
GUARD: api_keys OK.
GUARD: pages_transcribed OK. expected=3 actual=3
GUARD: quality_scored OK. min_score=4.8 failed_pages=0
RESULT: PASSED (output='_agentwork/transcribe_report')
```

**Failure example (`--phase run`, 2 pages below threshold):**
```
GUARD: pages_transcribed OK. expected=3 actual=3
GUARD: quality_scored FAIL: min_score=4.8 failed_pages=2 pages='page_001,page_003'
RESULT: FAILED (guards_failed=1)
```

## 8. Data Structures

### ImageResult (`--json`, one list entry)

```json
{"input": "images/page01.png", "output": "images/_markdown/page01.md", "model": "gpt-6-luna", "judge_model": "gpt-6-luna", "final_score": 4.85, "candidates": 1, "candidate_scores": [4.55], "selected_candidate": 1, "refinement_applied": true, "total_input_tokens": 15420, "total_output_tokens": 8230, "total_cost_usd": 0.005657, "elapsed_seconds": 12.3, "timestamp": "2026-01-15T10:15:00+00:00"}
```

### Judge Response

```json
{
  "text_accuracy": {"score": 4, "justification": "Minor typos found", "errors_found": [], "tolerances_applied": []},
  "page_structure": {"score": 5, "justification": "All sections properly marked", "wrapped_in_code_fence": false, "missing_nodes": []},
  "graphics_quality": {"score": 4, "justification": "Data graphics captured with ASCII and JSON", "essential_data_graphics_in_image": 2, "essential_data_graphics_detected": 2, "json_extraction_present": true, "transcription_justified": true, "missed_graphics": [], "decorative_images_ignored": ["logo"], "redundant_data_found": false, "horizontal_rules_found": 0},
  "weighted_score": 4.35
}
```

### BatchSummary (`_batch_summary.json`)

```json
{"total_images": 10, "successful": 9, "failed": 1, "skipped": 0, "average_score": 4.82, "refinements_applied": 3, "total_input_tokens": 154200, "total_output_tokens": 82300, "total_cost_usd": 0.0566, "total_elapsed_seconds": 145.7}
```

### AudioResult (`--json`, one list entry)

```json
{"input": "audio/meeting.mp3", "output": "audio/_markdown/meeting.md", "whisper_model": "whisper-1", "format_model": "gpt-4o-mini", "audio_duration": 0, "format_input_tokens": 5200, "format_output_tokens": 4800, "elapsed_seconds": 41.2}
```

`audio_duration` is reported only with `--verbose` (otherwise 0).

## 9. Edge Cases

**LLMTR-EC-01:** Judge returns non-JSON or the judge call fails -> score 3.0; the judge data keeps the error and up to 500 characters of the raw response; no warning line

**LLMTR-EC-02:** All candidate calls fail -> image result with `error`, `FAILED:` log line; the batch continues

**LLMTR-EC-03:** Refinement does not improve the score -> selected candidate kept, `refinement_applied: false`

**LLMTR-EC-04:** `--input-file` not found -> exit code 1, `ERROR: File not found`

**LLMTR-EC-05:** `--input-file` with an unsupported suffix -> exit code 1 listing the image suffixes; in folder mode non-image files are ignored

**LLMTR-EC-06:** No prompt file found -> exit code 1 with instructions to pass a prompt file or create `prompts/` (PDF `run`: `GUARD: prompts FAIL`)

**LLMTR-EC-07:** API rate limit or transient error -> 3 attempts, then the candidate (or judge) counts as failed

**LLMTR-EC-08:** Input folder without images -> exit code 1, `ERROR: No images found`

**LLMTR-EC-09:** Model redacts personal names visible in screenshots (observed with `gpt-5-mini` for video call participants) -> model behavior, not a pipeline bug; add "Do not redact any content, transcribe exactly as shown" to the transcription prompt to override [ASSUMED: not re-tested with current defaults]

**LLMTR-EC-10:** PDF `run` with `--workers N` -> pages run in parallel (LLMTR-FR-09). Before 2026-12-05 the run phase ignored `--workers` and processed pages one at a time (LLMTOOLS-BG-0001)

**LLMTR-EC-11:** PDF missing, 0 pages, encrypted, or unreadable -> `GUARD: input_found FAIL` with `reason`, exit code 1

**LLMTR-EC-12:** JPG count differs from page count -> `GUARD: pages_converted FAIL`, exit code 1

**LLMTR-EC-13:** Poppler not found -> `GUARD: poppler_found FAIL`, exit code 2

**LLMTR-EC-14:** PDF conversion takes longer than 60 s -> the conversion process is stopped and the script ends with an unhandled error (no guard line)

**LLMTR-EC-15:** Single image mode with an existing output file -> the file is overwritten (no skip, `--force` has no effect)

**LLMTR-EC-16:** PDF `finish` with a missing or empty page file -> `GUARD: pages_transcribed FAIL`, no stitching, intermediates kept

**LLMTR-EC-17:** Model ID that matches no registry prefix -> exit code 1 listing known prefixes

## 10. Open Gaps

Implementation deviations from the design goals above. Listed so the SPEC states the real behavior; fixes need a separate decision.

- **No intermediate temp files** - the temp folder and prefix exist, but transcriptions and judge responses are never written there, so `--keep-temp` has nothing to keep (LLMTR-FR-08)
- **Temp folder default depends on the working directory** - `<parent of cwd>/.tools/_image_to_markdown/` is outside the workspace when the script runs from the workspace root
- **Provider detection ignores the registry** - only `claude` prefixes go to Anthropic; every other model, including registered Google, xAI, Z.AI, DeepSeek, and Moonshot models, is sent to the OpenAI endpoint
- **Registry methods `effort` and `adaptive_thinking` are not mapped** - such models receive only a token limit
- **Effort levels stop at `xhigh`** - `max` from ModelParameterMapping is rejected by the CLI
- **Cost underestimates mixed-model runs** - judge tokens are priced at the transcription model rate
- **`run` repeats the conversion** - every `run` call converts the PDF again before transcribing
- **60 s conversion timeout** covers the whole PDF; very large PDFs can exceed it (LLMTR-EC-14) [ASSUMED risk, not measured]
- **Audio script follows older conventions** - no `--keys-file` (reads `~/.llm-keys`), flags `--input`/`--output`/`--input-dir`/`--output-dir` instead of `--input-file`/`--output-file`/`--input-folder`/`--output-folder`, no retry, no parallel workers, no skip of existing outputs
- **Related documentation drift** - `transcription/TRANSCRIPTION.md` shows `--verbose` and `--dpi` for the image script; neither flag exists

## 11. Verification Checklist

- [ ] LLMTR-FR-01 to LLMTR-FR-04: candidate count, judge scoring (3.0 on failure), selection, single refinement kept only when higher
- [ ] LLMTR-FR-05: `_markdown/` default, `<stem>.md` names, skip existing unless `--force`, BatchSummary written
- [ ] LLMTR-FR-06: every flag and default matches `--help`
- [ ] LLMTR-FR-07: missing prompt exits with code 1 (PDF: `prompts` guard)
- [ ] LLMTR-FR-08: temp folder created; prefix files removed after success unless `--keep-temp`
- [ ] LLMTR-FR-09: `test_transcribe_phases.py` regression tests `LLMTOOLS-BG-0001-TC-01` to `TC-06` pass
- [ ] LLMTR-FR-10, LLMTR-FR-11: guard names, stitched format, byte check, exit codes 0, 1, 2
- [ ] LLMTR-FR-12, LLMTR-FR-13: Responses API for `reasoning_effort` models; cost null without price
- [ ] LLMTR-FR-14: audio single and batch mode, `--format`, `--json`
- [ ] LLMTR-IG-01 to LLMTR-IG-09 hold
- [ ] Section 10 Open Gaps re-checked after any change to the scripts

## 12. Document History

**[2026-12-05 17:20]**
- Changed: Full rewrite from current code (`/verify` + `/fact-check`, user request: specs in sync with implementation)
- Changed: Title and Goal cover image, PDF, and audio transcription; removed superseded-layout note
- Fixed: Script name (`transcribe-image-to-markdown.py`; `-advanced.py` and "simple" variant do not exist), defaults (`gpt-6-luna`, 1 candidate, min score 4.8, 48 workers), temp folder location, single-mode output default (`.md` next to input, not stdout), result and batch summary structures
- Fixed: LLMTR-IG-05 (registry and mapping are required), LLMTR-EC-01 (no warning logged), LLMTR-FR-08 (no intermediate files written)
- Removed: Code snippets (SPEC-CT-02), domain object source files that do not exist (`llm-image-to-markdown-*-v1*.md`)
- Removed: Dependency `_INFO_TRANSCRIPTION_EVALUATION.md [EVAL-IN01]` (file not found in workspace) and the model metrics in LLMTR-DD-02 that cited it
- Added: LLMTR-FR-10 to LLMTR-FR-14 (phased PDF, guard output, model parameters, cost, audio), LLMTR-DD-09 to LLMTR-DD-11, LLMTR-IG-08, LLMTR-IG-09, LLMTR-EC-11 to LLMTR-EC-17, Logging, Open Gaps, Verification Checklist

**[2026-12-05 17:00]**
- Added: LLMTR-FR-09 PDF run phase parallelism, LLMTR-EC-10 (bug LLMTOOLS-BG-0001)

**[2026-10-29 15:30]**
- Changed: Target folder to `llm-tools/transcription/`; added superseded-for-layout note (skill merged into `llm-tools`, LLMTOOLS-IN01)

**[2026-01-27 23:41]**
- Added: LLMTR-EC-09 for model name redaction behavior (intentional)

**[2026-01-27 00:38]**
- Added: `model-pricing.json` for cost tracking
- Added: `total_cost_usd` to PipelineResult and data structures

**[2026-01-27 00:30]**
- Fixed: Removed stale `--verbose` from FR-06 and Pipeline Flow
- Fixed: `--input-dir` to `--input-folder` in FR-05
- Fixed: `~/.llm-keys` to `.env` in Pipeline Flow
- Fixed: Data structure examples to use `gpt-5-mini` defaults
- Changed: `--ensemble-size` to `--initial-candidates`

**[2026-01-27 00:29]**
- Changed: Refinement now sends complete judge JSON output (not extracted issues)
- Changed: LLMTR-DD-05 and LLMTR-FR-04 updated for simpler refinement workflow

**[2026-01-27 00:26]**
- Removed: `--verbose` flag (always log to stderr, matches @llm-evaluation)
- Added: LLMTR-DD-08 for logging design decision
- Added: Structured Logging key mechanism with format and examples

**[2026-01-27 00:24]**
- Changed: Harmonized params with @llm-evaluation conventions
- Changed: `--input`/`--output` to `--input-file`/`--output-file`
- Changed: `--input-dir`/`--output-dir` to `--input-folder`/`--output-folder`
- Changed: Single `--effort` back to `--temperature`, `--reasoning-effort`, `--output-length`
- Changed: `--keys-file` default to .env (matching llm-evaluation)

**[2026-01-27 00:23]**
- Changed: Renamed `--transcribe-prompt` to `--transcribe-prompt-file`, `--judge-prompt` to `--judge-prompt-file`

**[2026-01-27 00:21]**
- Changed: Single `--effort` param instead of 3 separate params (maps via model-parameter-mapping.json)

**[2026-01-27 00:20]**
- Changed: Default to gpt-5-mini for both transcription and judge (user preference)

**[2026-01-27 00:19]**
- Changed: Default models per EVAL-IN01 research (gpt-4.1 transcription, gpt-5-mini judge)
- Added: Dependency on EVAL-IN01 for model selection rationale

**[2026-01-27 00:15]**
- Added: LLMTR-FR-08 Temp File Management
- Added: `--keep-temp`, `--temp-dir` parameters
- Added: Temp file key mechanism (get_temp_dir, make_temp_prefix, cleanup_temp_files)

**[2026-01-27 00:12]**
- Initial specification created
- Extracted compatible patterns from LLMEV-SP01
- Defined ensemble+judge+refinement pipeline
