# SPEC: LLM Tools - Evaluation Pipeline and LLM Call Scripts

**Doc ID**: LLMEV-SP01
**Goal**: Specify the LLM call scripts and the evaluation pipeline (question generation, answer generation, judge scoring, run comparison, cost analysis) of `@skills:llm-tools` as currently implemented
**Timeline**: Created 2026-01-22, Updated 7 times (2026-01-22 - 2026-12-05)
**Target folder**: `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/` (call scripts and model JSONs at root, pipeline scripts, prompts, and schemas in `evaluation/`)

**Depends on:**
- `[PROMPTSYSTEM_FOLDER]/skills/llm-tools/SKILL.md` for folder layout and shared rules

**Does not depend on:**
- `_SPEC_IPPS_LLM_TOOLS_SKILL_TRANSCRIPTION.md [LLMTR-SP01]` (transcription reads the same model JSONs but does not call these scripts)

**Out of scope:** `find-workers-limit.py`, `test-call-llm.py`, `llm-tools-selftest.py`, and maintenance of the model JSON content (planned umbrella spec `_SPEC_IPPS_LLM_TOOLS_SKILL.md [LLMTOOLS-SP01]`)

## MUST-NOT-FORGET

- Model JSONs (`model-registry.json`, `model-parameter-mapping.json`, `model-pricing.json`) exist only in the `llm-tools/` root; never copy them into `evaluation/`
- `call-llm.py` and `call-llm-batch.py` exit with code 1 when `model-registry.json` or `model-parameter-mapping.json` is missing or the model ID matches no registry prefix
- Call scripts support 7 providers; the pipeline scripts (`generate-questions.py`, `generate-answers.py`, `evaluate-answers.py`) support only OpenAI and Anthropic
- Pipeline scripts write their result file once, after all items finish; only `call-llm-batch.py` saves after each item (see Section 10 Open Gaps)
- Keys file: `KEY=value` lines, `#` comments and empty lines ignored; a missing keys file exits with code 1 (exception: `compare-transcription-runs.py` warns and continues)
- Model IDs are the original API model IDs (`gpt-5.4`, `claude-opus-4-20250514`); no renaming
- Effort levels: `none | minimal | low | medium | high | xhigh | max` (`compare-transcription-runs.py` omits `max`)
- Retries: every API call (and image encoding in call scripts and `generate-questions.py`) gets 3 attempts with waits of 1 s and 2 s between them; `compare-transcription-runs.py` has no retry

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

**Problem:** Judging LLM output quality (transcriptions, summaries, extractions) by reading it manually does not scale and is not repeatable.

**Solution:**
- Process any image or text file with any registered model (`call-llm.py`, `call-llm-batch.py`)
- Generate questions with reference answers from the source files (`generate-questions.py`)
- Answer the questions using only the processed output (`generate-answers.py`)
- Score each answer against its reference with an LLM judge or the OpenAI Evals API (`evaluate-answers.py`)
- Compare repeated runs for consistency (`compare-transcription-runs.py`) and sum token costs (`analyze-costs.py`)

**What we don't want:**
- Hardcoded paths to session folders
- Custom model names that differ from API model IDs
- Copies of the model JSONs outside the `llm-tools/` root

## 2. Context

### Pipeline Overview

```
[SOURCE FILES] images (.jpg .jpeg .png .gif .webp) or text (.txt .md .json .py .html .xml .csv)
  │
  ├─> call-llm-batch.py ─────> {stem}_processed_{model}_run{NN}.md
  │                            _batch_metadata_{model}.json, _token_usage_{model}.json, used_settings_{model}.json
  │
  ├─> generate-questions.py ──> questions file (--output-file)
  │
  ├─> generate-answers.py ────> answers_{model}.json        (reads questions file + processed .md files)
  │
  ├─> evaluate-answers.py ────> scores_{judge_model}.json   (reads answers JSON files)
  │
  ├─> compare-transcription-runs.py ──> comparison report  (reads processed .md runs)
  │
  └─> analyze-costs.py ───────> cost analysis              (reads _token_usage_*.json)
```

Each script is a standalone command; any subset can run. Only file names and JSON keys connect the stages.

### Script Locations

- `llm-tools/` root: `call-llm.py`, `call-llm-batch.py`, model JSONs
- `llm-tools/evaluation/`: `generate-questions.py`, `generate-answers.py`, `evaluate-answers.py`, `compare-transcription-runs.py`, `analyze-costs.py`, `prompts/`, `schemas/`, parameter reference `LLM_EVALUATION_SCRIPTS.md`

### Provider Support

- **Call scripts** (`call-llm.py`, `call-llm-batch.py`): provider comes from the first matching registry prefix entry (default `openai`): `openai`, `anthropic`, `zai` (`glm-`), `google` (`gemini-`, `gemma-`), `xai` (`grok-`), `deepseek` (`deepseek-`), `moonshot` (`kimi-`)
- **Pipeline scripts**: provider from model ID prefix: `gpt-`, `o1-`, `o3-` = OpenAI, `claude` = Anthropic, anything else exits with code 1
- **`compare-transcription-runs.py`**: provider from the first matching registry prefix entry (default `openai`); `openai` calls OpenAI Chat Completions, every other provider value calls the Anthropic Messages API

## 3. Domain Objects

### ModelRegistry

Model catalog and routing rules. **Storage:** `llm-tools/model-registry.json`

- `models[]` - one entry per model: `provider`, `model_id`, `name`, `context_window`, `enabled`, `status` (`available`, `untested`, `deprecated`, `legacy`, `no_access`, `retired`), `max_output`, `generation`, plus planning fields
- `model_id_startswith[]` - routing entries matched by prefix in file order (first match wins): `prefix`, `method` (`temperature`, `reasoning_effort`, `effort`, `thinking`, `adaptive_thinking`), `max_output`, `effort` (supported reasoning levels); optional `provider` (default `openai`), `temp_max`, `thinking_max`, `seed`, `vision`, `caching`, `api`, `beta`, `max_input`, `default`

### ModelParameterMapping

Effort level to API parameter conversion. **Storage:** `llm-tools/model-parameter-mapping.json`

- `effort_levels`, `defaults`, `effort_mapping`
- Per level in `effort_mapping`: `temperature_factor`, `openai_reasoning_effort`, `openai_verbosity`, `anthropic_thinking_factor`, `anthropic_adaptive_effort`, `output_length_factor`

### ModelPricing

USD price per 1 million tokens. **Storage:** `llm-tools/model-pricing.json`

- `pricing.{provider}.{model_id}`: `input_per_1m`, `output_per_1m`, `currency`; optional `cached_per_1m`, `off_peak_factor`, `context_window_k`, `long_context` (`input_per_1m`, `output_per_1m`, `threshold_k`)
- Read by `analyze-costs.py` only when passed via `--pricing` (Section 4 LLMEV-FR-08)

### Prompt and Schema Files

- `evaluation/prompts/`: `transcribe-page.md`, `summarize-text.md`, `answer-from-text.md`, `judge-answer.md`, `compare-image-transcription.md` - starter prompts; no script loads them unless passed via a prompt flag
- `evaluation/schemas/default-questions.json` - question schema with the same 5 categories as the built-in default of `generate-questions.py`; used only when passed via `--schema-file`

### Pipeline Files

- **ProcessedOutput** - `{stem}_processed_{model}_run{NN}.md` in the `call-llm-batch.py` output folder; raw model text, no metadata
- **BatchMetadata** - `_batch_metadata_{model}.json`; one entry per written output
- **TokenUsage** - `_token_usage_{model}.json`; running totals per model
- **UsedSettings** - `used_settings_{model}.json`; CLI and API parameters of the batch, written once at batch start
- **QuestionsFile** - path given by `--output-file` of `generate-questions.py`
- **AnswersFile** - `answers_{model}.json` in the `generate-answers.py` output folder
- **ScoresFile** - `scores_{judge_model}.json` in the `evaluate-answers.py` output folder
- **ComparisonReport** - path given by `--output-file` of `compare-transcription-runs.py`
- **CostAnalysis** - path given by `--output-file` of `analyze-costs.py`

In all model-based file names, `/` and (call scripts only) `:` in the model ID are replaced by `_`.

## 4. Functional Requirements

**LLMEV-FR-01: API Key Loading**
- Keys file format: `KEY=value` per line; lines starting with `#` and empty lines are ignored
- Default: `.env` in the current working directory; override with `--keys-file`
- Missing keys file: exit code 1 in all scripts except `compare-transcription-runs.py` (warning, continues with no keys)
- Key names: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`; call scripts also read `ZAI_API_KEY`, `GEMINI_API_KEY` (or `GOOGLE_API_KEY`), `XAI_API_KEY`, `DEEPSEEK_API_KEY`, `MOONSHOT_API_KEY`
- A missing key for the selected provider exits with code 1

**LLMEV-FR-02: Model Routing (call scripts)**
- Model ID must match a `model_id_startswith` prefix; no match exits with code 1 and lists known prefixes
- The matched entry sets provider and parameter method; effort flags (`--temperature`, `--reasoning-effort`, `--output-length`, `--verbosity`) are converted via ModelParameterMapping
- Unsupported reasoning levels fall back to the nearest supported level with a `[WARN]` line
- `max_tokens` = `output_length_factor` x entry `max_output` (default 16384), capped at 131072 for `deepseek` and `moonshot`; raised to thinking budget + 1024 when it does not exceed the Anthropic thinking budget
- `--seed` is passed only when the entry has `seed: true`; otherwise `[WARN]` and ignored

**LLMEV-FR-03: Single Call (`call-llm.py`)**
- Required: `--model`, `--prompt-file`; optional `--input-file`, `--output-file`, `--keys-file`, `--write-json-metadata`, effort flags, `--seed`, `--response-format text|json`, `--use-prompt-caching`
- Input type by suffix: image (`.jpg .jpeg .png .gif .webp`) is attached as base64; text (`.txt .md .json .py .html .xml .csv`) is appended to the prompt after a `---` separator; any other suffix exits with code 1
- Without `--input-file` the prompt alone is sent
- Output text goes to `--output-file` or stdout
- `--write-json-metadata` writes `{output-file stem}.meta.json` next to the output, or `output_{YYYYMMDD_HHMMSS}.meta.json` in the working directory when writing to stdout

**LLMEV-FR-04: Batch Calls (`call-llm-batch.py`)**
- Required: `--model`, `--input-folder`, `--output-folder`, `--prompt-file`; optional `--runs` (default 1), `--workers` (default 4, values below 1 become 1), `--keys-file`, `--force`, `--clear-folder`, effort flags, `--seed`, `--response-format`, `--use-prompt-caching`
- Processes the top-level files of `--input-folder` with an image or text suffix, sorted by name; other files are ignored; no matching file exits with code 1
- Writes one ProcessedOutput per file and run; resume skips any output file that already exists unless `--force`
- After each written output: appends to BatchMetadata and adds to TokenUsage (both under a lock)
- Writes UsedSettings once before the first call
- `--clear-folder` deletes the output folder before processing
- Anthropic with `--use-prompt-caching` and more than 1 file: the first file runs alone to warm the cache, then the rest run in parallel
- An error on one file and run is logged and does not stop other files

**LLMEV-FR-05: Question Generation (`generate-questions.py`)**
- Required: `--model`, `--input-folder`, `--output-file`; optional `--schema-file`, `--workers` (default 4), `--keys-file`
- Same input suffixes as LLMEV-FR-03; images are attached, text is appended after `Content:`
- Built-in schema: 2 questions each for `easy`, `medium_facts`, `medium_inference`, `hard_reasoning`, `hard_details`; `--schema-file` replaces it when the file exists (only `categories` is used; a missing file falls back silently)
- Each question object gets `source_file` = path of its input file
- Output: one QuestionsFile written after all files finish
- Fixed output limit: 4096 tokens per call; effort flags are not supported

**LLMEV-FR-06: Answer Generation (`generate-answers.py`)**
- Required: `--model`, `--input-folder`, `--output-folder`, `--questions-file`; optional `--workers` (default 4), `--prompt-file`, `--keys-file`, `--clear-folder`
- Reads `.md` and `.txt` files from `--input-folder`, skipping names starting with `_`, names containing `.meta.`, and empty files
- Maps each question to the first loaded file whose stem contains the stem of the question `source_file` (or the reverse); one answer per question, not one per run
- Questions without a mapped file are logged and skipped
- Prompt template placeholders: `{question}`, `{text_content}`; default prompt is built in
- Output: one AnswersFile written after all questions finish; fixed output limit 2048 tokens per call

**LLMEV-FR-07: Answer Scoring (`evaluate-answers.py`)**
- Required: `--model` (judge), `--input-folder`, `--output-folder`; optional `--method llm|openai-eval` (default `llm`), `--judge-prompt`, `--pass-threshold` (default 4), `--workers` (default 4), `--keys-file`, `--clear-folder`
- Loads the `answers` arrays of all `.json` files in `--input-folder`; no answers exits with code 1
- `llm`: one judge call per answer in parallel; judge returns JSON `score` (0-5) and `rationale`; placeholders `{question}`, `{reference_answer}`, `{model_answer}`; fixed output limit 1024 tokens
- `openai-eval`: creates an OpenAI Eval with a `score_model` grader (range 0-5, `pass_threshold`), runs it on all answers, polls every 10 s, collects all output items, then deletes the eval configuration; temperature 0 is set except for model IDs starting with `o` or containing `gpt-5`
- `openai-eval` with a non-OpenAI judge model falls back to `llm` with a `[WARN]` line
- `passed` = score >= `--pass-threshold`; summary: total, passed, failed, pass rate (percent), average score
- Output: one ScoresFile written after all answers finish

**LLMEV-FR-08: Cost Analysis (`analyze-costs.py`)**
- Required: `--input-folder`, `--output-file`; optional `--pricing`
- Finds `_token_usage_*.json` recursively under `--input-folder`
- Pricing: `--pricing` file (its `pricing` object, or the whole file) when given and existing; otherwise a built-in table of OpenAI and Anthropic models
- Model price lookup: exact model ID, then the first key that contains or is contained in the model ID
- `long_context` prices apply when average tokens per call exceed `threshold_k` x 1000
- Models without price: cost 0 and `pricing_found: false`

**LLMEV-FR-09: Run Comparison (`compare-transcription-runs.py`)**
- Required: `--output-file` and exactly one of `--input-folder` or `--files`; optional `--group-by-input`, `--baseline`, `--method levenshtein|semantic|hybrid` (default `levenshtein`), `--judge-model`, `--judge-prompt`, `--keys-file`, effort flags (defaults: temperature and reasoning `medium`, output length `none`)
- `--input-folder` reads `.md` and `.txt` files not starting with `_`; at least 2 files are required
- Levenshtein: pairwise normalized distance, similarity (1 - distance), count of differing lines, exact-match flag, average similarity, maximum distance
- `--group-by-input` groups files by the name part before `_processed_` (or before `_run{N}`) and compares within each group of 2 or more files
- `hybrid`: text outside `<transcription_image>` tags is compared by Levenshtein; image sections of the first 2 files are compared pairwise by the judge (score 0-100, reported as 0.0-1.0); without image tags it falls back to Levenshtein with a `[WARN]` line
- `semantic` and `hybrid` require `--judge-model`

## 5. Design Decisions

**LLMEV-DD-01:** Use original API model IDs. Rationale: direct copy from provider documentation, no translation layer. [VERIFIED]

**LLMEV-DD-02:** Keys file uses `.env` syntax (`KEY=value`). Rationale: one format for all scripts and existing tooling. [VERIFIED]

**LLMEV-DD-03:** Incremental saving after every item is the target for all multi-item scripts. Rationale: a crash loses at most 1 item. Status: implemented only in `call-llm-batch.py`; the pipeline scripts write once at the end (Section 10). [VERIFIED]

**LLMEV-DD-04:** Machine-readable results are JSON files; model output text stays in plain `.md` files without embedded metadata. [VERIFIED]

**LLMEV-DD-05:** Token usage and batch metadata are stored in separate per-model files (`_token_usage_{model}.json`, `_batch_metadata_{model}.json`) instead of inside the outputs. Rationale: clean outputs, one file per model for cost analysis. [VERIFIED]

**LLMEV-DD-06:** Call scripts route by registry prefix entries (`model_id_startswith`, first match). Pipeline scripts use a fixed prefix test (`gpt-`, `o1-`, `o3-`, `claude`). Rationale: call scripts must support every registered provider; the pipeline was written for OpenAI and Anthropic only. [VERIFIED]

**LLMEV-DD-07:** Multi-item scripts run in parallel with `--workers` (default 4). Exceptions: `compare-transcription-runs.py` and `analyze-costs.py` run sequentially. Rationale: API calls are I/O bound. [VERIFIED]

**LLMEV-DD-08:** Parallelism uses a thread pool; shared result lists and metadata files are guarded by a lock. [VERIFIED]

**LLMEV-DD-09:** Atomic writes (write a `.tmp` file, then rename) were planned for all JSON outputs. Status: not implemented; all scripts write files directly (Section 10). [VERIFIED]

**LLMEV-DD-10:** Progress lines use `[ worker N ] [ x / n ] message` (N starting at 1). Warnings start with `[WARN]`, errors with `ERROR:`. [VERIFIED]

**LLMEV-DD-11:** Call scripts convert effort levels (`none` to `max`) into provider parameters via `model-parameter-mapping.json` and the registry entry `method`. Rationale: one effort vocabulary for every model. [VERIFIED]

**LLMEV-DD-12:** Anthropic prompt caching in `call-llm-batch.py` processes the first file alone before starting parallel workers. Rationale: parallel first requests would all miss the cache. [VERIFIED]

## 6. Implementation Guarantees

**LLMEV-IG-01:** Scripts MUST NOT modify input files. `--clear-folder` deletes only the output folder.

**LLMEV-IG-02:** `call-llm-batch.py` MUST write each ProcessedOutput and update BatchMetadata and TokenUsage before the worker starts its next file.

**LLMEV-IG-03:** API calls MUST get 3 attempts (waits 1 s, 2 s); after the last failure the item is logged as error and skipped; other items continue. Exception: `compare-transcription-runs.py` makes 1 attempt and records score 0 with the error text.

**LLMEV-IG-04:** Judge and question responses MUST be parsed after stripping a leading markdown code fence (`generate-questions.py`, `evaluate-answers.py`); `compare-transcription-runs.py` parses the first flat JSON object in the response.

**LLMEV-IG-05:** Call scripts MUST validate the model ID against registry prefixes before any API call.

**LLMEV-IG-06:** Call scripts MUST stop with exit code 1 when `model-registry.json` or `model-parameter-mapping.json` is missing. `compare-transcription-runs.py` MUST work without them (built-in defaults). The pipeline scripts do not read them.

**LLMEV-IG-07:** Scripts MUST write only to their output file or output folder. Exception: `call-llm.py --write-json-metadata` without `--output-file` writes the metadata file to the working directory.

## 7. Logging

**User-facing console output (stderr):**
- Audience: user or agent running a script from the terminal
- Goal: see which file is in progress, token counts per call, errors, and where the result was written
- Key operations: batch start (file count, workers, model), per-item start and result, final result path

**Expected output for `call-llm-batch.py`:**
```
API params: {'reasoning_effort': 'medium', 'max_tokens': 64000}
Processing 3 files with 4 workers, 1 run(s) each...
Model: gpt-5.4 (openai)
Settings saved to: out/used_settings_gpt-5.4.json
[ worker 1 ] [ 1 / 3 ] Processing: page01.jpg run 1
[ worker 2 ] [ 2 / 3 ] Processing: page02.jpg run 1
[ worker 1 ] [ 1 / 3 ] Done: page01_processed_gpt-5.4_run01.md (2180+1049 tokens)
[ worker 2 ] [ 2 / 3 ] ERROR: page02.jpg run 1: <error text>
Batch complete. Output: out
```

**Expected output for `evaluate-answers.py`:**
```
Evaluating 20 answers...
Method: llm, Judge model: gpt-5.4, Pass threshold: 4
Using 4 workers
[ worker 1 ] [ 1 / 20 ] Evaluating: What is the total revenue in 2024?...
[ worker 1 ] [ 1 / 20 ] Score: 5/5 [PASS]

Results: 17/20 passed (85.0%), avg score: 4.35
Output: 'scores/scores_gpt-5.4.json'.
```

Script-level selftest output (`llm-tools-selftest.py`) is out of scope.

## 8. Data Structures

### BatchMetadata (`_batch_metadata_{model}.json`)

```json
{"model": "gpt-5.4", "files": [{"output_file": "page01_processed_gpt-5.4_run01.md", "source_file": "images/page01.jpg", "model": "gpt-5.4", "run": 1, "usage": {"input_tokens": 2180, "output_tokens": 1049}, "timestamp": "2026-01-15T10:30:15+00:00"}], "last_updated": "2026-01-15T10:30:15+00:00", "total_files": 1}
```

### TokenUsage (`_token_usage_{model}.json`)

```json
{"model": "gpt-5.4", "total_input_tokens": 54500, "total_output_tokens": 26225, "calls": 25, "last_updated": "2026-01-15T10:35:00+00:00"}
```

### UsedSettings (`used_settings_{model}.json`)

```json
{"model": "gpt-5.4", "cli_parameters": {"temperature": "medium", "reasoning_effort": "medium", "output_length": "medium", "verbosity": null, "seed": null}, "api_parameters": {"reasoning_effort": "medium", "max_tokens": 64000}, "prompt_file": "prompts/transcribe-page.md", "batch_started": "2026-01-15T10:30:00+00:00"}
```

### QuestionsFile

```json
{"model": "gpt-5.4", "total_questions": 10, "generated_at": "2026-01-15T11:00:00+00:00", "questions": [{"question": "What is the total revenue in 2024?", "category": "easy", "reference_answer": "4,700.50 million USD", "answerable": true, "source_file": "images/page01.jpg"}]}
```

### AnswersFile (`answers_{model}.json`)

```json
{"model": "gpt-5.4", "total_answers": 10, "generated_at": "2026-01-15T11:10:00+00:00", "answers": [{"question": "What is the total revenue in 2024?", "category": "easy", "reference_answer": "4,700.50 million USD", "model_answer": "4,700.50 million USD", "source_file": "images/page01.jpg", "model": "gpt-5.4", "usage": {"input_tokens": 1650, "output_tokens": 12}}]}
```

### ScoresFile (`scores_{judge_model}.json`)

```json
{"judge_model": "gpt-5.4", "pass_threshold": 4, "total_evaluated": 10, "passed": 8, "failed": 2, "pass_rate": 80.0, "average_score": 4.2, "evaluated_at": "2026-01-15T11:20:00+00:00", "scores": [{"question": "What is the total revenue in 2024?", "category": "easy", "reference_answer": "4,700.50 million USD", "model_answer": "4,700.50 million USD", "score": 5, "rationale": "Exact match", "passed": true, "judge_model": "gpt-5.4", "source_file": "images/page01.jpg", "answer_model": "gpt-5.4"}]}
```

### CostAnalysis

```json
{"summary": {"total_input_tokens": 54500, "total_output_tokens": 26225, "total_tokens": 80725, "total_cost": 0.5296, "currency": "USD", "models_used": 1}, "by_model": [{"model": "gpt-5.4", "provider": "openai", "total_input_tokens": 54500, "total_output_tokens": 26225, "total_calls": 25, "input_cost": 0.13625, "output_cost": 0.393375, "total_cost": 0.529625, "currency": "USD", "pricing_found": true}], "analyzed_at": "2026-01-15T12:00:00+00:00", "files_processed": 1}
```

### ComparisonReport (not grouped)

```json
{"summary": {"method": "levenshtein", "total_files": 2, "exact_match": false, "avg_similarity": 0.9812, "max_distance": 0.0188}, "input_files": [{"path": "out/page01_processed_gpt-5.4_run01.md", "size_bytes": 2048}], "comparison": {"files": ["page01_processed_gpt-5.4_run01.md", "page01_processed_gpt-5.4_run02.md"], "exact_match": false, "pairwise": [{"a": "page01_processed_gpt-5.4_run01.md", "b": "page01_processed_gpt-5.4_run02.md", "distance": 0.0188, "similarity": 0.9812, "diff_lines": 3}], "avg_similarity": 0.9812, "max_distance": 0.0188}, "generated": "2026-01-15T12:10:00+00:00"}
```

With `--group-by-input`, `summary` has `total_groups`, `total_files`, `exact_matches`, `avg_similarity`, `max_distance`, and `comparisons[]` holds one comparison per group with a `group` key. `semantic` and `hybrid` add `summary.judge_usage` (`model`, `total_input_tokens`, `total_output_tokens`, `calls`) when the judge was called.

## 9. Edge Cases

**LLMEV-EC-01:** Model ID matches no registry prefix (call scripts) -> exit code 1, `ERROR: Unknown model` with the list of known prefixes

**LLMEV-EC-02:** Pipeline script model ID not starting with `gpt-`, `o1-`, `o3-`, or `claude` (for example `o4-mini`, `gemini-2.5-pro`) -> exit code 1, `ERROR: Cannot detect provider`

**LLMEV-EC-03:** Input file with an unsupported suffix -> `call-llm.py` exits with code 1; `call-llm-batch.py` and `generate-questions.py` ignore the file

**LLMEV-EC-04:** Judge response in `evaluate-answers.py --method llm` is not valid JSON -> item logged as `ERROR` and missing from `scores`; totals count only scored items

**LLMEV-EC-05:** Judge response in `compare-transcription-runs.py` contains no JSON object -> score 50 with difference `Could not parse response`; judge call exception -> score 0 with the error text

**LLMEV-EC-06:** Question whose `source_file` matches no processed file -> logged `No transcription for: ...`, no answer entry

**LLMEV-EC-07:** Several runs of the same source in the `generate-answers.py` input folder -> only the first matching file in folder order is used

**LLMEV-EC-08:** OpenAI Eval run reports `failed` -> exit code 1; run not `completed` after (number of answers + 5) polls of 10 s -> exit code 1 (`TIMEOUT`)

**LLMEV-EC-09:** `--schema-file` path does not exist -> built-in schema used without a warning

**LLMEV-EC-10:** `analyze-costs.py` model without price (for example `o3` or `o1` without a dash, or any non-OpenAI, non-Anthropic model with the built-in table) -> cost 0 and `pricing_found: false`

**LLMEV-EC-11:** `--clear-folder` with an output folder that equals or contains the input folder -> the inputs are deleted; no guard exists

**LLMEV-EC-12:** `compare-transcription-runs.py` with fewer than 2 readable files, or with both `--input-folder` and `--files` -> exit code 1

**LLMEV-EC-13:** API key for the selected provider missing -> exit code 1 (`compare-transcription-runs.py`: every judge call fails and scores 0)

## 10. Open Gaps

Implementation deviations from the design goals above. Listed so the SPEC states the real behavior; fixes need a separate decision.

- **No incremental save in pipeline scripts** - `generate-questions.py`, `generate-answers.py`, `evaluate-answers.py` write their result once at the end; a crash loses all results (LLMEV-DD-03)
- **No atomic writes** - all JSON files are written directly; the `.tmp` + rename helper exists in some scripts but is not called (LLMEV-DD-09)
- **One answer per source, not per run** - `generate-answers.py` cannot evaluate multiple `call-llm-batch.py --runs` outputs of the same source in one pass (LLMEV-EC-07)
- **No category averages or score distribution** in the ScoresFile
- **`--method semantic` is not implemented** - it requires `--judge-model` but produces the same Levenshtein-only result as `levenshtein`
- **Unused flags** - `compare-transcription-runs.py --baseline` and `call-llm.py` / `call-llm-batch.py --response-format` are accepted but have no effect
- **Pricing source split** - `analyze-costs.py` uses its built-in OpenAI and Anthropic table unless `--pricing` is given; it does not read `model-pricing.json` by default, so prices can diverge
- **Pipeline scripts not registry-driven** - fixed output limits (4096, 2048, 1024 tokens), no effort flags, OpenAI and Anthropic only
- **`compare-transcription-runs.py`** - no retry, effort list without `max`

## 11. Verification Checklist

- [ ] LLMEV-FR-01: Keys file parsing ignores `#` lines and empty lines; missing file exits with code 1 (except `compare-transcription-runs.py`)
- [ ] LLMEV-FR-02: Unknown prefix exits with code 1; unsupported effort falls back with `[WARN]`; `--seed` honored only with registry `seed: true`
- [ ] LLMEV-FR-03: `call-llm.py` image, text, and no-input cases; unknown suffix exits with code 1; `.meta.json` location
- [ ] LLMEV-FR-04: Output names `{stem}_processed_{model}_run{NN}.md`; existing outputs skipped unless `--force`; BatchMetadata, TokenUsage, UsedSettings written
- [ ] LLMEV-FR-05: Built-in schema has 5 categories x 2 questions; every question has `source_file`
- [ ] LLMEV-FR-06: `_` files, `.meta.` files, and empty files skipped; one answer per question
- [ ] LLMEV-FR-07: `llm` and `openai-eval` methods; non-OpenAI judge falls back to `llm`; `passed` uses `--pass-threshold`
- [ ] LLMEV-FR-08: `_token_usage_*.json` found recursively; `long_context` threshold applied; missing price gives `pricing_found: false`
- [ ] LLMEV-FR-09: Grouping by `_processed_` and `_run{N}`; `hybrid` splits `<transcription_image>` sections
- [ ] LLMEV-IG-01 to LLMEV-IG-07 hold for every script
- [ ] Section 8 JSON keys match the files the scripts write
- [ ] Section 10 Open Gaps re-checked after any change to the scripts

## 12. Document History

**[2026-12-05 17:20]**
- Changed: Full rewrite from current code (`/verify` + `/fact-check`, user request: specs in sync with implementation)
- Changed: Title, Goal, Target folder for merged `llm-tools` layout; removed superseded-layout note, old folder trees, and Prerequisites
- Removed: Code snippets and implementation function references (SPEC-CT-02)
- Fixed: Questions, answers, scores, token usage, and batch metadata schemas to match script output
- Fixed: Resume detection (existing output file, not JSON parse failure), output file names, provider list (7 providers in call scripts, 2 in pipeline scripts)
- Fixed: LLMEV-IG-06 (call scripts require registry and mapping), LLMEV-FR-07 (no category averages, no raw output save), LLMEV-FR-06 (one answer per question)
- Added: LLMEV-FR-09 `compare-transcription-runs.py`, LLMEV-DD-11, LLMEV-DD-12, LLMEV-IG-07, Edge Cases, Open Gaps, Logging, Verification Checklist
- Removed: Reference to `openai_backendtools.retry_on_openai_errors()` (not found in workspace)

**[2026-10-29 15:30]**
- Changed: Target folder to `llm-tools/`; added superseded-for-layout note (skill merged into `llm-tools`, LLMTOOLS-IN01)

**[2026-01-23 10:36]**
- Changed: Default schema categories to generic types (medium_inference, hard_reasoning, hard_details)
- Added: `--clear-folder` to generate-answers.py and evaluate-answers.py parameters
- Fixed: `--judge-prompt` clarified as file path (.md)

**[2026-01-22 21:23]**
- Changed: LLMEV-IG-03 added image encoding/embedding retry (3x)

**[2026-01-22 21:21]**
- Added: LLMEV-DD-09 atomic file writes (temp file pattern)
- Added: LLMEV-DD-10 structured logging with worker ID
- Added: Prerequisites section (Python, dependencies, API keys)
- Changed: LLMEV-DD-08 explicit ThreadPoolExecutor + threading.Lock
- Changed: LLMEV-FR-04 resume detection via JSON parse failure
- Changed: LLMEV-IG-03 explicit retry policy (3x backoff) + JSON fence strip
- Changed: MUST-NOT-FORGET added retry pattern reference

**[2026-01-22 21:03]**
- Fixed: Script names updated throughout (call-llm.py, call-llm-batch.py, generate-answers.py)
- Fixed: Parameter names made explicit (--keys-file, --input-folder, --output-folder, --prompt-file)
- Fixed: Removed --input-type override (auto-detect only)
- Fixed: Removed --questions-per-item (use --schema-file)
- Added: File type annotations to all input/output parameters
- Added: Pipeline dependency notes to parameters

**[2026-01-22 20:19]**
- Added: Concurrency (`--workers N`) as standard feature for all batch scripts
- Changed: Strengthened incremental save policy - MUST save after EACH item
- Added: Thread-safe incremental saving pattern for parallel execution
- Added: LLMEV-DD-08 for thread-safe file operations

**[2026-01-22 20:16]**
- Initial specification created
- Analyzed 7 source scripts from _ModelComparisonTest
- Defined 8 functional requirements
- Defined 7 design decisions
- Defined 6 implementation guarantees
