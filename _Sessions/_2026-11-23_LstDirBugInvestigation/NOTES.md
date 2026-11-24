# Session Notes

**Doc ID**: LSTDIRBUG-NOTES

## MUST-NOT-FORGET

- [PROMPTSYSTEM_FOLDER] is the source of truth. Never edit [AGENT_FOLDER] directly
- `list_dir` is a built-in IDE agent tool, not IPPS source code - no file in this repo can patch it

## Initial Request

````text
@[/session-load] E:\dev\IPPS\_Sessions\_2026-11-23_LstDirBugInvestigation\_agentwork

@[/investigate] bug
````

**Context**: Session folder existed with only an empty `_agentwork/` - no NOTES/PROGRESS/PROBLEMS, no bug description anywhere in the workspace (NOTES.md, PROBLEMS.md, FAILS.md, ID-REGISTRY.md, git log all checked, zero hits for "LstDir"). The bug topic was inferred from the session folder name and confirmed by testing the `list_dir` tool directly during the investigation (see `_LOG_LSTDIRBUG.md`).

## Session Info

- **Started**: 2026-11-23 13:18
- **Goal**: Find and document the `list_dir` ("LstDir") bug referenced only by this session's folder name
- **Operation Mode**: IMPL-ISOLATED (investigation only, no source code to patch - the bug is in the IDE's built-in tool)
- **Output Location**: `_LOG_LSTDIRBUG.md`, `_agentwork/__STRUT_LSTDIRBUG.md`, workspace `NOTES.md`

## Key Decisions

- **LSTDIRBUG-DD-01**: No bug description existed anywhere. Resolved via prompt analysis: tested the `list_dir` tool's own suspicious output observed earlier in the same turn (`_backup/ (9 items)`, `_download_gitignore/ (0 items)`) instead of asking the user. Per `agent-behavior.md` Attitude ("NEVER ask questions")

## Important Findings

- Two SEPARATE, independently proven mechanisms cause `list_dir`'s recursive "(N items)" count to read 0 - an earlier single-cause theory ("unanchored `.gitignore` pattern crosses the workspace boundary") was tested and REFUTED [see `_LOG_LSTDIRBUG.md` @I003.003, @I003.005]
- **Mechanism A**: any folder outside the active/open workspace root reports 0 for every subfolder, regardless of gitignore - proven on `E:\Dev\Delphios\knowledge` (25,064 real files, no `.git`, no `.gitignore` at all) [CONFIRMED, @I003.005]
- **Mechanism B**: a folder inside the workspace matching that workspace's `.gitignore` reports 0, cascading to nested subfolders - proven with 5- and 1014-file folders [CONFIRMED, @I001.006, @I001.008]
- `list_dir` still returns correct direct children when called directly on either kind of path - only the recursive count annotation shown in the PARENT listing is wrong [CONFIRMED]
- The exact internal formula is NOT fully proven: `rg --files` matched `list_dir` exactly on a non-gitignored folder (9=9) but was 1 off on a folder with a gitignored subfolder (486 vs 485) - recorded as an open, unexplained residual [INCONCLUSIVE, @I003.008]

## Topic Registry

**Global topics** (registered in ID-REGISTRY.md):
- `LSTDIRBUG` - `list_dir` tool recursive item count bug investigation

## Bug List

Format: `[TOPIC]-BG-NNNN` - Description - Status

- LSTDIRBUG-BG-0001 - `list_dir` recursive item count reports 0 for gitignored folders and their nested subfolders regardless of real content - Documented (external IDE tool, no source to patch; caveat recorded in workspace `NOTES.md`)
