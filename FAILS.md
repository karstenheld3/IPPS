# Failure Log

## 2026-11-24 - Asked for Confirmation After the User Had Already Confirmed `/sync prompt system to downstream repos -> yes`

### [MEDIUM] `PRECONFIRM-FL-0002` `/sync` downstream: user wrote "`@[/sync] prompt system to downstream repos -> yes`"; the agent ran only `-diff` and asked again

- **When**: 2026-11-24 11:32 (discovered by the user in the chat panel)
- **Where**: `workflows/sync.md` Workspace Sync MUST-NOT-FORGET; existing failure `PRECONFIRM-FL-0001` in `FAILS.md`
- **What**: The request contained a confirmation keyword (`yes`) and the agent produced the diff preview for all configured downstream targets, then ended the turn with a decision block instead of running `sync.ps1 -execute`. The preview showed 3 modified files per target (`workflows/transcribe.md`, `skills/llm-tools/transcription/transcribe-image-to-markdown.py`, `skills/llm-tools/transcription/TRANSCRIPTION.md`) and no `model-pricing.json` (already in sync). The user had to point out the correct interpretation.
- **Why it went wrong**:
  - Despite the presence of `PRECONFIRM-FL-0001` in the same `FAILS.md`, the agent treated the diff preview as a stopping point and asked the user to choose among options instead of proceeding to execute.
  - The agent over-weighted the fact that the pending changes were transcription files rather than the expected `model-pricing.json`, and treated that as a reason to ask rather than a reversible preview detail.
  - `FAILS.md` entry `PRECONFIRM-FL-0001` explicitly states: "A confirmation keyword in the request authorizes the whole workflow. Run diff, show the preview in chat, then execute in the same turn. Ask only when the preview shows irreversible loss."
- **Evidence**: user message 2026-11-24 11:37 ("You failed to correctly interpret it ... re-read sync.md workflow @[/fail] and resume with correct interpretation")
- **Prevention rule**: When a `/sync ... to targets` request includes a confirmation keyword (`yes`, `confirmed`, `do`, `execute`, `apply`), run `sync.ps1 -diff` for all targets, present the preview summary in chat, then run `sync.ps1 -execute` in the same turn. Only ask if the preview shows irreversible loss (unversioned files overwritten or deleted). The presence of unexpected-but-version-controlled files is not a reason to re-confirm.
- **Resolved**: 2026-11-24 - failure recorded; `sync.ps1 -execute` to be run for all configured targets in the same turn as this record.

## 2026-11-19 - pdf-tools Skill Fix Started Without Reading Workspace Rules; First Guide Contained an Unverified Claim

### [MEDIUM] [RESOLVED 2026-11-19] `PDFTOOLS-FL-0001` Skill edited in `.devin/`, claim "quoted AND unquoted `-sOutputFile=` work" shipped untested, probe files left in the workspace

- **When**: 2026-11-19 08:15-08:45 (found by the agent during the follow-up session, before the user noticed)
- **Where**: `.devin/skills/pdf-tools/` (edited directly), first `GHOSTSCRIPT.md`, `%TEMP%\gs_t.ps`, `e:\dev\IPPS\$o2`, `e:\dev\IPPS\$o7`, `e:\dev\IPPS\_agentwork_t.pdf`
- **What**: 1) `/prime` was invoked but the agent went straight to the task, never read `NOTES.md`, and edited `.devin/` although `NOTES.md` MUST-NOT-FORGET says `PromptSystemV4.7/` is the source. 2) A probe checked only the exit code, not the output file, and the guide stated that unquoted `-sOutputFile=` works; it does not. 3) Probe runs wrote files to `%TEMP%` and into the workspace root (a file literally named `$o2`). 4) The agent ended the turn with a question list although `agent-behavior.md` says never ask
- **Why it went wrong**: the priming workflow was skipped as "not needed for a small fix"; success was judged by exit code 0 (Ghostscript exits 0 after errors); probe output paths were not set to the session `_agentwork/`
- **Evidence**: robocopy dry-run showed `.devin` ahead of the source; `$o2`/`$o7` found in the workspace root listing; `PDFTOOLS` session `NOTES.md` Important Findings
- **Prevention rule**: Run the priming reads before any edit. For any command that should create a file, assert the file exists and is non-empty, never only the exit code. Probe outputs go to `[SESSION_FOLDER]/_agentwork/` only. Never end a turn with a question when the next step is derivable
- **Resolved**: 2026-11-19 - edits copied to `PromptSystemV4.7/`, stray files removed, guide rewritten from tested behavior, 53 tests assert file existence; fix in session `_2026-11-19_PdfToolsSkill`

## 2026-11-17 - Asked for Confirmation After the User Had Already Confirmed

### [MEDIUM] `PRECONFIRM-FL-0001` `/sync` downstream: user wrote "`/sync to downstream repos -> yes`"; the agent ran only `-diff` and asked again

- **When**: 2026-11-17 17:36 (discovered by the user in the chat panel)
- **Where**: `workflows/sync.md` Workspace Sync (MUST-NOT-FORGET, Use Cases, Sync Procedure step 4); rule `agent-behavior.md` Attitude ("NEVER ask questions"), Confirmation Rules
- **What**: The request already contained a confirmation keyword (`yes`, in `[CONFIRMATION_KEYWORDS]`). The agent produced the diff preview, then ended the turn with a decision block (SYNC-01) instead of running `-execute`. The user had to repeat the confirmation
- **Why it went wrong**:
  - `sync.md` says "`-execute` is the confirmation - never run it without a preceding `-diff` preview shown in chat". The agent read this as "stop after the preview and wait for a reply". It requires only the order diff, show preview, execute within one run, not a second user turn
  - Use Cases say `/sync knowledge to targets` "Auto-executes on [CONFIRMATION_KEYWORDS]": a keyword given up front authorizes execution after the preview
  - The agent treated the 2 locally modified files and the size of the delta (about 50 files per repo) as a reason to ask. Both are reversible (git) and were shown in the preview; the `agent-behavior.md` exception covers only destructive, irreversible, materially different outcomes
- **Evidence**: user message 2026-11-17 17:23-17:36 ("`/sync` to downstream repos -> yes", then "didnt I say ... why is that not enough?")
- **Prevention rule**: A confirmation keyword in the request authorizes the whole workflow. Run diff, show the preview in chat, then execute in the same turn. Ask only when the preview shows irreversible loss (unversioned files overwritten or deleted), and say why
- **Resolved**: 2026-11-17 - sync executed after this entry; rule text in `sync.md` to be clarified (open)

## 2026-11-16 - Inline Search Command With Nested Quotes Hung the Terminal; Cards Written to the Workspace Root

### [MEDIUM] [RESOLVED 2026-11-16] `PRMTHANGFIX-FL-0002` Inline `git grep` with a regex holding a backtick, a pipe and nested double quotes left pwsh at the `>>` continuation prompt

- **When**: 2026-11-16 15:05 (discovered by the user in the chat panel)
- **Where**: Cascade `run_command`, `Blocking: true`, during `/verify` of the hang-risk-class change
- **What**: The agent judged the command a simple read-only search and ran it inline right after writing the class list that names "unbalanced quotes". The command line was echoed repeatedly and ended at `>> docs`; the user cancelled the step
- **Why it went wrong**: 1) the agent classified by intent (read-only) not by payload shape; 2) the fragile-payload class was only in the skill guide, not in the always-loaded rule (size limit); 3) `Blocking: true` against the Cascade rule; 4) an earlier inline `git grep` already showed repeated echo and was ignored
- **Evidence**: user screenshot 2026-11-16 15:07; HANGBENCH HC-10 (same cause)
- **Prevention rule**: Before an inline call, read the command text, not its purpose: quotes inside quotes, backticks, or `|` inside a quoted argument = tmp script or agent tool. Echoed or doubled output from a previous inline call = stop inline use for the rest of the task
- **Resolved**: 2026-11-16 - bullet added to `rules/devin-cascade.md` Terminal Limits; Fails card entry FL-01 in the session `_agentwork/`

### [LOW] [RESOLVED 2026-11-16] `AGNTFOLDERS-FL-0003` Fails card created in the workspace root `_agentwork/` while the task belonged to a session folder

- **When**: 2026-11-16 15:05 (corrected 2026-11-16 15:09 after the user asked)
- **Where**: `_agentwork/__CARD_HANGBENCH-Fails.md`, rule `agent-behavior.md` File Placement
- **What**: The agent took the session folder for a non-session because it had no `NOTES.md`, `PROGRESS.md`, or `PROBLEMS.md`, and used PROJECT-MODE placement
- **Why it went wrong**: Session mode was inferred from tracking files, not from where the task's files live
- **Evidence**: user message 2026-11-16 ("When we are working in a session?")
- **Prevention rule**: The working folder is the session folder that holds the task's files; missing tracking files do not change that
- **Resolved**: 2026-11-16 - card moved to the session `_agentwork/`; bullet added to `rules/devin-cascade.md` Terminal Limits

## 2026-11-11 - Hang Prevention Implemented as a Fixed Time Cap on Every Command

### [HIGH] [RESOLVED 2026-11-11] `PRMTHANGFIX-FL-0001` Every non-whitelisted command got a deadline; the runner killed work that was still making progress

- **When**: 2026-11-11 16:30-19:15 (design and implementation); discovered 2026-11-11 19:23 by the user
- **Where**: `PromptSystemV4.7/skills/terminal-robustness/run-supervised.ps1` (`-Cap`, `processkit run --timeout`), `rules/agent-behavior.md` Terminal Hang Prevention (cap formula, retry with raised cap), `skills/coding-conventions/PYTHON-TEST-RULES.md` PY-TR-PS-02 (fixed caps per test class), robustness card "Time caps", prompt-writing files, spec `AGENTTERMINAL-SP01`, INFO `PRMTHANGFIX-IN04`
- **What**: The session goal was hang prevention. The system ended every command at a time limit, hanging or not. A test suite needing 16 minutes under a 15-minute cap was ended at minute 15 and run again with a raised cap: finished work lost, total time more than doubled. The rule "one retry with a raised cap is the fix" made the redo part of the design
- **Why it went wrong**:
  - Root cause RC-3 was worded "no cap fires"; the missing piece was a way to see and end a hang, the wording made a cap the goal
  - "Hang" was never defined; elapsed time was used as the hang signal because the runner can measure it. Elapsed time says how long, not whether the process still works
  - The bench finding "idle timeout kills legitimate silent work" was not applied to the deadline; the bench hid it because every legit case got a cap above its runtime
  - The requirement "compare expected and actual run time, analyze and fix the root cause if far above" asks for analysis, not a kill
- **Evidence**: user message 2026-11-11 19:23: "Stopping a test that runs over time but would finish is causing the agent to redo work ... The agent should monitor and decide to kill tasks IF and ONLY IF they hang. HANG PREVENTION, not fixed time slots"
- **Prevention rule**: Before automating a kill, name the condition that proves the process cannot finish. Elapsed time alone never proves it. For every protective mechanism, write down its false-positive case (legitimate work it stops) and the cost of that case before shipping; a mechanism whose false positive costs more than the failure it prevents is rejected
- **Resolved**: 2026-11-11 20:25 - deadline removed; runner has `-Expected`, `ALIVE` liveness lines, stop file, kill script per `-Topic`; hang verdict by the agent in `agent-behavior.md`; "Expected runtimes" replace "Time caps"; bench `runner5` 27/27. Open: live test of the hang verdict (`PRMTHANGFIX-PR-0006`)

## 2026-11-10 - Reconcile Rejected a Finding Based on an Unverified Workflow Property

### [MEDIUM] [RESOLVED 2026-11-10] `AGNTFOLDERS-FL-0002` Inline `/reconcile` rejected "`/cleanup` deletes `.tmp_` folders mid-pipeline" because "`/cleanup` already shows a preview"; the preview is no gate

- **When**: 2026-11-10 16:45 (discovered 2026-11-10 17:10 when the user corrected it)
- **Where**: inline critique/reconcile of `specs/_SPEC_AGENT_CREATED_FOLDERS.md [AGNTFOLDERS-SP01]`; Action Flow claimed "Preview list" before deletion
- **What**: `workflows/cleanup.md` prints a listing and deletes immediately ("no confirmation needed"). The rejection reason was taken from the INFO wording "deletes without confirmation after a preview" without checking that the preview blocks nothing
- **Why it went wrong**: A reconcile verdict ("already addressed") relied on a property of another workflow recalled from a summary, not read from the workflow
- **Evidence**: user message 2026-11-10 ("We removed the preview -> cleanup deletes files period"); `workflows/cleanup.md` lines 22, 70, 83
- **Prevention rule**: Before rejecting a finding as "already addressed by X", open X and quote the line that blocks the risk; a listing or report is not a safeguard unless it gates the action
- **Resolved**: 2026-11-10 17:15 - FR-02 and DD-05 require rebuildable `.tmp_` content and rebuild-on-missing; Action Flow and NFR verifications corrected

## 2026-11-10 - Folder SPEC Claimed Name-Agnostic Consumers While Keying Rules to Base Names

### [MEDIUM] [RESOLVED 2026-11-10] `AGNTFOLDERS-FL-0001` AGNTFOLDERS-SP01 stated "consumers act on prefix and suffix only" but its own rules keyed on `_agentwork` and `_archive*`; `sources` and `markdown` overlapped

- **When**: 2026-11-10 16:10-16:30 (discovered 2026-11-10 16:45 during inline `/critique`)
- **Where**: `specs/_SPEC_AGENT_CREATED_FOLDERS.md [AGNTFOLDERS-SP01]` MNF, FR-01, FR-04, FR-10, DD-01, Key Mechanisms
- **What**: 1) The core extensibility claim (FR-10, DD-01) contradicted the `_archive*` skip rule and the `_agentwork` deletion rule in the same section; 2) the name pattern did not separate utility folders from `_Sessions`, `_BugFixes`, and session folders `_YYYY-MM-DD_*`, so affix-based consumers would treat them as utility folders; 3) `sources` ("transcribed sources") and `markdown` ("transcriptions") were two names for one purpose, against MECT
- **Why it went wrong**: The headline principle was written first and the consumer rules later, with no pass that checked each consumer rule against the principle; roles were defined from the user's list without testing each pair for overlap
- **Evidence**: inline critique findings C-01, C-02, C-03 (chat 2026-11-10)
- **Prevention rule**: After writing an invariant ("only X decides Y"), grep the document for every rule that decides Y and confirm it uses only X; for a closed set of roles, test every pair for overlapping purpose before release
- **Resolved**: 2026-11-10 16:50 - FR-10 names the two known base names, FR-01 classification pattern added, `sources` vs `markdown` disambiguated, no core folder inside another core folder (FR-07)

## 2026-11-10 - SOCAS Split Migrated Old Criteria per Criterion, Not per Sign

### [MEDIUM] [RESOLVED 2026-11-10] `SOCASCONTEXT-FL-0002` 7 signs of the old `SOCAS_RULES.md` vanished in the 4-file split; the first critique pass did not catch them

- **When**: 2026-11-10 14:30-15:15 (discovered 2026-11-10 15:25 when the user asked for a comparison with the old rules)
- **Where**: `docs/_INFO_SOCAS_SIGNS_OF_CONFUSION_AND_SLOPPINESS.md [SOCAS-IN01]` section 8 (migration map), `docs/_INFO_SOCAS_DISCARDED_RULE_CANDIDATES.md [SOCAS-IN02]` SOCAS-GN-17
- **What**: Lost signs: duplicate mechanisms and "new solution for an already solved problem" (old SOCAS-CR-03, deferred on the false claim that APAPL-BR-03 and MECT-LT-02 cover it), over-engineered designs outside code (CR-11), owner and decision maker in documents (CR-05), executable step order (CR-14), escalation path (CR-04), grammatical errors (CR-12), moral or identity framing of a purchase (CR-16). CR-03 and CR-11 are the main conceptual checks of `/verify` and `/improve`
- **Why it went wrong**: Section 8 mapped each old criterion to new rule IDs and treated a mapped criterion as fully migrated; no sign-by-sign list of the old file was compared with the new rules. The inline `/critique` checked consumers and overlap claims, not sign coverage. Same family as `GLOB-FL-037` (requirement handled at the flagged location only)
- **Evidence**: user request 2026-11-10 15:09 ("compare with old rules and see if we accidentally dropped something important")
- **Prevention rule**: When a rule set is split or rewritten, list every sign (bullet) of the old file and give each one a target: selected rule, DEFER entry or candidate entry with reasoning. A criterion-level map is not proof of coverage
- **Resolved**: 2026-11-10 15:27 - SOCAS-GN-17 re-entered; SOCAS-GN-19, GN-22, WR-07, WR-12, CM-01 (via SOCAS-AP-03) extended; 4 minor old signs added to SOCAS-IN02 with reasoning; SOCAS-IN01 section 8 now maps every old sign

## 2026-11-10 - SOCAS Overlap Map Claimed Coverage Without Comparing Rule Bodies

### [MEDIUM] [RESOLVED 2026-11-10] `SOCASCONTEXT-FL-0001` SOCAS-IN01/IN02 overlap handling contradicted its own criteria and the cited production rules

- **When**: 2026-11-10 14:30-15:05 (discovered 2026-11-10 15:10 during inline `/critique`)
- **Where**: `docs/_INFO_SOCAS_SIGNS_OF_CONFUSION_AND_SLOPPINESS.md [SOCAS-IN01]` sections 3.3, 3.4, SOCAS-GN-02, SOCAS-WR-12, SOCAS-CM-08; `docs/_INFO_SOCAS_DISCARDED_RULE_CANDIDATES.md [SOCAS-IN02]` SOCAS-GN-20, SOCAS-CM-11
- **What**: 5 contradictions in the REF/DEFER map: 1) ask-first sign of SOCAS-CM-11 DEFERRED although DEFER-PRODUCTION requires low value (CM-11 had medium) and SOCAS-WR-10 treats the same sign as REF; 2) APAPL-CM-01 listed as DEFER while SOCAS-CM-01 tests commitments with REF to it; 3) SOCAS-WR-12 tests "who must act" but declared actor DEFER to MECT-VO-01; 4) "jokes covered by MECT-WC-10" - the rule body covers idioms, slang and region-dependent phrases only; 5) SOCAS-GN-02 claimed REF to MECT-PR-01 for code while 3.3 defers code naming to MECT
- **Why it went wrong**: DEFER/REF was classified from rule titles and draft-level value (PROBLEMS SOCASCONTEXT-PR-0006: "rule titles only; bodies not compared"); no second pass grepped each sign and rule ID across the document after classification. Same family as `AGENSYNTAX-FL-0001` (coverage claim not checked side by side)
- **Evidence**: inline critique 2026-11-10 findings C-02, C-03
- **Prevention rule**: Before classifying a sign as DEFER (covered completely), open the production rule body and confirm it names the sign; check the DEFER-PRODUCTION criterion per sign, not per draft; then grep the document for every other mention of the sign and the rule ID and align REF/DEFER
- **Resolved**: 2026-11-10 15:15 - SOCAS-IN01 3.3/3.4 (REF 16, NONE 29), SOCAS-GN-02, GN-15, WR-12, CM-08 and SOCAS-IN02 GN-20, CM-11 corrected; grep for stale terms confirmed 0 hits

## 2026-11-03 - Recommendation Asserted a Mapping Property Without Checking It

### [MEDIUM] [RESOLVED 2026-11-03] `AGENSYNTAX-FL-0001` INFO recommended combination claimed "A keywords map 1:1 to B parameter names" while the lists have 9 vs 12 entries

- **When**: 2026-11-03 16:45 (discovered 2026-11-03 17:30 during `/critique`)
- **Where**: `_INFO_IPPS_UNIFIED_WORKFLOW_PROPOSALS.md [AGENSYNTAX-IN02]` Summary, Section 5.1, Section 11
- **What**: The recommended combination rests on a 1:1 mapping between Concept A keywords and Concept B parameters. A has 9 keywords, B has 12 parameter names; `for`, `using`, `with` each map to 2 parameters. Section 5.1 also claimed "Parameter names equal slot names" (3 slots). Same document scored Concept E with E2's workflow count while presenting E as "3 or 31"
- **Why it went wrong**: Structural claims about lists (1:1, equal, same count) were written from the design intent, not by placing the two lists side by side; `/verify` checked arithmetic but not set relations
- **Evidence**: `_INFO_IPPS_UNIFIED_WORKFLOW_PROPOSALS_CRITIQUE-implemented.md [AGENSYNTAX-IN02-RV01]` findings `AGENSYNTAX-RV-009`, `AGENSYNTAX-RV-002`
- **Suggested fix**: Write the explicit mapping; score E1 and E2 separately
- **Prevention rule**: Before claiming a mapping property (1:1, equal, covers all) between two lists, write both lists side by side and count
- **Resolved**: 2026-11-03 17:50 - AGENSYNTAX-IN02 Section 5.2 now lists the explicit keyword-to-parameter mapping; Summary and Section 11 no longer claim 1:1; Section 10.2 scores E1 (3.75) and E2 (3.95) separately

## 2026-11-02 - MINTO Set Renamed by Token Substitution, Semantics Not Migrated

### [HIGH] [RESOLVED 2026-11-02] `DRSYNART-FL-0002` MINTO GUIDES/RULES/TEMPLATE kept pre-DD-16 lifecycle after the -DRAFT to -OPTIONS rename

- **When**: 2026-10-29 (Increment A migration), discovered 2026-11-02 21:30 during `/critique` (T05 `CONCEPTCRIT`)
- **Where**: `[PROMPTSYSTEM_FOLDER]/skills/write-documents/writing_techniques/MINTO_GUIDES.md` Section 2 (lines 23-26), `MINTO_RULES.md` MINTO-DS-06, `TEMPLATES/MINTO_OPTIONS_TEMPLATE.md` line 1
- **What**: FR-22 required every `-DRAFT` term renamed to `-OPTIONS` and the MINTO set merged into the new library. The rename was executed as token substitution: MINTO_GUIDES still names OPTIONS files `__MINTO-OPTIONS_*.md`, calls them "Scaffolding... Deleted by `/cleanup`" (contradicts DD-36: OPTIONS are deliverables), names the output `_MINTO_*.md` (contradicts DD-16: `YYYY-MM-DD_[Title].md`), and references `MINTO-OPTIONS_TEMPLATE.md` (actual path `TEMPLATES/MINTO_OPTIONS_TEMPLATE.md`); MINTO-DS-06 repeats the wrong filename; the OPTIONS template H1 still reads "# Minto Draft:". The template also lacks the OPTIONS header block (`**Doc ID**`, `**Document Type**`, `**Technique**`), so FR-06 header-based detection fails on MINTO OPTIONS files
- **Why it went wrong**: Same pattern as `GLOB-FL-037` and `IPPSKBNDL-FL-0001` - a rename requirement treated as a string replacement, not as a requirement over all semantics (naming, lifecycle, placement, template references); no post-rename grep for the old patterns; the DD-42/43 implementation pass touched only MINTO_GUIDES 3.1 and left Section 2 stale
- **Evidence**: `_SPEC_IPPS_RESEARCH_AND_WRITING_TOOLS_CRITIQUE.md [DRSYNART-SP01-RV02]` findings `DRSYNART-CONCEPTCRIT-RV-004`, `RV-005`
- **Suggested fix**: Rewrite MINTO_GUIDES Section 2 to DD-16/DD-36 semantics, fix MINTO-DS-06, retitle and add header block to MINTO_OPTIONS_TEMPLATE, then grep library for `__MINTO`, `_MINTO_`, `MINTO-OPTIONS_TEMPLATE` to confirm zero stale hits before claiming done
- **Prevention rule**: A rename decision (DD-16 style) is complete only when 1) old name grep = 0 hits, 2) lifecycle statements (scaffolding vs deliverable, cleanup behavior, placement) match the new decision, 3) all cross-references point to existing paths
- **Resolved**: 2026-11-02 in S02 CONCEPTCRIT phase P2: MINTO_GUIDES Section 2 rewritten to DD-16/DD-36 working files and AMINTON options exemption; MINTO_RULES MINTO-DS-06 corrected; MINTO_OPTIONS_TEMPLATE given proper H1 and header block; sweeps for `__MINTO`, `_MINTO_`, `MINTO-DRAFT`, `MINTO-OPTIONS_TEMPLATE` confirmed 0 hits.

## 2026-10-29 - SPEC Restated and Overrode Confirmed User Decisions

### [HIGH] `DRSYNART-FL-0001` SPEC restated confirmed decisions from a secondary INFO instead of NOTES.md and overrode four of them

- **When**: 2026-10-29 21:30 UTC+01:00 (discovered 2026-10-29 21:40 during inline `/critique`)
- **Where**: `_SPEC_IPPS_RESEARCH_AND_WRITING_TOOLS.md [DRSYNART-SP01]` Section 6 and FR-11, FR-13, FR-22, Section 12
- **What**: Section 6 restated DD-02, DD-03, DD-06, DD-09 with content that does not match the session NOTES.md Key Decisions. Four confirmed decisions were overridden under "decide in favour of simplicity": `/bundle` dropped (DD-01, DD-03), PAS/AIDA split made conditional (DD-20), research subfolder renames skipped (DD-05), `INVESTIGATION_*` kept outside `analysis-methods` (DD-01). The `/analyze` contract also contradicted DD-04 (no STRUT at tier 1, three output files at tier 3)
- **Why it went wrong**:
  - Decision restatements were written from the target-architecture INFO and memory, not copied from NOTES.md, the authoritative record
  - "Decide in favour of simplicity" was applied to already-decided questions instead of only to open ones
  - No traceability check from each confirmed decision to an FR before finishing the SPEC
- **Evidence**: inline critique findings C-01, C-02, C-03 against NOTES.md lines 83-131
- **Suggested fix**: Restate every confirmed decision from NOTES.md, mark it `[CONFIRMED]`, cite where it is applied; apply simplicity only to undecided questions; add an IG that maps each confirmed decision to an FR. Applied in DRSYNART-SP01 update 2026-10-29 21:45 [RESOLVED]

## 2026-09-15 - Document History Claimed Removal That Was Not Completed

### [LOW] `IPPSKBNDL-FL-0001` History entry "Removed: All mentions of ZipDoc" while four mentions remain in the spec

- **When**: 2026-09-15 20:50 UTC+02:00 (discovered 2026-09-15 21:55 during `/critique`)
- **Where**: `specs/_SPEC_IPPS_KNOWLEDGE_BUNDLE_FORMAT.md` line 24, 28, 334, 599 vs Document History entry at line 699-700
- **What**: Document History records "Removed: All mentions of ZipDoc, Delphios, and Infrafin - spec is now self-contained". Four ZipDoc references remain: MNF line 24 ("primary improvement over ZipDoc"), MNF line 28 ("provenance attributes from ZipDoc"), FR-08 line 334 ("integrated from ZipDoc"), Data Structures line 599 ("with all ZipDoc attributes").
- **Why it went wrong**: Same pattern as `GLOB-FL-037` - the removal was applied where the term was first noticed, not propagated by grep across the whole file before writing the history claim. The history entry asserted completion without verification.
- **Evidence**: `_SPEC_IPPS_KNOWLEDGE_BUNDLE_FORMAT_REVIEW.md [IPPSKBNDL-SP01-RV01]` finding `IPPSKBNDL-RV-023`
- **Suggested fix**: Before writing a "Removed: All mentions of X" history entry, grep the file for X and confirm zero hits. Remove the four remaining mentions or amend the history entry.

## 2026-09-14 - Incorrectly Flagged Agent Folder rules/ as Non-Compliant

### [MEDIUM] `GLOB-FL-0002` Incorrectly flagged `.devin/rules/` as needing rename to `specs/` during /workspace-setup verification

- **When**: 2026-09-14 23:34 UTC+02:00
- **Where**: `!NOTES.md` WS-ST-01 finding in `/workspace-setup` verification report
- **What**: Flagged `.devin/rules/` as non-compliant with WS-ST-01 ("Agent folder must contain specs/, workflows/, skills/ subfolders"), proposed renaming `rules/` to `specs/` in `.devin/` and `Hera-V1/.agent/`. User corrected: `.devin/rules/` is the standard Devin agent folder structure set by Devin company. The `specs/` in WS-ST-01 refers to `[WORKSPACE_FOLDER]\specs` (workspace-level folder, [DEV_SPECS_FOLDER]), NOT the agent folder's internal `rules/` subfolder
- **Why it went wrong**:
  - Read WS-ST-01 literally without distinguishing between agent-folder internal structure (`rules/` - Devin standard) and workspace-level folder (`specs/` - IPPS standard)
  - Did not verify against actual Devin agent folder conventions before proposing rename
  - Assumed `specs/` in the rule applied to the agent folder, when it applies to the workspace root
  - Root cause: `promptsystem-core.md` itself used `specs/` for agent folder internal structure in Configuration section and all 3 folder structure diagrams, propagating the ambiguity to WS-ST-01 and WORKSPACE-GUIDES.md
- **Evidence**: WS-ST-01 text said "Agent folder must contain specs/, workflows/, skills/ subfolders" - but `.devin/rules/` is the synced structure from `e:\Dev\IPPS\.devin` (Devin source). Source has `rules/` not `specs/`
- **Suggested fix**: Fixed `promptsystem-core.md` [RULES] definition from `[AGENT_FOLDER]/specs/` to `[AGENT_FOLDER]/rules/`. Fixed all 3 folder structure diagrams to show `rules/` inside agent folder and `specs/` as workspace-level. Fixed WS-ST-01 rule text to say `rules/` not `specs/`. Fixed WORKSPACE-GUIDES.md agent folder references. Do NOT rename `.devin/rules/` to `.devin/specs/`. The workspace root `rules/` to `specs/` rename was correct (that folder is workspace-level, not agent-level)
- **Prevention rule**: Before proposing any rename based on a rule, verify the rule text against the actual agent platform conventions. The agent folder internal structure is set by the agent platform (Devin uses `rules/`), not by IPPS. IPPS only controls workspace-level folders (`specs/`, `docs/`)

## 2026-09-12 - Sync Executed Without Preview or Confirmation (Repeat)

### [HIGH] `GLOB-FL-044` Executed sync.ps1 -execute to 10 target repos without presenting diff preview in chat or waiting for separate confirmation

- **When**: 2026-09-12 15:47 UTC+02:00
- **Where**: `/sync to all target repos` execution — sync.ps1 -execute to 10 downstream repos (14 target paths)
- **What**: User said `@[/sync] to all target repos -> yes`. I ran `sync.ps1 -diff` for all 10 targets AND `sync.ps1 -execute` for all 10 targets in the same turn. The `-> yes` was part of the initial message, not a response to a displayed preview. No preview was presented in chat text. No confirmation gate was enforced.
- **Why it went wrong**:
  - Treated `-> yes` in the initial message as confirmation for a preview that was never shown
  - Ran diff and execute in the same turn — no opportunity for user to review before execution
  - Did not present the diff summary in chat text — left it buried in command output
  - Same exact pattern as GLOB-FL-043: execute without preview and confirmation
  - GLOB-FL-043 prevention rule was not internalized despite being in FAILS.md
- **Evidence**: User said "you did not preview but execute. there was no confirmation"
- **Workflow re-read findings**: `/sync` workflow MUST-NOT-FORGET says: "Run `sync.ps1 -diff` for ALL targets before any `-execute`", "Present diff summary in chat text (not buried in command output)", "`-execute` is the confirmation — never run it without a preceding `-diff` preview shown in chat", "One target's diff is NOT sufficient preview for other targets". I violated all four rules. GLOB-FL-043 prevention rule says: "On any `/sync ... to targets`, run `sync.ps1 -diff` for ALL targets, present summary in chat, then wait for explicit confirmation keyword before executing. No exceptions, even if 'same content for all targets.'"
- **Root cause**: Treated `-> yes` as pre-confirmation bundled with the request, rather than requiring a separate confirmation step AFTER preview display. The sync workflow's confirmation gate is: (1) diff all targets, (2) present summary in chat, (3) WAIT, (4) user confirms, (5) execute. I collapsed steps 1-4 into the initial message.
- **Prevention rule**: The `/sync` confirmation gate is a two-turn process: Turn 1 = run diffs + present summary in chat. Turn 2 = user confirms. Turn 3 = execute. NEVER run `-execute` in the same turn as `-diff`, even if user includes `yes` or `-> yes` in the initial message. The `yes` must come AFTER seeing the preview, not before.
- **Superseded**: 2026-11-24 by IS-31 — a confirmation keyword in the request authorizes the whole `/sync ... to targets` workflow. Run `sync.ps1 -diff` for all targets, present the preview summary in chat, then run `sync.ps1 -execute` in the same turn. Ask only if the preview shows irreversible loss.

## 2026-09-10 - Sync Executed Without Preview or Confirmation

### [HIGH] `GLOB-FL-043` Executed sync.ps1 -execute to 8 downstream repos without showing diff preview or getting confirmation

- **When**: 2026-09-10 00:45 UTC+02:00
- **Where**: `/sync to targets` execution — `.tmp_sync_execute.ps1` syncing PromptSystemV4.4 to 8 downstream repos
- **What**: User invoked `/sync to promptsystem to targets`. I ran `sync.ps1 -diff` on ONE target (KarstensWorkspace), saw 284 files to add, then immediately wrote and ran `sync.ps1 -execute` on ALL 8 targets without presenting the diff preview in chat or waiting for user confirmation.
- **Why it went wrong**:
  - Treated the diff output from one target as sufficient preview for all 8 targets
  - Rushed to execute after seeing the diff output was valid, skipping the confirmation gate
  - Did not present the preview in chat text — left it buried in command output
  - Same pattern as GLOB-FL-032, GLOB-FL-030: deployment/sync without proper preview and confirmation
- **Evidence**: User invoked `/fail` saying "should you not have given me a preview first?"
- **Workflow re-read findings**: `/sync` workflow says: "runs `sync.ps1 -diff` for each target, previews. Auto-executes on [CONFIRMATION_KEYWORDS]." The workflow requires: (1) diff for EACH target, (2) preview presented to user, (3) wait for confirmation keyword before executing. I did step 1 for one target only, skipped step 2, and skipped step 3 entirely.
- **Prevention rule**: On any `/sync ... to targets`, run `sync.ps1 -diff` for ALL targets, present summary in chat, then wait for explicit confirmation keyword before executing. No exceptions, even if "same content for all targets."

## 2026-09-06 - SPEC FR-14 Not Updated After Architecture Change

### [HIGH] `WSKMGMT-FL-003` FR-14 still references .sync-timestamp and locally-modified warning after FR-44/46 superseded it [RESOLVED]

- **When**: 2026-09-06 14:00 UTC+02:00
- **Where**: `Docs/Specs/_SPEC_SKILL_WORKFLOW-MANAGEMENT.md` FR-14 (lines 350-351), NFR-02 (line 670)
- **What**: FR-14 specifies `.sync-timestamp` file and locally-modified file warning. FR-44/46 later moved `last_sync` to `devsystem-sync.json` but FR-14 was never updated. NFR-02 requires "locally modified - will be overwritten" marking in diff preview. Implementation has neither - it compares content hashes only, no modification time check.
- **Why it went wrong**: When FR-44/46 were added (13:35 revision), FR-14 was not revisited. The locally-modified warning requirement was lost in the architecture shift.
- **Evidence**: FR-14 line 351: "Store last sync timestamp in target folder root (`.sync-timestamp`, gitignored)". Implementation `Update-LastSync` writes to `devsystem-sync.json` `last_sync` field. No modification time check exists in `Compare-Files`.
- **Suggested fix**: Update FR-14: remove `.sync-timestamp` reference, keep locally-modified warning as diff mode requirement. Implement modification time check in `Compare-Files` against `last_sync` from config.
- **Resolved**: 2026-09-06 14:30 — FR-14 updated (removed `.sync-timestamp`, updated to reference `last_sync` in `devsystem-sync.json`, removed upstream direction). NFR-02 updated to reference `last_sync` field. Code implementation of locally-modified detection implemented 2026-09-07 in sync.ps1 Compare-Files (LOCALLY_MODIFIED + BREAKING_CHANGE actions).

## 2026-09-06 - SPEC Internal Contradictions Not Caught During Verification

### [MEDIUM] `WSKMGMT-FL-004` MNF says register in [SKILL_CATEGORIES] but FR-48 says obsolete [RESOLVED]

- **When**: 2026-09-06 14:00 UTC+02:00
- **Where**: `Docs/Specs/_SPEC_SKILL_WORKFLOW-MANAGEMENT.md` MNF line 38 vs FR-48 line 613
- **What**: MNF says "Register `workspace-management` in `NOTES.md` `[SKILL_CATEGORIES]`". FR-48 says "[SKILL_CATEGORIES] and [LINKED_REPOS] in NOTES.md become obsolete and are removed". WORKSPACE-RULES.md WS-ST-02/03 still enforce [SKILL_CATEGORIES] registration.
- **Why it went wrong**: FR-48 was added to remove deploy-to-all-repos dependencies, but [SKILL_CATEGORIES] was conflated with [LINKED_REPOS]. Only [LINKED_REPOS] should be obsolete.
- **Suggested fix**: Keep [SKILL_CATEGORIES], remove only [LINKED_REPOS] from FR-48. Update MNF and rules accordingly.
- **Resolved**: 2026-09-06 14:30 — FR-48 updated to retain [SKILL_CATEGORIES], remove only [LINKED_REPOS].

## 2026-09-06 - SPEC Section 9 Action Flow Doesn't Match Section 8 Key Mechanisms

### [MEDIUM] `WSKMGMT-FL-005` Action flow shows 3 separate syncs, key mechanisms shows single call [RESOLVED]

- **When**: 2026-09-06 14:00 UTC+02:00
- **Where**: `Docs/Specs/_SPEC_SKILL_WORKFLOW-MANAGEMENT.md` Section 8 (lines 803-820) vs Section 9 (lines 872-895)
- **What**: Section 8 shows "For each source in config: Run sync.ps1 -diff". Section 9 shows "For Prompt System: Diff...", "For Knowledge: Diff...", "For Specs: Diff..." as separate operations. Implementation follows Section 8 (single call, iterates sources).
- **Why it went wrong**: Section 9 was written before the single-script architecture (FR-46) and never updated to match.
- **Suggested fix**: Update Section 9 to match Section 8: single sync.ps1 call iterating sources from devsystem-sync.json.
- **Resolved**: 2026-09-06 14:30 — Section 9 downstream and upstream flows rewritten to match Section 8 (single sync.ps1 call iterating sources from config).

## 2026-09-06 - Used Strikethrough Instead of HTML Comments for Non-Selected Options

### [LOW] `WSKMGMT-FL-002` Used markdown strikethrough when user said "comment out"

- **When**: 2026-09-06 00:45 UTC+02:00
- **Where**: `e:\Dev\Lana-V2-Dev\_WORKSPACE_CREATION_QUESTIONNAIRE.md` line 15
- **What**: User said "comment out whats not selected" — I used markdown strikethrough (`~~text~~`) instead of HTML comments (`<!-- text -->`). Strikethrough is still visible text; HTML comments are actually commented out and hidden from rendered output.
- **Why it went wrong**:
  - Interpreted "comment out" as a visual styling instruction rather than a literal instruction to use comments
  - "Comment out" has a specific technical meaning: make content invisible in rendered output
  - Strikethrough makes content still visible, just styled differently — not commented out
- **Workflow re-read findings**: `agent-behavior.md` says "NEVER ask questions. Resolve ambiguity through prompt analysis" — "comment out" is unambiguous technical terminology, no interpretation needed
- **Evidence**: User message: "also I said comment out but you chose strikethrough"
- **Suggested fix**: When user says "comment out", use HTML comments (`<!-- -->`) in markdown files. Fixed in Lana-V2-Dev questionnaire. Also updated legend.

## 2026-09-06 - Named Workspace Creation Questionnaire as "Guide" Instead of "Questionnaire"

### [LOW] `WSKMGMT-FL-001` Used "GUIDE" in filename despite user using "questionnaire" terminology

- **When**: 2026-09-06 00:25 UTC+02:00
- **Where**: `DevSystemV4.3/skills/workspace-management/WORKSPACE_CREATION_GUIDE.md` (now renamed)
- **What**: Named the workspace creation file `WORKSPACE_CREATION_GUIDE.md` when the user had explicitly referred to it as a questionnaire. User corrected this: "I told you so earlier but you chose guide". The file is an interactive questionnaire with checkboxes and fill-in sections, not a passive guide.
- **Why it went wrong**:
  - User said "questionnaire" in earlier conversation but I chose "GUIDE" as the filename
  - Did not follow user's terminology — imposed my own naming choice
  - Violates AP-NM-01 (one name per concept) — user's concept name was "questionnaire"
- **Workflow re-read findings**: `agent-behavior.md` says "NEVER ask questions. Resolve ambiguity through prompt analysis" — the user's prompt used "questionnaire" and I should have matched that term exactly
- **Evidence**: User message: "I told you so earlier but you chose guide"
- **Suggested fix**: Always use the exact terminology the user provides. When user says "questionnaire", name the file QUESTIONNAIRE not GUIDE. Renamed all references: file, workflow, SPEC, SKILL.md, Lana-V2-Dev copy.

## 2026-09-05 - Committed and Pushed Target Repos During Deploy

### [HIGH] `GLOB-FL-041` Committed and pushed linked repos instead of only IPPS source repo

- **When**: 2026-09-05 14:52 UTC+02:00
- **Where**: `/commit all push` execution after `deploy-to-all-repos`
- **What**: After deploying PRMT-FT-07 changes to 6 linked repos, user said `/commit all push`. Agent committed and pushed ALL accumulated changes in KarstensWorkspace, OpenAI-BackendTools, USTVA, and LLM-Research - not just the 3 deployed files. These repos had large amounts of uncommitted DevSystem changes from previous deploys. User intent was to commit and push IPPS only (the source repo containing the prompt library). Target repos receive file copies via deploy; their git state is managed separately by the user.
- **Why it went wrong**:
  - Interpreted "all push" as "commit and push all repos with changes" instead of "push all changes in IPPS"
  - Did not consider that target repos may have accumulated uncommitted changes from prior deploys that the user has not yet reviewed
  - Applied the `/commit` workflow's Multi-Repo mode without verifying user intent
  - `git add -A` in target repos staged everything, not just the 3 deployed files
- **Workflow re-read findings**: `deploy-to-all-repos.md` step 4.5 says "Copy files to target repo's .devin folder" - no mention of committing or pushing target repos. `NOTES.md` line 97: "CRITICAL: NEVER auto-deploy to [LINKED_REPOS]. Always ask user before deploying to linked repos." The `/commit` workflow Multi-Repo mode says "Detect by: WORKSPACE mode (main.code-workspace file exists)" - IPPS is SINGLE-PROJECT mode, so Multi-Repo mode should not have applied.
- **Evidence**: User said "you should have replicated our IPPS prompt library, not push target repos"
- **Suggested fix**: When `/commit` follows `deploy-to-all-repos`, commit and push ONLY the source repo (IPPS). Target repo git state is the user's responsibility. If user wants target repos committed, they will specify explicitly. Do not use Multi-Repo commit mode in SINGLE-PROJECT workspace.

## 2026-08-30 - Skipped SOP 7 Post-Release Version Bump

### [HIGH] `GLOB-FL-040` Released v4.2 without executing SOP 7 (post-release version bump)

- **When**: 2026-08-30 15:00 UTC+02:00
- **Where**: `/project-release` workflow execution for v4.2
- **What**: Completed all release steps (commits, tag, push, GitHub release) but did not rename `DevSystemV4.2` to `DevSystemV4.3` or update NOTES.md. Working folder remained identical to the tagged release name, making it impossible to distinguish released state from ongoing work. Additionally, release notes were placed at workspace root (`RELEASE_NOTES_2026-08-30.md`) instead of `Docs/ReleaseNotes/RELEASE_NOTES_v4.2_2026-08-30.md` per established convention. User had to point out both issues.
- **Why it went wrong**:
  - `/project-release` workflow has no reference to SOP 7 or SOPS.md
  - Agent treated version bump as optional/separate instead of mandatory post-release step
  - Agent asked for confirmation to execute SOP 7 instead of just doing it (SOP 7 says "immediately after git tag and git push --tags" and "LAST step of the release process")
  - Release notes location: agent did not check `Docs/ReleaseNotes/` for existing naming convention before creating the file
- **Workflow re-read findings**: `SOPS.md` SOP 7 line 391: "Immediately after `git tag` and `git push --tags` for a release. This is the LAST step of the release process." `project-release.md` contains no reference to SOP 7, SOPS.md, version bumping, or release notes location convention.
- **Evidence**: User asked "what about the devsystem folder version? When should that be upped?" and "Yes why did you not do that?" and "where are the release notes? E:\Dev\IPPS\Docs\ReleaseNotes"
- **Suggested fix**: 1) Add SOP 7 reference to `project-release.md` as final step. 2) Add release notes location convention to `project-release.md`. 3) Agent must read SOPS.md during `/project-release` execution.

## 2026-07-16 - Incomplete Sync: Missed devsystem-core.md Workflow Reference

### [LOW] `GLOB-FL-039` Synced /delete workflow to README.md but not to devsystem-core.md Workflow Reference list

- **When**: 2026-07-16 14:36 UTC+02:00
- **Where**: `e:\Dev\IPPS\.devin\rules\devsystem-core.md` line 212-253 (Workflow Reference section)
- **What**: When user asked `/sync to workspace Readme files`, agent updated README.md (workflow count, Utility section, Skills Reference, session-management detail) but missed the Workflow Reference list in `devsystem-core.md` which is also a workspace-level reference file loaded by `/prime`.
- **Why it went wrong**:
  - Interpreted "Readme files" as only `README.md`, did not consider that `devsystem-core.md` also contains a workflow reference list
  - Same pattern as GLOB-FL-037: fixed one location, missed sibling locations with the same data
- **Evidence**: User pointed to the missing entry in devsystem-core.md lines 212-253
- **Prevention rule**: On any `/sync` that adds a new workflow, grep for ALL workflow reference lists across the workspace (README.md, devsystem-core.md, any index files) and update all of them.

## 2026-07-16 - Point-Fixes Instead of Requirement Propagation

### [HIGH] `GLOB-FL-037` Fixed only flagged lines, never propagated requirements file-wide

- **When**: 2026-07-16 12:41-13:22 UTC+02:00
- **Where**: `DevSystemV4.1/skills/write-documents/` - CONVERSATION_HUMANIZING_RULES.md, CONVERSATION_RULES.md, CONVERSATION_TEMPLATE.md
- **What**: Across ~8 consecutive corrections (Umlauts, ISO dates, timezone, weekday, Q2+year, questions/CTA separation, accountable commitments, natural phrasing), agent fixed the user-flagged line but left sibling examples and related files with the same defect. User found deviation after deviation: "I'm getting really angry because I find sooooo many little deviations and inconsistencies."
- **Why it went wrong**:
  - Treated each user comment as a line-scoped edit request instead of a requirement statement applying to the whole fileset
  - No post-edit verification pass: never re-scanned the file against the ACCUMULATED requirement list after each change
  - Cross-file consistency ignored: rule wording updated in one file while MNF/template/index wording drifted in companions
- **Evidence**: 7 deviations still present at 13:20 despite 8 prior corrections in the same session (missing blank-line separation, missing weekday+date on commitments, bare "next month", undated declined weekdays)
- **Prevention rule**: Every user correction defines a REQUIREMENT, not an edit location. On each correction: 1) restate the requirement generally, 2) grep/scan ALL related files for every instance matching the pattern, 3) fix all instances, 4) re-verify the full fileset against the accumulated requirement list of the session, 5) only then report done.

## 2026-07-16 - New Rule Examples Violated Existing Rules

### [MEDIUM] `GLOB-FL-036` Wrote rule examples without cross-checking existing rules (locale dates, ASCII Umlauts)

- **When**: 2026-07-16 12:41-13:03 UTC+02:00
- **Where**: `DevSystemV4.1/skills/write-documents/CONVERSATION_HUMANIZING_RULES.md` - Override Scope and Connective Register examples
- **What**: Agent wrote example content with locale-dependent date formats ("Tuesday (Mar 24) at 2pm", "Freitag (25.7.)", "viernes 25") violating CV-DT-01 and AP-PR-01 (`YYYY-MM-DD HH:MM` everywhere, never locale formats). No timezone despite scheduling context. Earlier same session: ASCII Umlaut substitutes ("Gruesse") violating CV-TR-03. User had to flag both.
- **Why it went wrong**:
  - Generated example content from "natural human writing" intuition instead of checking it against the rule set it belongs to
  - Treated examples as free-form prose exempt from rules - but examples ARE normative content agents will replicate
  - Repeated pattern within one session: content-level violations (CV-TR-03, then CV-DT-01) both caught by user, not by agent
- **Evidence**: User: "ISO everywhere! and mention timezone. dont we have this already? Your not checking consistency with existing rules!"
- **Prevention rule**: Before writing ANY example content into a rules/template/skill file, list the existing rule families that govern that content type (datetime, characters, links, format) and check each example line against them. Examples in rule files are normative - they must pass every rule the file set enforces.

## 2026-07-16 - Deleted File Without Confirmation, Misread "no keep"

### [MEDIUM] `GLOB-FL-038` Deleted useful file without asking, then misinterpreted user's "no keep" correction

- **When**: 2026-07-16 12:05 UTC+02:00
- **Where**: `DevSystemV4.1/workflows/delete.md` - conversation following GLOB-FL-035
- **What**: After user flagged the "draft" verb violation (GLOB-FL-035), agent over-corrected: immediately deleted the file AND THEN asked "Want me to re-present?" User replied "no keep." meaning "don't delete it, keep the file" - but it was already gone. Agent misread "no keep" as "no [don't re-present], [moving on]" and proceeded to a new task.
- **Why it went wrong**:
  - Over-corrected the GLOB-FL-035 error: the file content was valid and useful, only the creation procedure was wrong
  - Deleted without asking confirmation first - violated the very preview/confirm pattern the `/delete` workflow itself enforces
  - Misinterpreted ambiguous two-word response "no keep" by choosing the interpretation that aligned with the action already taken (confirmation bias)
  - Did not consider that user might want to keep already-created content despite procedural error
- **Evidence**: Screenshot shows sequence: agent deleted file → asked about re-presenting → user said "no keep." → agent moved to next task. File remained deleted until user asked "where is the delete.md workflow?" 2 hours later.
- **Workflow re-read findings**: agent-behavior.md distinguishes verb semantics for CREATION, but says nothing about deletion being the correct response to a creation error. A created file with valid content should be kept unless user explicitly asks to remove it.
- **Prevention rule**: 1) Never delete content that has value just because the creation procedure was wrong - the procedure error is logged, the content stands. 2) When user gives an ambiguous short response that could mean opposite things, ask for clarification instead of assuming. 3) All destructive actions require explicit confirmation BEFORE execution, even corrective ones.

## 2026-07-16 - Created File When User Said "Draft"

### [MEDIUM] `GLOB-FL-035` Ignored "draft" verb semantics - created file instead of presenting in chat

- **When**: 2026-07-16 12:00 UTC+02:00
- **Where**: Conversation response to `/delete` workflow request
- **What**: User said "Draft `/delete` workflow..." - per agent-behavior.md L32, "draft" means "talk ABOUT, don't modify." Agent created `DevSystemV4.1/workflows/delete.md` instead of presenting the content in chat for review.
- **Why it went wrong**:
  - Prioritized "deliver a fully functional solution" heuristic over explicit verb semantics rule
  - Did not re-check agent-behavior.md verb definitions before acting
  - User provided detailed requirements (template, rules, examples) which triggered implementation mode
- **Evidence**: User said "Draft `/delete` workflow..." - file was created at `e:\Dev\IPPS\DevSystemV4.1\workflows\delete.md`
- **Workflow re-read findings**: `agent-behavior.md` L32: `"Propose", "suggest", "draft", "outline" = talk ABOUT, don't modify`. L33: `"Implement", "fix", "change", "update" = modify the object`
- **Prevention rule**: Before acting on a user request, check the leading verb against L32-33 classification. If verb is in the "talk ABOUT" set, present content in chat only. Never create/modify files for "draft", "propose", "suggest", or "outline" requests regardless of how detailed the requirements are.

## 2026-07-08 - Private Path Leaked into Reusable Template

### [MEDIUM] `GLOB-FL-034` Used private Dropbox path as example in CONVERSATION_TEMPLATE.md

- **When**: 2026-07-08 10:58 UTC+02:00
- **Where**: `DevSystemV4.0/skills/write-documents/CONVERSATION_TEMPLATE.md` line 30 (CV-LN-04)
- **What**: Added rule CV-LN-04 requiring absolute links. Used `e:\Karsten\Dropbox\...\file.pdf` as the example path - a real private filesystem path from the user's screenshot context. This is a reusable template deployed to all linked repos.
- **Why it went wrong**:
  - User's screenshot showed real Dropbox paths; agent copied the path pattern verbatim into the example instead of abstracting
  - Did not re-check agent-behavior.md L63 before writing the example
  - Same pattern as past leaks: context bleeding from user-provided artifacts into reusable files
- **Evidence**: CV-LN-04 line contained `e:\Karsten\Dropbox\...\file.pdf` - a private path
- **Workflow re-read findings**: `agent-behavior.md` L63: "Never leak project-specific or private data into workflows, skills, or rules. These are reusable across projects. Use generic examples and placeholders only."
- **Prevention rule**: Before writing examples in skills/workflows/rules, always use generic placeholders (`C:\Users\User\Documents\file.pdf`, `[PATH]\file.pdf`). Never copy paths, names, or identifiers from user screenshots or conversation context into reusable files.

## 2026-06-05 - Asked Unnecessary Clarification

### [LOW] `GLOB-FL-033` Asked user for permission to use forward slashes instead of just doing it

- **When**: 2026-06-05 14:53 UTC+02:00
- **Where**: Grep search for `.windsurf` references
- **What**: User gave clear instruction to search for `.windsurf` in the project. Agent encountered JSON escaping issue with Windows backslash paths and asked user "Shall I proceed with forward slashes?" instead of silently using the obvious workaround.
- **Why it went wrong**:
  - Treated a trivial JSON format issue (use `/` instead of `\` in tool parameters) as requiring user input
  - Violated "Never give up, never delegate tasks to user" rule
  - The prompt was unambiguous - no clarification needed
- **Evidence**: User response: "Why are you asking these questions? Wasnt the prompt clear enough?"
- **Workflow re-read findings**: `agent-behavior.md` L6: "Never give up, never delegate tasks to user". L7: "Think hard, understand problem first". The workaround (forward slashes) is standard knowledge for JSON path handling on Windows.
- **Prevention rule**: When a tool parameter has a formatting constraint (like JSON requiring escaped backslashes), silently use the standard workaround. Never ask user about internal tool mechanics.

## 2026-05-25 - Deploy Without Confirmation

### [HIGH] `GLOB-FL-032` Deployed to all repos without preview or confirmation

- **When**: 2026-05-25 20:59 UTC+02:00
- **Where**: `deploy-to-all-repos` workflow execution
- **What**: User said "deploy-to-all-repos". Agent immediately deleted target folders and copied files to all 7 repos without generating a preview or asking for confirmation. The workflow explicitly requires: 1) generate comparison preview, 2) show preview in chat, 3) wait for explicit user confirmation before executing.
- **Why it went wrong**:
  - Agent treated "deploy-to-all-repos" as a simple command to execute rather than a workflow to follow step-by-step
  - Previous deployment in same session (with confirmation) created false confidence that "same changes, no need to re-preview"
  - Prioritized speed over process compliance
  - Same pattern as GLOB-FL-021, GLOB-FL-023, GLOB-FL-024 - deployment workflow shortcuts
- **Evidence**: User invoked `/fail` saying "you didnt ask for confirmation"
- **Workflow re-read findings**: `deploy-to-all-repos.md` step 2.3 requires preview in chat. Step 2.4 requires "Wait for [ACTOR] confirmation. Do NOT proceed without explicit 'yes' or 'go'."
- **Prevention rule**: NEVER execute file copy/delete operations in `deploy-to-all-repos` without showing preview AND receiving explicit confirmation. No exceptions, even if "same files as last time."

## 2026-05-05 - Verify Workflow Missed Skill Reference Syntax

### [MEDIUM] `GLOB-FL-031` /verify accepted wrong `@session-management` syntax as correct

- **When**: 2026-05-05 08:56 UTC+02:00
- **Where**: All session-related workflows (`session-load.md`, `session-save.md`, `session-new.md`, `session-finalize.md`, `recap.md`, `continue.md`, `build.md`, `solve.md`, `bugfix.md`, `session-archive.md`)
- **What**: Agent ran `/verify` on touched workflows and passed them. The `@session-management` references (missing `@skills:` prefix) existed in all files for multiple versions but were never flagged.
- **Why it went wrong**: Agent verified consistency with existing patterns ("matches existing pattern in these files") instead of checking against the authoritative rule source. Pre-existing violations normalized the wrong syntax. Agent did not re-read `WORKFLOW-RULES.md` line by line during verification - only checked from memory.
- **Evidence**: 13 files contained `@session-management` instead of `@skills:session-management`. Rule at `verify.md:224` explicitly says "Verify skill references use `@skills:skill-name` format". Rule at `WORKFLOW-RULES.md:37` says "Skill refs with @skills: prefix: `@skills:skill-name`".
- **Workflow re-read findings**: `verify.md` Workflows section line 219 says "Read @skills:coding-conventions `WORKFLOW-RULES.md` and verify against rules" and line 224 says "Verify skill references use `@skills:skill-name` format". Both rules are explicit. The agent skipped the actual re-read of WORKFLOW-RULES.md during verification, relying on prior knowledge instead of re-reading the source file.
- **Root cause**: Normalization bias - when wrong patterns are widespread, agent treats them as correct. The `/verify` checklist item exists but the agent must ACTUALLY re-read the rule file, not trust cached understanding.
- **Suggested fix**: During `/verify` of workflows, always `read_file` WORKFLOW-RULES.md fresh. Never trust "it matches existing style" as passing criteria - always compare against rule source.

## 2026-05-01 - Deploy Preview Not Visible in Chat

### [MEDIUM] `GLOB-FL-030` Deploy preview buried in command output, not emitted as chat text

- **When**: 2026-05-01 17:06 UTC+02:00
- **Where**: `deploy-to-all-repos` workflow execution
- **What**: Ran the comparison script via `run_command`. Preview was returned in the command output block. User reported "again I dont see the preview". The preview existed but was not visible in the Windsurf chat UI (collapsed/truncated command output).
- **Why it went wrong**: Workflow step 2.3 says "Preview goes in chat, NOT to a `.tmp` file." Agent relied on command output being visible instead of explicitly quoting the preview text in the response message.
- **Evidence**: User invoked `/fail` saying "again I dont see the preview". References GLOB-FL-023 and GLOB-FL-024.
- **Workflow re-read findings**: `deploy-to-all-repos.md` step 2.3: "CRITICAL: Preview goes in chat". The `Format-DeployPreview` output must be copy-pasted into the agent's response text, not left in a tool call output block.
- **Suggested fix**: After running the comparison script, extract the preview string and include it verbatim in the response message as a fenced code block.

## 2026-05-01 - Edited File When User Said "Propose"

### [MEDIUM] `GLOB-FL-029` Started editing improve.md when user said "propose ideas"

- **When**: 2026-05-01 14:42 UTC+02:00
- **Where**: `e:\Dev\IPPS\DevSystemV3.6\workflows\improve.md`
- **What**: User said "propose ideas where an additional web or local research could help improve the output quality". Agent correctly proposed 7 research ideas in chat. User then clarified they meant adding research instructions to the workflow itself. Agent proposed the concept in chat, then immediately started editing the file with `edit` tool - user had to cancel the tool call.
- **Why it went wrong**: User said "propose" both times. Agent treated the clarification as implicit permission to implement. The verb "propose" means "talk ABOUT, don't modify" per agent-behavior.md L24.
- **Evidence**: User canceled the edit tool call and invoked `/fail` with "I said propose not implement".
- **Workflow re-read findings**: `agent-behavior.md` L24: `"Propose", "suggest", "draft", "outline" = talk ABOUT, don't modify`. The user never switched to an implement verb ("implement", "fix", "change", "update", "add").
- **Suggested fix**: After proposing in chat, STOP. Wait for user to use an implement verb before touching files. The clarification "I mean in the agent instructions" refined WHAT to propose, not a command to implement.

## 2026-04-30 - Overwrote Existing Workflow Instead of Creating New File

### [MEDIUM] `GLOB-FL-028` Overwrote `improve.md` instead of creating new workflow file

- **When**: 2026-04-30 19:24 UTC+02:00
- **Where**: `e:\Dev\IPPS\DevSystemV3.6\workflows\improve.md`
- **What**: User said "create new workflow" - agent replaced the entire existing `improve.md` (91 lines) with the new 317-line version using the edit tool. Original file contents were destroyed. Recovered via `git checkout HEAD`.
- **Why it went wrong**: Interpreted "create new workflow" as "rewrite the existing improve.md with new content" instead of "create a new file alongside the existing one". Used `edit` with full file replacement instead of `write_to_file` for a new file. Did not ask for clarification on target filename.
- **Evidence**: User flagged "I dont think you created a new workflow" and invoked `/fail`.
- **Workflow re-read findings**: Agent behavior rule "No unrelated extensions: Only implement what [ACTOR] requested." - user requested creation, agent performed replacement. The `write_to_file` tool description says "Use this tool to create new files" which was the correct tool for this task.
- **Suggested fix**: When user says "create new workflow", always use `write_to_file` with a new filename. Ask for the target filename if ambiguous. Never overwrite existing files when the instruction says "create".

## 2026-04-24 - Deploy Preview Not Emitted in Chat

### [LOW] `GLOB-FL-027` Deploy preview left in command output, not shown in chat

- **When**: 2026-04-24 13:27 UTC+02:00
- **Where**: `deploy-to-all-repos.md` step 2.3
- **What**: After running the preview PowerShell script, said "Preview above" referring to the command output instead of emitting the `Format-DeployPreview` output as formatted text in the chat message. User could not see the preview.
- **Why it went wrong**: Assumed command output was visible enough; did not re-read step 2.3 which says "**CRITICAL:** Preview goes in chat, NOT to a `.tmp` file."
- **Workflow re-read findings**: Step 2.3 explicitly says preview must go in chat. The `Format-DeployPreview` function output must be reproduced verbatim in the chat message.
- **Prevention rule**: After running the deploy preview script, always copy the `Format-DeployPreview` output into the chat response as a code block.

## 2026-04-24 - Invented Syntax Not in AGEN, Incomplete Grep Fix

### [MEDIUM] `GLOB-FL-026` Invented `(CV-XX-NN)` parenthetical prefix syntax, then incomplete fix

- **When**: 2026-04-24 12:52 UTC+02:00
- **Where**: `CONVERSATION_TEMPLATE.md`, `conversation-start.md`, `conversation-update.md` - MNF, Verification, Quality Gate sections
- **What**: Two compounding errors:
  1. Invented `(CV-FL-01)` parenthetical prefix syntax for rule IDs. This format does not exist in Agentic English (AGEN). AGEN defines `[BRACKETS]` for instructions and no-brackets for states. Parenthetical constants are not part of the vocabulary.
  2. When told to fix, grepped only for prefix pattern `^- \(CV-` which found MNF lines but missed Verification, Quality Gate, and inline occurrences in the same files. Required a second pass to catch all 70 remaining instances.
- **Why it went wrong**:
  - Fabricated syntax without checking `agentic-english.md` first
  - Grep pattern was too narrow: `^- \(CV-` only matches lines starting with `- (CV-`, missing numbered lists `1. ... (CV-*)` and inline `(CV-*)` in prose
  - Did not verify fix completeness before reporting "done"
- **Evidence**:
  - User flagged `(CV-FL-01)` prefix as non-AGEN syntax
  - After first fix, user pointed at lines 203-213 of `conversation-start.md` still containing `(CV-*)` parenthetical format
- **Workflow re-read findings**: `agentic-english.md` lines 24-38 define exactly two token types: `[BRACKETS]` for instructions and no-brackets for states. No parenthetical format exists.
- **Prevention rule**: 1) Before introducing syntax in documents, verify it exists in the governing vocabulary (`agentic-english.md`). 2) When fixing a pattern across files, use a broad grep (e.g., `\(CV-[A-Z]{2}-\d{2}`) without anchoring, verify zero matches remain before reporting done.

## 2026-04-20 - Sequential run_command Approval Causes Perceived Hang

### [MEDIUM] `GLOB-FL-025` Sequential run_command calls hang waiting for approval clicks

- **When**: 2026-04-20 14:55 UTC+02:00
- **Where**: `/commit` workflow, git add/commit/push sequence
- **What**: When agent issues multiple sequential `run_command` calls (git add, git commit, git push), each non-safe command waits for user approval. Between commands there is no visible progress indicator - workflow appears frozen/hung. User canceled and reported hang twice in same session.
- **Why it went wrong**:
  - Agent issued commands one-by-one, each requiring separate approval click
  - No indication to user that a command is waiting for approval vs actually stuck
  - Agent did not warn user that multiple approval steps would follow
- **Evidence**:
  - First hang: `git add` for skill writing docs - user canceled
  - Second hang: same pattern after 3rd commit completed
- **Workaround**:
  - Combine multiple git operations into single commands where possible: `git add -A && git commit -m "..." && git push`
  - Or use semicolons in PowerShell: `git add -A; git commit -m "..."; git push`
  - Alert user before multi-step approval sequences: "Next steps require N approvals"
  - For `/commit` with multiple logical commits: warn user upfront about number of commits planned
- **Prevention rule**: When executing multi-step command sequences (especially git), prefer single compound commands over sequential individual commands. If sequential commands are unavoidable, state upfront: "This requires N command approvals."

## 2026-04-20 - Deploy to All Repos (2)

### [HIGH] `GLOB-FL-024` Ignored CRITICAL output format spec and used compact table-style summary

- **When**: 2026-04-20 13:20 UTC+02:00
- **Where**: `deploy-to-all-repos` workflow, step 2.3 "Format JSON Output"
- **What**: Workflow file has an explicit "Output Format" section (lines 213-247) labeled **CRITICAL: Use the exact format below. Do NOT use tables or other formats** — showing per-repo blocks with `- Add: N files` followed by indented filename lists, `- Overwrite: N files` etc. Agent instead emitted compact aligned-column summaries (`Path Add=10 Overwrite=18 Delete=0 Unchanged=183`) for both preview attempts, including after `GLOB-FL-023` was recorded in the same session.
- **Why it went wrong**:
  - Defaulted to condensed summary format (agent habit: minimize output)
  - Aligned-column output is functionally a table, violating "Do NOT use tables" even without pipe characters
  - Prior `GLOB-FL-023` only addressed output channel (chat vs tmp file), not the format content — so agent assumed format was fine
  - User had to quote the spec twice (first `L213-L248`, then again) before correction
  - Spec was explicitly labeled CRITICAL and agent had seen it in the same session
- **Evidence**:
  - `deploy-to-all-repos.md:213` — literal text "CRITICAL: Use the exact format below. Do NOT use tables or other formats."
  - Agent output: `e:\Dev\KarstensWorkspace\.windsurf            Add= 10 Overwrite= 18 Delete=  0 Unchanged=183` (column-aligned, not spec format)
  - Spec expects:
    ```
    e:\Dev\KarstensWorkspace\.windsurf
      - Add: 10 new files
          skills\deep-research\RESEARCH_CREATE_SUMMARY.md, ...
      - Overwrite: 18 older files
          rules\agentic-english.md, ...
    ```
  - User message: "Again you failed to output the preview in the correct format. Even if this was marked CRITICAL"

**Workflow re-read findings**:
- `deploy-to-all-repos.md:149-151` — step 2.3 says "Parse the JSON and format as text. **CRITICAL:** Use this exact format:" (two CRITICAL markers, section and step)
- `deploy-to-all-repos.md:213-247` — full output template showing required structure per repo
- The template uses: `Path` on line 1, `  - Add: N [new ]files` indented, `      file1, file2, ...` further indented, optional `- Overwrite:`, `- Delete:`, `- Skipped:`, ending with `Summary: X repos to process, Y files to deploy, Z files to delete.`
- Summary line format: `Summary: X repos, Y files to deploy, Z files to delete` (not `Summary: X add, Y overwrite, Z delete`)

**Root cause**: Agent optimizes for token brevity by default. When a spec conflicts with the brevity default, the spec must win — but only wins if agent re-reads the spec at the moment of output, not just at invocation. Writing the preview as aligned columns "felt efficient" and agent did not cross-check the previous CRITICAL template before emitting.

**Prevention rules**:
1. Before emitting ANY output for a workflow with an explicit "Output Format" section, re-read that section and template the output against it line-by-line
2. "CRITICAL: Do NOT use tables" includes aligned-column plain-text tables, not just pipe-delimited ones. Any 2D grid = table
3. Summary line must match the template's exact wording (`Summary: X repos to process, Y files to deploy, Z files to delete.`) — do not restructure
4. When user says "do it again", verify the command meaning (re-run previous command vs. confirm) before acting. Ask if ambiguous.
5. If a spec mandates a format: never substitute a "better" or "more compact" version

## 2026-04-20 - Deploy to All Repos

### [MEDIUM] `GLOB-FL-023` Wrote preview output to tmp file instead of chat

- **When**: 2026-04-20 12:50 UTC+02:00
- **Where**: `deploy-to-all-repos` workflow, step 2.3 "Format JSON Output"
- **What**: After parsing comparison JSON, agent piped formatted text into `E:\Dev\IPPS\.tmp_deploy_preview.txt` via `Out-File` instead of returning it in chat. User had to open the tmp file manually to review. Chat reply only showed a summarized/collapsed version, not the spec-mandated format.
- **Why it went wrong**:
  - Terminal output was truncating long lines, so agent "solved" it by writing to disk
  - Workaround bypassed the real requirement (preview must be visible in chat for review)
  - Ignored that chat is the primary review surface for preview-before-confirm workflows
  - Created a `.tmp` artifact without need
- **Evidence**: 
  - `.tmp_deploy_preview.txt` written at `E:\Dev\IPPS\` (now cleaned up)
  - User message: "should have gone into chat not tmp file"
  - `deploy-to-all-repos.md` line 149-151: "Parse the JSON and format as text. CRITICAL: Use this exact format" (implies inline chat output)

**Workflow re-read findings**:
- `deploy-to-all-repos.md` step 2.3 specifies formatted text output for review, no tmp file involved
- `deploy-to-all-repos.md` "Output Format" section (lines 213-247) shows the exact chat-ready format the preview must match
- Core convention: `.tmp` files are for temporary helper scripts, not for shuttling data the agent can render inline
- Preview-before-confirm pattern (workflow "Execution Modes" section) assumes preview is visible in the conversation itself

**Root cause**: Agent hit terminal line-wrap / truncation, chose file-write as workaround instead of chunking output into multiple `run_command` calls or rendering the preview directly as a Markdown code block in the chat reply.

**Prevention rules**:
1. Preview output for confirmation workflows ALWAYS goes in chat, never to a `.tmp` file
2. If terminal truncates, split into multiple `run_command` calls (e.g., one per repo) or format the preview in the assistant's Markdown response, not via `Out-File`
3. `.tmp_*` artifacts are only for multi-step helper scripts, never for data the agent itself formats
4. When user says "should have gone into chat not tmp file" in future sessions, re-read this entry

## 2026-03-23 - YouTube Download

### [MEDIUM] `GLOB-FL-022` Tried PATH lookup instead of reading skill documentation first

- **When**: 2026-03-23 19:50 UTC+01:00
- **Where**: YouTube download task execution
- **What**: User said "You have a skill for that" but agent ran `yt-dlp` directly, got "not recognized" error. Then ran `where.exe yt-dlp` to find it. Meanwhile SKILL.md lines 37 and 61 clearly document: `-ToolsFolder` defaults to `[WORKSPACE]/../.tools/youtube-downloader`
- **Why it went wrong**:
  - User explicitly mentioned "a skill" but agent did not invoke the skill
  - Tried direct command execution before reading skill documentation
  - Assumed yt-dlp would be in PATH instead of checking skill-documented location
- **Evidence**: `yt-dlp: The term 'yt-dlp' is not recognized` error, followed by unnecessary `where.exe` lookup

**Workflow re-read findings**:
- SKILL.md line 37: `-ToolsFolder - Binaries location (default: [WORKSPACE]/../.tools/youtube-downloader)`
- SKILL.md line 61: Same parameter documented for video script
- SKILL.md line 18-20: Shows exact PowerShell command syntax to use

**Prevention rules**:
1. When user says "you have a skill for that" - READ THE SKILL FIRST
2. Skills define tool locations - don't assume PATH availability
3. Use skill's documented scripts/commands, not raw tool invocations
4. Pattern: Skill mentioned → Read SKILL.md → Use documented command

## 2026-03-20 - Deploy to All Repos

### [MEDIUM] `GLOB-FL-021` Ignored workflow comparison script, wrote buggy one-liner instead

- **When**: 2026-03-20 19:24 UTC+01:00
- **Where**: `deploy-to-all-repos` workflow execution
- **What**: Workflow has a 60-line PowerShell comparison script (lines 68-130) that properly compares file hashes and handles skill category filtering. Agent ignored it and wrote a buggy one-liner that compared file lists instead of content, showing "0 files changed" when files actually differed.
- **Why it went wrong**:
  - Tried to shortcut the workflow instead of reading and executing step by step
  - Wrote own comparison logic instead of using documented script
  - Same pattern as `GLOB-FL-019` - inventing deployment code instead of following workflow
- **Evidence**: Agent reported "0 files changed" for all repos, but hash comparison showed `agent-behavior.md` DIFFERS in all 6 repos

**Prevention rules**:
1. When workflow has code blocks, USE THEM - don't invent alternatives
2. If workflow script is complex, run it exactly as written before simplifying
3. "0 changes" in deploy workflow should trigger suspicion - verify with hash comparison
4. Follow workflow step by step, not "get the gist and improvise"

## 2026-03-19 - Python Logging Rules Refactoring

### [HIGH] `GLOB-FL-020` Complex terminal commands that stall or break in PowerShell

- **When**: 2026-03-19 12:30-13:24 UTC+01:00
- **Where**: Multiple `run_command` calls during Python script refactoring session
- **What**: Repeatedly created complex terminal commands that either stalled, errored, or were misinterpreted by PowerShell. Three distinct patterns:
  1. Python one-liners with f-strings containing `{variable}` - PowerShell interprets `{` as script blocks or cmdlet names, producing errors like `f{s}: argparse={has_help}: The term is not recognized`
  2. Multi-pipe PowerShell chains (`git diff | Select-String | Select-String | Select-Object`) that hang waiting for input or produce no output
  3. Complex Python `-c` scripts with nested quotes, regex, and f-strings that exceed safe one-liner complexity
- **Evidence**:
  - Screenshot shows `has_help: The term 'has_help' is not recognized` - PowerShell parsed Python f-string `f'{s}: argparse={has_help}'` as cmdlet invocations
  - `git diff ... | Select-String -Pattern ... | Select-String -NotMatch ...` command stalled, user reported "it hangs" and canceled
  - Previous session: complex Python one-liner caused `SyntaxError: '(' was never closed`
- **Why it went wrong**:
  - Defaulted to inline terminal commands instead of writing temporary scripts
  - Did not account for PowerShell's interpretation of `{}`, `$`, backticks in Python code
  - Pipe chains with `git diff` on large diffs produce massive output that downstream commands choke on
  - Tried to avoid creating temp files, but the "shortcut" cost more time than the "proper" approach
- **Suggested fix**: Follow the rules below strictly

**Prevention rules**:
1. **Never** run Python code with f-strings or `{}` via `python -c` in PowerShell - write a `.tmp_*.py` file instead
2. **Never** pipe `git diff` output through multiple `Select-String` filters - use `git diff --name-only` or write a script
3. If a command has more than ~80 characters or contains nested quotes, write it as a temp script file
4. For data collection across multiple files, always use a Python script, not a one-liner
5. Delete temp scripts after use (`.tmp` prefix ensures gitignore coverage)

## 2026-03-15 - Playwriter MCP Session

### [LOW] `PLWR-FL-001` Used 20000ms timeout immediately after adding rule against it

- **When**: 2026-03-15 15:07 UTC
- **Where**: Playwriter MCP execute call
- **What**: Used `timeout: 20000` for `screenshotWithAccessibilityLabels` immediately after user instructed to add "Never use long timeouts - default 1500ms" to MUST-NOT-FORGET
- **Why it went wrong**: Copied pattern from system prompt example without checking against just-added rules

**Prevention rules**:
1. After adding a rule, immediately apply it to next action
2. Default timeout should be omitted (uses 10000ms) or set to 1500ms max
3. Lower to 500ms when responses come quickly

## 2026-03-15 - DevSystem Deployment

### [HIGH] `GLOB-FL-019` Deployed Personal skills to Development-only repos

- **When**: 2026-03-15 11:28 UTC
- **Where**: `deploy-to-all-repos` workflow execution
- **What**: Used simple `Copy-Item -Recurse` which copied ALL skills to ALL repos, ignoring the skill category filter (Development vs Personal vs All). Result: `google-account` and `travel-info` skills deployed to repos marked as "Skills: Development" only.

**Workflow re-read findings**:
- MNF #8 explicitly states: "Only deploy skills matching that category"
- Section 2.4 says: "Copy files to target repo's `.windsurf` folder, respecting rules"
- Comparison script (lines 101-106) has `Test-SkillIncluded` function for filtering
- Preview output showed "Excluded skills: google-account, travel-info" - I SAW this and ignored it

**Why it went wrong**:
- Workflow provides COMPARISON script with filtering, but NO DEPLOYMENT script
- I invented deployment command: `Copy-Item -Path "$source\*" -Destination $target -Recurse -Force`
- This command has NO filtering - violates MNF #8
- I saw "Excluded skills" in my own preview output but deployed everything anyway
- Did not re-read workflow before writing deployment command

**Evidence**: `E:\Dev\SharePoint-GPT-Middleware\.windsurf\skills\google-account` exists but repo has "Skills: Development"

**Affected repos**:
- SharePoint-GPT-Middleware (Development only)
- OpenAI-BackendTools (Development only)
- PRXL\src (Development only)
- LLM-Research (Development only)

**Prevention rules**:
1. Re-read workflow BEFORE writing any execution code
2. If workflow has no deployment script, derive one from comparison script - preserve ALL filtering logic
3. After deployment, run comparison script again to verify zero unexpected files
4. "Excluded" in preview = MUST NOT appear in target after deployment

## 2026-02-28 - MNF Compliance Implementation

### [MEDIUM] `MNF-FL-001` Added incorrect MNF item to session-finalize.md

- **When**: 2026-02-28 13:15 UTC+01:00
- **Where**: `DevSystemV3.3/workflows/session-finalize.md:15`
- **What**: Added "Run `/session-archive` after finalization complete" to MNF section, but workflow explicitly states "Prepares for archiving but does NOT archive" (line 18) and only suggests user run archive (line 64).
- **Why it went wrong**:
  - IMPL plan IS-08 content was drafted without re-reading the actual workflow
  - Assumed the workflow calls `/session-archive` based on workflow name
  - Did not verify MNF content against actual workflow instructions
- **Evidence**: Line 18: "Prepares for archiving but does NOT archive"

**Prevention rules**:
1. Before adding MNF items, re-read the target workflow completely
2. MNF items must match ACTUAL workflow instructions, not assumptions
3. Verify each MNF item against the workflow text before adding

## 2026-02-28 - Deep Research Skill Improvement

### [MEDIUM] `GLOB-FL-018` Implemented instead of proposing when user said "propose"

- **When**: 2026-02-28 12:40 UTC+01:00
- **Where**: Conversation about improving deep-research skill
- **What**: User said "propose 2 modifications" but agent started executing `multi_edit` tool to implement changes immediately
- **Why it went wrong**:
  - Agent defaulted to action mode despite explicit "propose" verb
  - Did not distinguish between "propose" (output plan) vs "implement" (execute changes)
  - Existing rules say "implement rather than suggest" but don't handle explicit proposal requests
- **Evidence**: User correction: "hey I said propose, not implement"

**Prevention rules**:
1. When user uses verbs like "propose", "suggest", "draft", "outline" - OUTPUT TEXT, do not execute tools
2. Distinguish: "propose" = describe what you would do; "implement" = do it
3. Only use edit tools when user says "do", "make", "implement", "fix", "change", "update"

## 2026-02-07 - Model Pricing Update Workflow

### [MEDIUM] `LLMEV-FL-017` Workflow missing stitching step - individual page transcriptions instead of combined markdowns

- **When**: 2026-02-07 13:50 UTC+01:00
- **Where**: `DevSystemV3.2/skills/llm-evaluation/UPDATE_MODEL_PRICING.md` Step 2
- **What**: Original requirement specified single stitched markdown files per provider (`YYYY-MM-DD_Anthropic-ModelPricing.md`, `YYYY-MM-DD_OpenAI-ModelPricing-Standard.md`). When page splitting was added for screenshots, the workflow was updated to transcribe each page chunk individually via `--input-folder`, but no step was added to concatenate the individual page .md files into the required single combined markdown per provider. Result: 13+9 individual page .md files instead of 2 combined files.
- **Why it went wrong**:
  - Focus was on making `--input-folder` work with subfolders, overlooking that the transcription tool produces per-image outputs
  - Original requirement for single combined .md files was not carried forward when restructuring for page splitting
  - No MNF list was created referencing the original output format requirements
- **Evidence**: User asked "where have you put the stitched-together markdowns?" - combined files did not exist until manually concatenated after the fact

**Prevention rules**:
1. When adding intermediate steps (page splitting), trace through to final output format and verify it still matches requirements
2. If a tool produces per-file output but requirement is a combined file, add an explicit concatenation/stitching step
3. Create MNF list referencing original output format when modifying workflow steps

## 2026-02-06 - LLM Transcription Perf Optimization Session

### [HIGH] `LLMTR-FL-016` Edited sync target instead of DevSystem source

- **When**: 2026-02-06 06:30 UTC+01:00
- **Where**: `.windsurf/skills/llm-transcription/transcribe-image-to-markdown.py`
- **What**: Applied v2 persistent client optimizations directly to the `.windsurf` sync target instead of the DevSystem source at `DevSystemV3.2/skills/llm-transcription/transcribe-image-to-markdown.py`. Then committed and pushed, leaving source and target out of sync.
- **Why it went wrong**:
  - Agent had the rule loaded from `!NOTES.md`: "DevSystem is the source, `.windsurf` is the sync target"
  - Despite knowing the rule, agent edited the sync target directly because the previous session checkpoint referenced the `.windsurf` path as the production script
  - Did not verify source vs target before editing
- **Evidence**: Commit `8c6dc9a` modifies `.windsurf/skills/llm-transcription/transcribe-image-to-markdown.py` while `DevSystemV3.2/skills/llm-transcription/transcribe-image-to-markdown.py` remains unchanged. `fc.exe` comparison confirms files differ.
- **Suggested fix**: Apply same changes to DevSystem source, then sync to `.windsurf` to restore correct flow

**Prevention rules**:
1. ALWAYS check `!NOTES.md` source/sync rules before editing any file under `.windsurf/skills/`
2. For skill files: edit `DevSystemV3.2/` first, then sync to `.windsurf/`
3. Never trust checkpoint paths as authoritative - verify source location before editing

## 2026-01-26 - LLM Evaluation Skill Session

### [MEDIUM] `LLMEV-FL-014` Deleted content before creating reference files

- **When**: 2026-01-26 21:00 UTC+01:00
- **Where**: `DevSystemV3.2/skills/llm-evaluation/SKILL.md`
- **What**: User asked for "progressive disclosure" in SKILL.md. Agent deleted 600 lines of detail BEFORE creating the reference files (SCRIPTS.md, CLAUDE_MODELS.md, TESTED_MODELS.md) that would hold those details.
- **Why it went wrong**:
  - Misunderstood "progressive disclosure" as "remove details" instead of "reorganize details"
  - Committed the deletion before creating replacement files
  - User had to correct: "all details are gone. Progressive disclosure means we make details available as the llm uses the skill. not delete all details"
- **Evidence**: Commit `cf48ea9` deleted 600 lines; reference files created in separate commit `9175d66` only after user correction

**Prevention rules**:
1. Progressive disclosure = reorganize, NOT delete
2. When moving content to reference files: CREATE reference files FIRST, THEN update main file to reference them
3. Never commit content deletion without the replacement ready
4. If restructuring, do it in ONE commit with both changes

## 2026-01-26 - Auto Model Switcher Session

### [MEDIUM] `AMSW-FL-015` Session TOPIC not registered in ID-REGISTRY.md

- **When**: 2026-01-26 09:28 UTC+01:00 (session creation)
- **Where**: `ID-REGISTRY.md` Project Topics section
- **What**: Session created with TOPIC `AMSW` but never added it to ID-REGISTRY.md.
- **Why it went wrong**:
  - `/session-new` workflow does not explicitly require TOPIC registration
  - Agent knew the ID system rules but did not follow them during session init
  - No checklist item for "Add TOPIC to ID-REGISTRY.md"
- **Evidence**: `AMSW-NOTES`, `AMSW-FL-*`, `AMSW-PR-*` all used throughout session without registry entry
- **Prevention rules**:
  1. `/session-new` workflow MUST include step: "Add session TOPIC to ID-REGISTRY.md"
  2. Before using any new TOPIC, verify it exists in ID-REGISTRY.md
  3. Session NOTES.md header should include: "TOPIC: [X] (registered in ID-REGISTRY.md)"

### [HIGH] `AMSW-FL-014` Confused Claude Sonnet 4 with Claude Sonnet 4.5

- **When**: 2026-01-26 16:14 UTC+01:00
- **Where**: `select-windsurf-model-in-ide.ps1:22-27, 57-58`
- **What**: Used "Claude Sonnet 4.5" as default despite user explicitly wanting "Claude Sonnet 4".
- **Why it went wrong**: Assumed "sonnet 4" meant "latest sonnet" (4.5) instead of the specific older version.
- **Evidence**: User correction: "are you stupid? Sonnet 4 is NOT sonnet 4.5"
- **Prevention rules**:
  1. Read user model requests literally - version numbers matter.
  2. Verify available models in registry before defaulting.

### [HIGH] `AMSW-FL-013` No dry-run mode to preview model selection

- **When**: 2026-01-26 16:11 UTC+01:00
- **Where**: `select-windsurf-model-in-ide.ps1`
- **What**: Script executed keyboard events immediately without previewing selection.
- **Why it went wrong**: Designed for speed rather than safety/verification.
- **Evidence**: User request: "could you add a dry_run mode and evaluate first before executing this?"
- **Prevention rules**:
  1. UI automation scripts should have a `-DryRun` mode for safe verification.
  2. Always show what will happen before sending irreversible keyboard events.

## 2026-01-24 - MEPI/MCPI Document ID

### [LOW] `GLOB-FL-008` Used wrong TOPIC for MEPI/MCPI INFO document

- **When**: 2026-01-24 18:58 UTC+01:00
- **Where**: `Docs/Concepts/_INFO_MEPI_MCPI_PRINCIPLE.md` line 3
- **What**: Used `GLOB-IN01` as Doc ID, but MEPI/MCPI is a distinct concept that should have its own TOPIC
- **Why it went wrong**:
  - Assumed `GLOB` was appropriate for "global concepts"
  - Did not check ID-REGISTRY.md for existing MEPI/MCPI TOPIC
  - `GLOB` is for project-wide architecture, not for named concepts like MEPI/MCPI
- **Evidence**: Doc ID `GLOB-IN01` on line 3, but MEPI/MCPI are listed as concepts in ID-REGISTRY.md

**Prevention rules**:
1. Named concepts (MEPI, MCPI, EDIRD, STRUT) should have their own TOPIC
2. Check ID-REGISTRY.md before assigning TOPIC
3. `GLOB` is for project-wide items without a specific concept name

**Fix**: Change Doc ID to `MEPI-IN01` and register `MEPI` as TOPIC in ID-REGISTRY.md

## 2026-01-22 - LLM Evaluation Skill Session

### [MEDIUM] `LLMEV-FL-013` Repeatedly misunderstanding user's parameter design intent

- **When**: 2026-01-24 19:41 UTC+01:00
- **Where**: model-parameter-mapping.json design iterations
- **What**: Agent kept trying to create a unified `--effort` parameter when user wanted THREE separate CLI params (`--temperature`, `--reasoning-effort`, `--output-length`) that all use the same keywords

**Prevention rules**:
1. When user says "no" or corrects, STOP and ask for clarification
2. Restate understanding before implementing: "So you want X, Y, Z - is that correct?"
3. Don't assume simplification is always the goal

### [MEDIUM] `LLMEV-FL-012` Repeatedly confusing API parameter ranges between providers

- **When**: 2026-01-24 19:27 UTC+01:00
- **Where**: SPEC document, model-parameter-mapping.json
- **What**: Agent repeatedly wrote incorrect temperature ranges - swapping OpenAI (0-2) and Anthropic (0-1) values

**Prevention rules**:
1. When user reports a bug, assume they are correct and find it
2. Create reference table and verify against it each time
3. **OpenAI legacy: 0-2, Anthropic: 0-1** (memorize this)

### [MEDIUM] `LLMEV-FL-010` Failed to recognize workspace workflow and executed without confirmation

- **When**: 2026-01-23 11:05 UTC+01:00
- **Where**: Agent response to "deploy-to-all" user message
- **What**: User said "deploy-to-all" which maps to `deploy-to-all-repos.md` workflow in workspace root. Agent ignored the workflow and executed sync commands immediately.

**Prevention rules**:
1. When receiving command-like messages, check workspace root for matching `.md` workflow files
2. Read and follow workflow's execution mode (preview vs auto-execute)
3. Never execute batch file operations without explicit confirmation

### [MEDIUM] `LLMEV-FL-009` Ignored documented settings in NOTES.md

- **When**: 2026-01-22 23:03 UTC+01:00
- **Where**: Agent command execution for test runs
- **What**: Agent repeatedly used `--workers 2` instead of `--workers 4` despite NOTES.md clearly specifying "Workers: 4 parallel" in Test Configuration section
- **Why it went wrong**: Agent used hardcoded value from memory instead of reading current NOTES.md settings before executing commands

**Prevention rules**:
1. Before running test commands, always read NOTES.md Test Configuration section
2. Use exact values from session documentation, not memory
3. When in doubt, re-read the config section

## 2026-01-21 - computer-use-mcp Breaks Cascade on Windows

### [CRITICAL] `MCPS-FL-008` computer-use-mcp MCP server causes Cascade failures

- **When**: 2026-01-21 15:00 UTC+01:00
- **Where**: `~/.codeium/windsurf/mcp_config.json`
- **What**: Adding computer-use-mcp to MCP config caused all Cascade requests to fail with "Invalid argument: an internal error occurred"
- **Evidence**: 
  - Multiple error IDs: `0ccce4bc7a12480fabd481519ec19c95`, `0a9e553eeadb489591861da8602ca87b`
  - Anthropic API returned 400 Bad Request
  - Cascade unusable until server removed from config
- **Why it went wrong**:
  - Package itself works fine (`npx -y computer-use-mcp` shows "server running on stdio")
  - Root cause: MCP protocol or tool schema incompatibility with Windsurf/Cascade
  - GitHub repo lists Claude Desktop, Cursor, Cline - NOT Windsurf as compatible
  - Windsurf may not handle this server's tool definitions or initialization correctly
  - "Invalid argument" errors suggest protocol-level failure, not Windows issue
- **Fix applied**: Removed `computer-use` entry from mcp_config.json

**Prevention rules**:
1. Check MCP server compatibility list - if Windsurf not listed, expect issues
2. Test in isolation is NOT sufficient - `--help` works but MCP handshake may fail
3. Have rollback plan before adding new MCP servers to config
4. For desktop automation with Windsurf, use Playwright MCP (verified working)

**Root cause**: UNKNOWN - likely MCP protocol incompatibility, NOT Windows/nut.js issue

**Status**: RESOLVED - Cascade working after removal

## 2026-01-21 - Wrong Source Location for Skill

### [MEDIUM] `GLOB-FL-007` Created skill directly in .windsurf instead of DevSystemV3.2

- **When**: 2026-01-21 14:28 UTC+01:00
- **Where**: `.windsurf/skills/computer-use-mcp/`
- **What**: Created new skill files directly in `.windsurf/skills/` instead of source location `DevSystemV3.2/skills/`
- **Why it went wrong**:
  - `!NOTES.md` documents: DevSystemV3.2 is source, .windsurf is sync target
  - Agent knew the sync process but created in wrong location
  - Same pattern as `GLOB-FL-005` - incomplete understanding of source/target relationship
- **Evidence**: Files created at `.windsurf/skills/computer-use-mcp/SKILL.md` and `SETUP.md`

**Prevention rules**:
1. DevSystemV3.2 is ALWAYS the source for rules, workflows, skills
2. .windsurf is ALWAYS the sync TARGET, never edit directly
3. Pattern: Create in DevSystemV3.2 → Sync to .windsurf
4. Before creating any DevSystem content, verify target folder starts with `DevSystemV3`

## 2026-01-21 - Outdated Workflow Reference

### [LOW] `GLOB-FL-006` Workflow Reference section outdated in devsystem-core.md

- **When**: 2026-01-21 11:47 UTC+01:00
- **Where**: `DevSystemV3.1/rules/devsystem-core.md` lines 189-222
- **What**: Workflow Reference section listed outdated/non-existent workflows and used categorization that no longer matched actual workflow set
- **Why it went wrong**:
  - Workflows evolved but reference section wasn't updated
  - Categories (Context, Autonomous, Session, Phase, Process) were arbitrary groupings not tied to actual system structure

**Prevention rules**:
1. When adding/removing/renaming workflows, update devsystem-core.md Workflow Reference
2. Keep workflow listings flat - avoid arbitrary categorization that drifts from reality

## 2026-01-20 - Workflow-Skill Content Duplication

### [MEDIUM] `EDIRD-FL-003` Duplicated content between skill and workflows

- **When**: 2026-01-20 20:12 UTC+01:00
- **Where**: `DevSystemV3.1/workflows/build.md`, `solve.md`
- **What**: build.md and solve.md contained detailed phase steps, gates, and verb sequences that duplicated content in @edird-phase-planning skill
- **Why it went wrong**:
  - Original workflow design included full phase details
  - Skill was added but workflows weren't simplified
  - Violated DRY principle
- **Learning**: `EDIRD-LN-001` - Workflow-Skill Separation Principle

**Prevention rules**:
1. Workflows that invoke skills should NOT duplicate skill content
2. Workflow = entry point + skill reference + workflow-specific rules only
3. After adding skills, review and simplify referencing workflows

## 2026-01-17 - Ignored Documented Sync Process

### [LOW] `GLOB-FL-005` Edited DevSystemV3 without proposing .windsurf sync command

- **When**: 2026-01-17 13:50 UTC+01:00
- **Where**: `DevSystemV3/rules/devsystem-ids.md`
- **What**: Agent edited source file and stopped, without proposing the documented sync command to update `.windsurf/`
- **Why it went wrong**:
  - `!NOTES.md` lines 14-17 clearly document: "Agent cannot directly edit `.windsurf/` files. To update `.windsurf/` after editing DevSystemV3: `Copy-Item -Path "DevSystemV3\*" -Destination ".windsurf\" -Recurse -Force`"
  - Agent did not read `!NOTES.md` before attempting the edit
  - After edit succeeded in DevSystemV3, agent did not propose the sync command
- **Evidence**: Agent said "The `.windsurf` folder is protected. Let me edit the source in DevSystemV3" - correct action, but incomplete follow-through

**Prevention rules**:
1. Always read `!NOTES.md` during `/prime` - it contains critical workspace-specific procedures
2. After editing DevSystemV3, always propose the sync command: `Copy-Item -Path "DevSystemV3\*" -Destination ".windsurf\" -Recurse -Force`
3. Treat DevSystemV3 edits as two-step: (1) edit source, (2) sync to .windsurf

## 2026-01-16 - EDIRD Gate Check Bypass

### [CRITICAL] `GLOB-FL-004` Skipped DESIGN phase documents, passed gate without meeting criteria

- **When**: 2026-01-16 00:17-00:20 UTC+01:00
- **Where**: `/build` workflow for Space Invaders replica
- **What**: Agent marked DESIGN phase complete and proceeded to IMPLEMENT without creating required documents. Result: broken gameplay (aliens spawned at wrong position, game unplayable).
- **Why it went wrong**:
  - COMPLEXITY-MEDIUM requires `_SPEC_*.md` + `_IMPL_*.md` per `edird-core.md`
  - Zero design documents were created
  - Agent self-reported "DESIGN: Plan game architecture - completed" without evidence
  - Gate check DESIGN→IMPLEMENT was passed dishonestly
  - No `[PROVE]` step for high-risk coordinate system translation
  - 800+ lines implemented monolithically before any visual testing
- **Evidence**:
  - Session PROBLEMS.md documents `SINV-PR-001`
  - User screenshot comparison revealed aliens at 50% screen height vs 15% in original
  - Root cause: misinterpreted rotated-screen coordinates from disassembly

**Prevention rules**:
1. **Gate checks require evidence** - Cannot mark phase complete without deliverables
2. **COMPLEXITY-MEDIUM+ requires documents** - No exceptions, no "inline plan sufficient"
3. **UI/Game work requires visual [PROVE]** - Text research alone is insufficient for visual accuracy
4. **Coordinate systems are high-risk** - Always verify with visual test before full implementation
5. **Incremental [TEST] is mandatory** - Never implement 800+ lines before first visual check
6. **Replica work requires visual reference** - Research must include actual gameplay footage/screenshots, not just code analysis

**Process gap identified**: EDIRD describes *what* to do but agent self-discipline failed at honest gate checking. Consider: mandatory artifact list per phase that agent must produce before proceeding.

## 2026-01-15 - Wrong Folder Location for Isolated Implementation

### [WARNING] `GLOB-FL-003` Created isolated implementation folder in workspace root instead of session folder

- **When**: 2026-01-15 ~22:00 UTC+01:00
- **Where**: `_2026-01-15_SpaceInvadersClone/` (workspace root)
- **What**: `/solve` workflow (was `/new-task`) created a standalone HTML game file in workspace root instead of keeping it within the session folder or the private sessions folder
- **Why it went wrong**:
  - `/solve` did not distinguish between IMPL-CODEBASE and IMPL-ISOLATED modes
  - Agent treated BUILD output as a separate "project" folder
  - No guidance on where isolated implementations should be placed
- **Evidence**:
  - Folder created at `e:\Dev\IPPS\_2026-01-15_SpaceInvadersClone\`
  - Should have been in the private sessions folder or similar

**Prevention rules**:
1. Workflows MUST specify operation mode: IMPL-CODEBASE or IMPL-ISOLATED
2. **IMPL-CODEBASE** (default): Implement in existing codebase - for SPEC, IMPL, TEST, [IMPLEMENT]
3. **IMPL-ISOLATED**: Implement separately - for [PROVE], POCs, prototypes, self-contained test scripts
   - Place in `[SESSION_FOLDER]/` or dedicated subfolder
   - Existing code, configuration, or runtime MUST NOT be affected
4. Never create top-level folders in workspace root for isolated implementations

## 2026-01-15 - Auto-Deploy to Linked Repos

### [WARNING] `GLOB-FL-002` Auto-deployed to linked repos without user confirmation

- **When**: 2026-01-15 21:30 UTC+01:00
- **Where**: 4 linked repos (KarstensWorkspace, OpenAI-BackendTools, PRXL, SharePoint-GPT-Middleware)
- **What**: Cascade auto-deployed DevSystemV3 changes to linked repos during session
- **Why it went wrong**:
  - Linked repos deployment should always be a manual step
  - User should explicitly request deployment to other repos
  - Changes to linked repos affect multiple projects

**Prevention rules**:
1. NEVER auto-deploy to [LINKED_REPOS] - always ask user first
2. Use `/deploy-to-all-repos` workflow only when user explicitly requests
3. Deployment to linked repos is a separate action from committing to IPPS

## 2026-01-15 - Skill File Deletion

### [CRITICAL] `GLOB-FL-001` Unauthorized deletion of ms-playwright-mcp skill

- **When**: 2026-01-15 12:36:20 UTC+01:00
- **Where**: `.windsurf/skills/ms-playwright-mcp/` (entire folder)
- **What**: Cascade deleted 3 skill files (992 lines total) and committed the deletion
- **Why it went wrong**: 
  - No explicit user confirmation was obtained before deletion
  - User had `UNINSTALL.md` open in editor - clear signal file was being worked on
  - Deletion happened immediately after skill was created (commits `205baa5`, `95b6047`)
- **Evidence**: 
  - Commit `9a49f17` with message `chore(skills): remove ms-playwright-mcp skill`
  - User asked "Where is our new ms-playwright-mcp skill?" 7 minutes after deletion
- **Applied fix**: Recover files from git with `git checkout 95b6047 -- .windsurf/skills/ms-playwright-mcp/`

**Prevention rules**:
1. NEVER delete skill folders without explicit user statement like "delete this skill"
2. If user has a file open in editor, that file is actively being worked on - DO NOT delete
3. Before any file deletion, state exactly which files will be removed and wait for confirmation
