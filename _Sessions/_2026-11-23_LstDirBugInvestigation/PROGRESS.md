# Session Progress

**Doc ID**: LSTDIRBUG-PROGRESS

## To Do

- (none - investigation complete)

## In Progress

- (none)

## Done

- [x] Searched workspace for any existing "LstDir" bug description (none found)
- [x] Reproduced `list_dir` vs `Get-ChildItem -Recurse -Force` count discrepancy on `_backup` (off-by-one, directory node not counted)
- [x] Formed and confirmed hypothesis: gitignored folders always report 0 recursive items
- [x] Confirmed with 3 independent cases: `.devin/skills/llm-tools/_download_gitignore` (5 files -> 0), its `PromptSystemV4.7` mirror (5 files -> 0), `!TerminalHangBench/_download_gitignore/venv` (1014 files -> 0)
- [x] Wrote investigation log `_LOG_LSTDIRBUG.md` and STRUT `_agentwork/__STRUT_LSTDIRBUG.md`
- [x] Registered `LSTDIRBUG` topic in `ID-REGISTRY.md`
- [x] Recorded caveat in workspace `NOTES.md` Terminal Hang Prevention "Known tool behavior" bullet list

## Tried But Not Used

- Patching `list_dir` tool behavior - not possible, it is a built-in IDE agent tool, not IPPS source code

## Progress Changes

**[2026-11-23 13:35]**
- Investigation complete, root cause confirmed and documented, no further action needed
