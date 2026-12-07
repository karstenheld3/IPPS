# Session Notes

Populated by `/session-new` workflow. Captures session context, decisions, and agent instructions for a specific development task.

**Doc ID**: MDLRGUP-MDLOCRBMK-NOTES

## MUST-NOT-FORGET

- [PROMPTSYSTEM_FOLDER] is the source of truth. Never edit [AGENT_FOLDER] directly
- Use placeholders in all workspace/session files, never ephemeral version strings or repo names
- Record the user's session-starting prompt verbatim in Initial Request below
- NO in-house evaluation campaigns: never spend days or thousands of EUR in tokens evaluating dozens of models (user 2026-12-07 13:13). OCR data comes from public sources and vendor docs; own tests only as small spot checks

## Table of Contents

- [MUST-NOT-FORGET](#must-not-forget)
- [Initial Request](#initial-request)
- [Session Info](#session-info)
- [Agent Instructions](#agent-instructions)
- [Key Decisions](#key-decisions)
- [Important Findings](#important-findings)
- [Topic Registry](#topic-registry)
- [Topic Folders](#topic-folders)
- [Step Folders](#step-folders)
- [Bug List](#bug-list)
- [Significant Prompts Log](#significant-prompts-log)

## Initial Request

**MANDATORY**: Record the user's session-starting prompt verbatim. This preserves intent and prevents drift.

````text
@[/session-load] E:\dev\IPPS\_Sessions\!ModelRegistryUpdate

create new topic folder

@[/deep-research] all OCR benchmarks

Goal: We want to pick one OCR benchmark and extend our model inventory with a practical OCR scoring. This scoring must define how much jpg material we can send into each model while keeping optimal OCR results. We also want to know how low the resolution can get so the transcibe.md workflow can token optimize the input jpg resolution (dpi).

@[/go] until we have enough data
````

**Agent rule**: Copy-paste the user's first substantive message that defines the session goal. If prompt is trivial (<20 tokens), write "See Goal above" instead.

## Session Info

- **Started**: 2026-12-07
- **Goal**: Pick one OCR benchmark and extend model inventory with practical OCR scoring that defines how much JPG material each model can handle while keeping optimal OCR results, and find minimum JPG resolution (DPI) for transcribe.md token optimization.
- **Goal (2026-12-07 13:07)**: Distribute per-model OCR data in the registry JSON and `MODEL_INVENTORY.md` that is easy to read and that scripts can use for transcription and OCR tasks
- **Cost constraint (2026-12-07 13:13)**: The whole point is to NOT spend days and thousands of EUR in tokens on evaluations of dozens of models. Use public benchmark data and vendor limits; own measurement only as small spot checks of a few models (a few USD, minutes)
- **Operation Mode**: IMPL-ISOLATED
- **Output Location**: E:\dev\IPPS\_Sessions\!ModelRegistryUpdate\T04_MDLOCRBMK_OCRBenchmarks_2026-12-07

## Agent Instructions

- Follow `/deep-research` workflow using MCPI strategy.
- Target one benchmark that can be used to score vision models on document OCR.
- Define practical limits: image height/width, total pixels, DPI, file size, and number of images per prompt.
- Update `MODEL_INVENTORY.md` Notes column with OCR findings where applicable.
- Keep all sources in `_sources/` and `_download_gitignore/`.

## Key Decisions

- **MDLOCRBMK-DD-01**: Primary OCR benchmark is FlowX GAUGE Document OCR. Rationale: document-focused, known ground truth, 95% margins, covers inventory models, reports cost/latency.
- **MDLOCRBMK-DD-02**: Web-page screenshots use one full-page JPG split into 2000 px parts with 100 px overlap; max 5 parts per prompt.
- **MDLOCRBMK-DD-03**: Default DPI is 150 for web pages and 120 for PDFs; 300 DPI for degraded scans; higher DPI wastes tokens without accuracy gains.
- **MDLOCRBMK-DD-05** (user, 2026-12-07 13:13): no in-house evaluation of dozens of models; reuse public scores and vendor limits; own runs limited to spot checks
- **MDLOCRBMK-DD-04**: `gpt-6-luna` remains default transcription model for clean pages; use `claude-sonnet-5-5` for tables/scans and `gemini-4-argon` for math.

## Important Findings

- GPT-4.1 word accuracy: 1.1% at 15 DPI, 98.5% at 150 DPI, 99.0% at 300 DPI.
- MLLMs match conventional OCR at ~300 ppi and drop significantly below 150 ppi.
- FlowX GAUGE scores: Claude Sonnet 5.5 97.5%, GPT-6 Luna 87.8%, Gemini 4 Argon 96.6%, GPT-6.1-terra 94.9%.
- OpenOCR hard-document scores reveal weaknesses: GPT-6 Luna 38.2% (tables 24%, math 16%), Gemini 4 Argon 68.1% (math 80%, tables 56%).
- MODEL_INVENTORY.md and transcribe.md OCR edits were proposed but are NOT in the files (checked 2026-12-07 13:10); inventory Notes are regenerated from registry `inventory_note`
- Registry `model_id_startswith[].vision` blocks exist but no script reads them; Claude 5 / Fable values (1568 px) and GPT-6 values (2048 px, 2500 patches) differ from the vendor limits in IN04
- `transcribe-image-to-markdown.py` `detect_provider` supports only OpenAI and Anthropic; other providers fall back to the OpenAI endpoint

## Topic Registry

Maintain list of TOPIC IDs used in this session. Topics MUST be 7-14 uppercase chars. Register globally in ID-REGISTRY.md before use. SUBTOPICs (used in T##/S## nested folders) register HERE only.

**Global topics** (registered in ID-REGISTRY.md):
- `MDLRGUP` - Model Registry Update
- `MDLOCRBMK` - OCR Benchmarks for Model Inventory

**Subtopics** (session-local, used in T##/S## folder nested IDs):
- (none)

## Topic Folders

Independent work streams (see @skills:session-management Topic Folders).

- (none)

## Step Folders

Sequential pipeline steps (see @skills:session-management Step Folders).

- (none)

## Bug List

Session-local bug tracking. SESSION <-> TOPIC is 1:1, so simple list suffices.
Get next number by counting existing entries. See `/bugfix` workflow.

Format: `[TOPIC]-BG-NNNN` - Description - Status
Example: MDLRGUP-MDLOCRBMK-BG-0001 - Token refresh race condition - Resolved

- (none yet)

## Significant Prompts Log

**Agent rule**: Record prompts that change direction, add requirements, or clarify intent. Use 4-backtick fence with `text` language tag. Do NOT record prompts from `_PROMPTS_*.md` files — those are already documented in the file itself.

**Format**: `[YYYY-MM-DD HH:MM]` + one-line context, then fenced prompt.

[2026-12-07 13:07] User reloaded the topic, asked for the current recommendation, a critical review, and 3 options to integrate OCR into the inventory and JSON files (propose only)
````text
@[/session-load] E:\dev\IPPS\_Sessions\!ModelRegistryUpdate\T04_MDLOCRBMK_OCRBenchmarks_2026-12-07

What is the current recommendation? 
How should we integrate OCR into our model inventory and the json files so that our processes and workflows know how to ensure good transcription quality when using different models?

Goal: Extend these files so that we end up distributing per model data that is easy to interpret and programatically use for transcription and OCR tasks.

@[e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_INFO_HOW_TO_ORGANIZE_LLMS_BY_CAPABILITY.md:L1-L520] 
@[e:\dev\IPPS\_Sessions\!ModelRegistryUpdate\_PROMPTS_ModelInventoryUpdate_TEMPLATE.md:L1-L567] 

Think hard and critically about the proposed benchmark and solution.

Then propose 3 options to implement this
````
