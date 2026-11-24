# Session Problems

**Doc ID**: LSTDIRBUG-PROBLEMS

## Open

(none)

## Resolved

**LSTDIRBUG-PR-0001: `list_dir` recursive item count reports 0 for gitignored folders** [DOCUMENTED 2026-11-23]
- **History**: Added 2026-11-23 13:18 (session start, bug topic inferred from session folder name only)
- **Description**: The "(N items)" recursive count `list_dir` shows for a subdirectory is always 0 when that folder (or an ancestor folder within it) matches the workspace `.gitignore` (e.g. `*_gitignore/`), regardless of actual content. Reproduced with folders holding 5 and 1014 real files. The defect propagates to nested subfolders of a gitignored folder. Direct `list_dir` calls into the gitignored path still return correct children - only the parent's recursive count annotation is wrong
- **Impact**: An agent reading a parent listing may wrongly conclude a gitignored folder (e.g. a `venv/`, `_download_gitignore/`) is empty and skip exploring it
- **Resolution**: No source file to patch - `list_dir` is a built-in IDE agent tool, not IPPS code. Caveat recorded in workspace `NOTES.md` Terminal Hang Prevention "Known tool behavior" bullet (same pattern as the existing `grep_search` unreliability note). Full evidence trail in `_LOG_LSTDIRBUG.md`

## Problems Changes

**[2026-11-23 13:35]**
- Added and resolved: LSTDIRBUG-PR-0001 (documented, no code fix possible)
