# ID Registry

Inventory of all IDs, acronyms, and named concepts in the DevSystem.

## Frameworks

- **AGEN** - Agentic English. Controlled vocabulary for agent-human communication
- **EDIRD** - Explore, Design, Implement, Refine, Deliver. 5-phase workflow model
- **STRUT** - Structured Thinking. Method for planning and tracking complex autonomous work
- **TRACT** - Traceability concept/goal. Ensuring development artifacts remain connected from ideation to maintenance
- **TRACTFUL** - TRACT implementation via documents. Traceable Requirements Artifacts and Coded Templates For Unified Lifecycle
- **TDID** - Tractful Document ID system (defined in TRACTFUL spec section 4)

## Core Identifiers

- **TOPIC** - 7-14 uppercase letters identifying a component (e.g., `CRAWLENG`, `AUTHSYST`). Grandfathered topics (pre-2026-06-16) may be 2-6 chars.
- **SUBTOPIC** - 7-14 uppercase letters identifying a subfolder scope within a session. Registered in session NOTES.md only, not here. Used in nested Doc IDs: `[TOPIC]-[SUBTOPIC]-[DOC][NN]`
- **TDID** - Tractful Document ID. Format: `[TOPIC]-[DOC][NN]` or nested: `[TOPIC]-[SUBTOPIC]-[DOC][NN]`
- **FEATURE_SLUG** - Kebab-case feature identifier (e.g., `user-authentication`)

## Document Type IDs

- **IN** - INFO document (research, analysis)
- **SP** - SPEC document (specifications)
- **IP** - IMPL document (implementation plan)
- **TP** - TEST document (test plan)
- **TK** - TASKS document (partitioned work items)
- **RV** - REVIEW document (review findings)
- **LN** - LEARNINGS document (retrospective analysis)

## Spec-Level Item IDs

Used in SPEC documents. Format: `[TOPIC]-[TYPE]-[NN]`

- **FR** - Functional Requirement
- **DD** - Design Decision
- **IG** - Implementation Guarantee
- **NFR** - Non-Functional Requirement
- **AC** - Acceptance Criterion

## Plan-Level Item IDs

Used in IMPL/TEST documents. Format: `[TOPIC]-[DOC][NN]-[TYPE]-[NN]`

- **EC** - Edge Case
- **IS** - Implementation Step
- **TC** - Test Case
- **VC** - Verification Checklist item

## Tracking Item IDs

Used in PROBLEMS.md, FAILS.md, REVIEW.md. Format: `[TOPIC]-[TYPE]-[NNNN]`

- **BG** - Bug (defect in existing code)
- **FT** - Feature (new functionality request)
- **PR** - Problem (issue discovered during session)
- **FX** - Fix (documented fix for a problem)
- **TK** - Task (general work item)
- **RV** - Review finding
- **FL** - Failure log entry
- **LN** - Learning entry

## Source IDs (INFO documents)

Format: `[TOPIC]-[DOC]-SC-[SOURCE_ID]-[SOURCE_REF]`

- **SC** - Source marker

## Agentic concepts and strategies

- **PREN** - "Proper english" - precise natural language avoiding confusion, ambiguities, term conflicts 
- **AGEN** - "Agentic english" - proper english, enriched with semantics like `@mentions`, `/workflow`, `[INSTRUCTION]`, etc.
- **HWH** - Human Work Hours. Human equivalent effort estimate. Example: "max 0.5 HWH per task"
- **AWH** - Agent Work Hours. Agent time estimate. Example: "complete in < 5mins AWH"
- **MEPI** - Most Executable Point of Information (used for research and decision making)
- **MCPI** - Most Complete Point of Information (used for research)
- **SOCAS** - Signs Of Confusion And Sloppiness (15 criteria)
- **MNF** - Must Not Forget. Technique for critical item tracking during task execution
- **APAPALAN** - As Precise As Possible, As Little As Necessary. Conciseness principle for workflows and documents
- **VCRIV** - Verify, Critique, Reconcile, Implement, Verify. Quality pipeline for logic and design review. Runs `/verify` → `/critique` → `/reconcile` → `/implement` → `/verify`
- **FACRIV** - Fact-check, Reconcile, Implement, Verify. Quality pipeline for factual claim verification. Runs `/fact-check` → `/reconcile` → `/implement` → `/verify`

## States (no brackets)

### Workflow Types
- **BUILD** - Primary output is working code
- **SOLVE** - Primary output is knowledge/decisions/documents

### Complexity (BUILD)
- **COMPLEXITY-LOW** - Single file, clear scope (patch version)
- **COMPLEXITY-MEDIUM** - Multiple files, some dependencies (minor version)
- **COMPLEXITY-HIGH** - Breaking changes, new patterns (major version)

### Problem Types (SOLVE)
- **RESEARCH** - Explore topic, gather information
- **ANALYSIS** - Deep dive into data or situation
- **EVALUATION** - Compare options, make recommendations
- **WRITING** - Create documents, books, reports
- **DECISION** - Choose between alternatives
- **HOTFIX** - Production down
- **BUGFIX** - Defect investigation
- **CHORE** - Maintenance analysis
- **MIGRATION** - Data or system migration

<!-- START: Core -->
### Core States
- **SESSION-MODE**
- **PROJECT-MODE**

### Core Operation Modes
- **IMPL-CODEBASE**
- **IMPL-ISOLATED**
<!-- END: Core -->

<!-- START: Skill: workspace-management -->
### workspace-management States
- **SINGLE-PROJECT**
- **MONOREPO**
- **WORKSPACE**
- **SINGLE-VERSION**
- **MULTI-VERSION**
- **SYNCED**
- **SELF-CONTAINED**
- **SOFTWARE-DEV**
- **GENERAL**
<!-- END: Skill: workspace-management -->

<!-- See devsystem-core.md for definitions and behavior of each state -->

## Labels

### Severity
- **[CRITICAL]** - Production failure risk
- **[HIGH]** - Likely failure under normal conditions
- **[MEDIUM]** - Edge case failure risk
- **[LOW]** - Minor issue

### Assumption
- **[VERIFIED]** - Confirmed correct
- **[UNVERIFIED]** - Made without evidence
- **[CONTRADICTS]** - Conflicted with reality
- **[OUTDATED]** - May no longer be valid
- **[INCOMPLETE]** - Missing critical considerations

### Status
- **[RESOLVED]** - Issue fixed
- **[WONT-FIX]** - Accepted trade-off
- **[NEEDS-DISCUSSION]** - Requires consultation

## Tracking Documents

- **NOTES** - Key decisions, topic registry, current phase
- **PROGRESS** - To Do, In Progress, Done, phase plan
- **PROBLEMS** - Issues discovered during session
- **FAILS** - Failure log (what went wrong)
- **LEARNINGS** - Retrospective analysis (via `/learn`)

## Project Topics

- **AGNTMAPR** - Agentic MapReduce (Devin's 5-stage pipeline for whole-codebase reasoning: Plan, Shard, Map, Reduce, Verify) - 2026-01-17
- **AGNTPROB** - Agentic Problems (categorized failure patterns in AI-assisted development) - 2026-07-08
- **AIDET** - AI Writing Detection (detection methods, signals, heuristics for identifying AI-generated text) - 2026-06-05
- **AMSW** - Auto Model SWitcher (Windsurf model switching automation) - 2026-01-26
- **AXCEL** - Agent Excel Skill (Excel automation from Cascade agent) - 2026-01-17
- **BNCL** - Binoculars Cross-Perplexity Detection (zero-shot AI text detection via cross-model perplexity ratio) - 2026-06-05
- **CLCD** - Claude Code reference (cross-agent compatibility: `Docs/_INFO_HOW_CLAUDE_CODE_WORKS.md`) - 2026-01-15
- **DOCWRITEFW** - Document Writing Frameworks (analytical/communication frameworks for IPPS document quality) - 2026-04-12
- **DRPRF** - Deep Research Profile Templates (personal, company, organization, network profile research) - 2026-05-25
- **DVDT** - Devin Desktop (Windsurf IDE renamed to Devin Desktop; INFO_HOW_DEVIN_WORKS reference doc) - 2026-05-27
- **EDIGA** - Energie Digitalisierung A (digitalization in energy sector research) - 2026-01-17
- **ENDIG** - Energie Digitalisierung (digitalization in energy sector research) - 2026-01-17
- **ENDSY** - Energie Digital Synthese (consolidated INFO from EnergieDigitalA + B) - 2026-01-17
- **FCTCHECK** - Factcheck Workflow (factuality verification for agent-generated documents). INFO: `Docs/Concepts/_INFO_HOW_TO_CHECK_FACTUALITY.md` - 2026-08-30
- **FINRESAI** - Finance Research AI (research quality/speed value in finance, AI application critique) - 2026-01-17
- **FINSTRWF** - Follow Instructions Workflow (post-execution instruction-following gap analysis and remediation) - 2026-06-12
- **FLCOR** - Fail Correction (cross-repo fails collection and analysis) - 2026-01-17
- **GCRU** - Global Coding Rules (universal coding conventions) - 2026-01-17
- **GLOB** - Global/project-wide items - 2026-01-22
- **PRECONFIRM** - Pre-given user confirmation honored by workflows (no repeated confirmation prompts) - 2026-11-17
- **IPPSPRMTFMT** - IPPS Prompt File Format (syntax, semantics, execution model for prompt queue files) - 2026-08-31
- **HMNWRTPTN** - Human Writing Patterns (forensic linguistics research for conversation humanizing rules) - 2026-07-16
- **INVESTIGATE** - Investigate Workflow (structured investigation with STRUT plan and append-only log) - 2026-09-09
- **LLMCG** - LLM Code Generation (RAG-augmented vs fine-tuned vs prompt-engineered approaches comparison) - 2026-01-17
- **LLMEV** - LLM Evaluation Skill (generic evaluation pipeline) - 2026-01-23
- **LLMTR** - LLM Transcription Skill (image-to-markdown, audio-to-markdown) - 2026-01-26
- **LMWS** - LM Studio + Windsurf integration research - 2026-01-29
- **LSTDIRBUG** - `list_dir` tool recursive item count bug investigation (gitignored folders report 0 items) - 2026-11-23
- **MCPS** - MCP server integrations - 2026-01-22
- **MDPDF** - Markdown to PDF Renderer (Python tool with theme.json and settings.json) - 2026-05-01
- **MECE** - Mutually Exclusive, Collectively Exhaustive (grouping/decomposition quality principle) - 2026-04-12
- **MECT** - Minimal Explicit Consistent Terminology (communication design principle) - 2026-01-17
- **MEPI** - MEPI/MCPI research depth principle - 2026-01-24
- **MINTO** - Minto Pyramid Principle (communication framework research and reference) - 2026-01-17
- **MIPPS** - Minimal IPPS (DevSystem compression pipeline) - 2026-03-20
- **NTICP** - Network Traffic Interception (programmatic HTTPS interception for LLM prompt extraction) - 2026-01-17
- **OCLAW** - OpenClaw exploration (remote agent interaction via WhatsApp/Cascade) - 2026-01-17
- **PLWR** - DEPRECATED 2026-11-11 (skill removed). Chrome extension browser automation - 2026-03-15
- **RECSLFIM** - Recursive Self-Improvement (AI systems accelerating or automating their own development) - 2026-08-13
- **REPRT** - Report Writing (DevSystem capability for Minto Pyramid-based high-quality reports) - 2026-04-16
- **RLSPROJ** - Release Project Workflow (unified multi-repo tagging and release notes process) - 2026-09-05
- **RUSESCPOL** - Russia escalation policy in Ukraine war (official statements, nuclear doctrine, red lines) - 2026-01-17
- **SDDEV** - Spec-Driven Development (research topic) - 2026-01-17
- **STYLO** - Stylometric Profiling (feature-based AI text detection via writing style analysis) - 2026-06-05
- **SUMQR** - Summary Quality Rules (improving enforcement and quality of summaries) - 2026-04-12
- **TOOLS** - .tools folder relocation and path updates - 2026-02-11
- **TRNGFX** - Transcription graphics/ASCII art optimization - 2026-01-22
- **WMRK** - Watermarking and Provenance (SynthID-Text, C2PA, embedded signal detection for AI-generated text) - 2026-06-05
- **WS2DV** - Windsurf 2.0 and Devin (deep research on Windsurf 2.0 release features and Devin integration) - 2026-01-17
- **WSFT** - Windsurf Features (comprehensive feature research for updating WSRF-IN01) - 2026-01-17
- **WSKMGMT** - Workspace Management Skill (DevSystem V5.0 workspace/project operations skill) - 2026-09-03
- **WSWN** - What? So What? Now What? (reflective framework deep research, Borton/Driscoll/Rolfe) - 2026-04-12
- **WSTKTRAC** - Windsurf Token Logging (token usage tracking via hooks) - 2026-01-17
- **WRTPRMPT** - Write Prompts Workflow (prompt queue file generation for sequential headless execution) - 2026-08-31
- **ASCIIART** - ASCII Art Guidelines (creation guidelines, rules, and helper scripts for ASCII art in markdown) - 2026-09-10
- **XLATE** - Translation quality (LLM translation improvement methods, DeepL integration, reflection workflow) - 2026-05-05
- **ZAIINT** - Z.AI Integration (GLM model integration into llm-evaluation skill) - 2026-01-17
- **PWRSKILL** - Playwright MCP Skill Improvements (download handling, upload button fixes) - 2026-09-11
- **DVNSWE2** - Devin SWE-2 Model (Cognition SWE-2 coding model analysis, instruction-following implications for IPPS) - 2026-09-12
- **EFRTPRDM** - Effort Parameter Paradigm (industry-wide shift from sampling parameters to effort levels across OpenAI, Anthropic, Google, Cognition) - 2026-09-12
- **GRUC** - Guides Rules Checks (pre-calculated compliance criteria: GUIDE, RULES, CHECKS, EXAMPLE file types) - 2026-09-12
- **IPPSSKLS** - IPPS Skills (skill structure and GRUC implementation requirements) - 2026-09-12
- **IPPSWFLW** - IPPS Workflows (workflow standard: structure, modes and defaults, guards, workflow scripts, reasoning score, tool-call budget, GRUC consumption) - 2026-09-12
- **IPPSTMPL** - IPPS Templates (template structure and GRUC implementation requirements) - 2026-09-12
- **PRMTSCN** - Prompt Self-Contained Architecture (self-contained prompts, context cards, start/end-of-prompt protocols) - 2026-09-12
- **IPPSGAP** - IPPS Gap Analysis (LLM best practices comparison against llmbestpractices.com) - 2026-09-12
- **APIGWYPAT** - API Gateway Patterns (comparison of reverse proxy, API abstraction, edge computing patterns) - 2026-09-12
- **NOTIFSYS** - Notification System (multi-tier notification delivery system with domain objects) - 2026-09-12
- **MICROCOM** - Microservices Communication Patterns (synchronous, asynchronous, event-driven layer comparison) - 2026-09-12
- **TYPESAFE** - Type-Safe APIs (MINTO article on type safety adoption for API design) - 2026-09-12
- **AUTHPROT** - Authentication Protocols (OAuth 2.0, OpenID Connect, SAML, JWT comparison research) - 2026-09-12
- **ANTBLGTRNS** - Anthropic Blog Transcription and Evaluation (225 articles transcribed, 14 selected for gap analysis vs IPPS) - 2026-09-13
- **DVNFUSION** - Devin Fusion Harness (Cognition's multi-model lead+sidekick agent architecture for token-efficient coding) - 2026-09-15
- **IPPSKBNDL** - IPPS Knowledge Bundle Format (folder-and-document format for agent-optimized knowledge retrieval with progressive disclosure) - 2026-09-15
- **CDNGTSTS** - Coding Conventions Test Optimization (GRUC files for test guides, rules, and checks in the coding-conventions skill) - 2026-09-16
- **DEVTESTS** - Development Tests Optimization (patterns for structuring and running large test suites in agentic workflows) - 2026-09-16
- **TRNSKILRW** - Transcription Skill Rewrite (complete rewrite of transcribe.md workflow and llm-transcription skill for two output types: markdown transcription and IPPS knowledge bundles) - 2026-09-16
- **MDRSRCH** - Markdown Deep Research (standardized markdown format, syntax extensions, dialects, parsers/libraries for creating and parsing markdown) - 2026-09-16
- **CLAUDEIPPS** - Claude Code IPPS Release and Skill-Based Prompt System Migration (IPPS release for latest Claude Code; workflow-to-skill migration per SKLWRKFL-IN01 Option F) - 2026-09-21
- **MDRENDER** - Markdown Rendering (render.md workflow, renderings skill, render.py for Markdown to HTML/PDF in Python; supersedes MDPDF research) - 2026-09-28
- **TERMROBUSTNESS** - Terminal Robustness Skill (placement, structure, and linkage of terminal-robustness skill with agent variants in IPPS) - 2026-09-29
- **AGENTTERMINAL** - Agent Terminal Robustness system (ownership and interplay of rules, terminal-robustness skill, supervised runner, Robustness/Fails/Findings cards, and prompt-writing files) - 2026-11-11
- **DRSYNART** - Deep Research Synthesis to Article (post-research pipeline: data scanning, pattern detection, hypothesis development, article/report writing with storytelling) - 2026-10-19
- **MDLBHVPRM** - Model Behavioral Parameters (eagerness and instruction-following benchmarks for LLM model registry population) - 2026-10-19
- **MDLRGUP** - Model Registry Update (permanent session `!ModelRegistryUpdate`: provider data extraction, canonical model JSONs, MODEL_INVENTORY.md; parent topic for nested T##_ subtopics such as MDLBHVPRM, MDLINVNTRY) - 2026-08-30
- **LLMCAPCLS** - LLM Capability Classes (time-stable year-letter labels YY-L for workload factor sizing in MODEL_INVENTORY.md) - 2026-10-28
- **MUSICPROMO** - Music Promotion Guide (German Ratgeber on placing and promoting melodic house tracks with labels, playlists, DJ pools, promoters; first live run of the DRSYNART three-layer pipeline) - 2026-10-28
- **LLMTOOLS** - LLM Tools Skill (unification of llm-computer-use, llm-evaluation, llm-transcription into one `llm-tools` skill with single-source model data: call-llm.py, model JSONs, MODEL_INVENTORY.md) - 2026-10-29
- **AIMEDIAPROD** - AI Media Production (API-driven, AI-assisted video and podcast production pipeline: recording review via transcription, asset generation, automated cutting and rendering, podcast post-production; parent topic for nested subtopic MEDIAAUTO) - 2026-10-29
- **SEOFIRST** - SEO-First Skill (deep research and guides for demand-first ideation, SEO/GEO/agent discoverability optimization across all media, audit ranking, campaigns, metadata; upgrade of `seo-tools` skill; parent topic for nested subtopic SEOGUIDE) - 2026-11-03
- **AGENSYNTAX** - AGEN Syntax (generic verb-object-modifier prompt syntax extending AGEN; workflow prompt signatures; workflow count reduction) - 2026-11-03
- **AGNTFOLDERS** - Agent Folders (inventory and standardization of the subfolders the agent creates automatically: names, purpose, version-control default, lifecycle) - 2026-11-09
- **SOCASCONTEXT** - SOCAS Context Awareness (inventory of SOCAS application scenarios, clustering of rules into GENERAL + 3 field categories, context-aware applicability in SOCAS_RULES.md and the SOCAS prompt) - 2026-11-10
- **PRMTHANGFIX** - Prompt Sequence Hang Prevention (root causes of hanging terminal commands in prompt sequences, FAILS card, runtime expectation checks) - 2026-11-11
- **SLASHCMDS** - Slash Command Keywords (built-in `/[command]` keywords of 13 chatbots and coding agents; joint reserved keyword list plus per-agent lists; INFO `SLASHCMDS-IN01`) - 2026-11-17
- **PDFTOOLS** - PDF Tools Skill (command line PDF tools Poppler, QPDF, Ghostscript, 7-Zip and the skill scripts; test suite and verified usage examples in `skills/pdf-tools/`) - 2026-11-19
- **WFREASONING** - Workflow Reasoning Effort (incidental reasoning load of IPPS workflows, text-based reasoning score with script threshold, deterministic executable workflow design) - 2026-11-24
- **ABTSTORY** - And-But-Therefore Story Spine writing technique (narrative friction and resolution structure) - 2026-11-02
- **AIDA** - Attention-Interest-Desire-Action writing technique (direct-response conversion structure) - 2026-11-02
- **AW** - AI Writing Rules (anti-AI artifact suppression and detection rules for publishing document types: articles, reports, ebooks) - 2026-11-08
- **ANA** - Analysis Orchestration rules (/analyze tier selection, devil's advocate, review points) - 2026-11-02
- **ART** - Article Document Type rules (features, essays, blogs; lead, nut graf, alternating evidence, release check) - 2026-11-02
- **DIATAXIS** - Diataxis Documentation writing technique (tutorials, how-tos, reference, explanation) - 2026-11-02
- **EBK** - Ebook Document Type rules (pedagogy, chapter architecture, running memory, book release check) - 2026-11-02
- **HYP** - Hypothesis Generation rules (competing alternatives, rivals, falsifiers, crucial test plans) - 2026-11-02
- **IMINTO** - Inverted Minto writing technique (news-style conclusion first, supporting pyramid) - 2026-11-02
- **IMRAD** - Introduction-Methods-Results-And-Discussion writing technique (empirical research report structure) - 2026-11-02
- **KABOB** - Wall Street Journal Kabob feature story writing technique (anecdotal lead, nut graf, meat, circular ending) - 2026-11-02
- **PAS** - Problem-Agitation-Solution writing technique (pain-point conversion structure) - 2026-11-02
- **PTD** - Pattern Detection rules (qualitative coding pass, theme maps, contradiction registers, gaps) - 2026-11-02
- **RPT** - Report Document Type rules (consulting, research, institutional reports; action titles, exhibits, release check) - 2026-11-02
- **STA** - Show-Tell-Apply writing technique (concrete demonstration, conceptual principles, guided application) - 2026-11-02
- **VAL** - Validation and Evidence Weighting rules (GRADE certainty, Toulmin warrants, ACH audit trail, disconfirmation, 0-8 ranking) - 2026-11-02
- **ABT-STORY-SPINE** - (renamed to ABTSTORY per DRSYNART-DD-20)
- **DIATAXIS-DOCUMENTATION** - (renamed to DIATAXIS per DRSYNART-DD-20)
- **IMRAD-RESEARCH-REPORT** - (renamed to IMRAD per DRSYNART-DD-20)
- **INVERTED-PYRAMID** - (renamed to IMINTO per DRSYNART-DD-20)
- **KABOB-FEATURE-STORY** - (renamed to KABOB per DRSYNART-DD-20)
- **PAS-AIDA-CONVERSION** - (renamed and split into PAS and AIDA per DRSYNART-DD-20)
- **SCQA-PYRAMID** - (renamed to MINTO per DRSYNART-DD-20)
- **SHOW-TELL-APPLY** - (renamed to STA per DRSYNART-DD-20)

