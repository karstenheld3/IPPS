# Session Problems

Populated by `/session-new` workflow. Tracks ALL problems to be addressed in this session.

**Doc ID**: MDLRGUP-MDLOCRBMK-PROBLEMS

**Purpose**: Comprehensive problem tracking - initial prompts, questions, feature requests, bugs, strange behavior, investigation topics. Everything that can be stated as a problem should be recorded here with a unique ID.

## Table of Contents

- [Open](#open)
- [Resolved](#resolved)
- [Deferred](#deferred)
- [Problems Changes](#problems-changes)

**What goes here:**
- Initial user requests (derived from large prompts in NOTES.md)
- Questions requiring investigation
- Feature requests and enhancements
- Bugs and defects discovered
- Strange behavior for later investigation
- Architectural concerns
- Performance issues

**What does NOT go here:**
- Failures and lessons learned (use FAILS.md)
- General context or decisions (use NOTES.md)
- Task execution status (use PROGRESS.md)

Track problems using ID format: `[TOPIC]-PR-[NNNN]`

## Open

- (none)

## Resolved

**MDLRGUP-MDLOCRBMK-PR-0001: Identify one OCR benchmark suitable for scoring vision models on document OCR**
- **History**: Added 2026-12-07 11:40; resolved 2026-12-07 16:36
- **Description**: Select an OCR benchmark, extend the model inventory with practical OCR scores, define image input guidance, and apply approved transcription settings.
- **Resolution**: OpenOCR supplies capability, speed, and price data; FlowX GAUGE supplies a latency cross-check. The generated `OCR` inventory column reads the registry `ocr` object. `transcribe.md` and `split-image-into-parts.py` implement the approved 6000 px / 200 px image splitting and retain 120 DPI for PDFs. Canonical and `.devin` tests pass with mirror parity.

## Deferred

- (none yet)

## Problems Changes

**[2026-12-07 16:36]**
- Resolved: MDLRGUP-MDLOCRBMK-PR-0001 (OpenOCR selection, generated OCR inventory column, and transcription implementation)

**[2026-12-07 11:40]**
- Added: MDLRGUP-MDLOCRBMK-PR-0001 (identify OCR benchmark)
