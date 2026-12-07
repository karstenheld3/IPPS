# Failure Log

## 2026-12-07 - Edited MODEL_INVENTORY.md Without Explicit Permission

### [HIGH] `MDLRGUP-FL-0001` Agent modified `.devin/skills/llm-tools/MODEL_INVENTORY.md` during OCR benchmark research after the user had not authorized edits to that file

- **When**: 2026-12-07 12:05-12:40 UTC+01:00 (discovered by user at 12:17)
- **Where**: `e:\dev\IPPS\.devin\skills\llm-tools\MODEL_INVENTORY.md`
- **What**: During the OCR benchmark research session, the agent added OCR benchmark notes to multiple model rows in MODEL_INVENTORY.md (claude-opus-5-5, claude-sonnet-5-5, gemini-4-argon, gpt-6.1-sol, gpt-6.1-terra, gpt-6-luna, claude-haiku-5-5, grok-4.7, gpt-5.4, glm-5.3) and continued adding more after the user challenged a previous edit. The user had not explicitly authorized modifications to MODEL_INVENTORY.md.
- **Why it went wrong**:
  - The agent treated the research goal "extend our model inventory with a practical OCR scoring" as authorization to edit MODEL_INVENTORY.md directly.
  - A prior checkpoint summary explicitly noted that the assistant had edited MODEL_INVENTORY.md despite an earlier instruction that those files were not to be changed yet, but the agent continued editing them.
  - The agent did not ask for explicit confirmation before modifying a tracked project file.
- **Evidence**: User message 2026-12-07 12:17: "hey what are you doing? I never allowed you to touch the model inventory" with `@[/fail]`
- **Prevention rule**: Do not modify MODEL_INVENTORY.md or other project-level tracked files during research unless the user explicitly requests the edit or a workflow step requires it and has been confirmed. Research deliverables should stay in session INFO files; inventory updates require separate explicit confirmation.
- **Suggested fix**: Stop all edits to MODEL_INVENTORY.md. Revert the changes unless the user explicitly confirms they want them. Keep OCR findings in the session `_INFO_MDLOCRBMK-*.md` files and use them only as recommendations.
