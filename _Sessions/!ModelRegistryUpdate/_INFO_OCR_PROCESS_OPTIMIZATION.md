# INFO: OCR Benchmark Integration Process Optimization

**Doc ID**: MDLOCRBMK-IN11
**Goal**: Collect glitches and blockers from the 2026-12-07 OCR benchmark integration, then propose concrete optimizations to reduce friction and error rate in future benchmark integrations.
**Timeline**: Created 2026-12-07, Updated 1 times (2026-12-07 - 2026-12-07)

## Summary

- The 5-prompt OCR integration succeeded, but three avoidable bugs delayed Gate passage: an over-broad provenance check, a PowerShell numeric comparison bug, and fragile template edits against very long lines. [TESTED]
- The Python inventory renderer and the PowerShell Gate 9.4 verifier independently implement the same OCR cell format; this duplication is a recurring drift risk. [VERIFIED]
- `match-ocr-benchmarks.py` hard-codes expected source row counts and rewrites the whole registry, both of which will break as sources evolve. [VERIFIED]
- Gate 6 couples pricing date freshness to the registry update date, forcing unrelated pricing edits to satisfy a registry-only change. [VERIFIED]
- The long `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` has no automated consistency check for numbering, placeholders, or conditional prompt counts. [ASSUMED]
- Distribution to `.devin` is a separate manual step after verification, creating a skip risk. [VERIFIED]
- Data comes from [OpenOCR](https://open-ocr.com) rankings/engines/models and [FlowX](https://research.flowx.ai) GAUGE models; both sources update independently of this codebase. [VERIFIED]

```
OCR update pipeline and glitch locations

Fetch sources ──> Match to registry ──> Merge into registry ──> Regenerate inventory ──> Verify & distribute
   │                   │                       │                       │                       │
   │ Glitch 1.5        │ Glitch 1.4            │ Glitch 1.6            │ Glitch 1.3            │ Glitch 1.8
   │ hard-coded        │ duplicate renderer    │ full-file rewrite     │ long-line edits       │ manual step
   │ row counts        │ (Python + PowerShell) │                       │                       │
   ▼                   ▼                       ▼                       ▼                       ▼
source drift risk  format drift risk      diff noise risk         edit fragility         skip risk
```
Legend: OpenOCR = https://open-ocr.com, FlowX = https://research.flowx.ai; each glitch is detailed in Section 1.

## Table of Contents

1. [Glitches and Root Causes](#1-glitches-and-root-causes)
2. [Optimization Recommendations](#2-optimization-recommendations)
3. [Effort and Trade-offs](#3-effort-and-trade-offs)
4. [Next Steps](#4-next-steps)
5. [Sources](#5-sources)
6. [Document History](#6-document-history)

## 1. Glitches and Root Causes

### 1.1 Gate 5.5 treated FlowX metrics as OpenOCR metrics

Initial `Invoke-Gate55` required `measured_at`, `rankings_snapshot`, `source`, and `accessed` whenever **any** metric was non-null. `gpt-5.4-pro` has a `flowx_latency_s` value but no OpenOCR metrics, so the check failed.

Root cause: the provenance check did not distinguish OpenOCR metrics from FlowX metrics.
Fix: separate the metric sets; only OpenOCR metrics require OpenOCR provenance.
Prevention: encode the provenance rules per-source, not per-metric-aggregate.

### 1.2 PowerShell `0 -ne ''` evaluates to false

`Format-OcrCell` in `verify-and-distribute-registry.ps1` originally used:

```powershell
if ($null -ne $val -and $val -ne '') { ... }
```

For a registry value of `0.0`, PowerShell coerces the empty string to `0`, so `0 -ne ''` is `$false`. The verifier therefore dropped `Ma0`, `Ta0`, etc. from the recomputed cell and reported mismatches against the inventory.

Root cause: defensive `$val -ne ''` checks are unsafe with numeric values in PowerShell.
Fix: remove the string comparison; test only `$null -ne $val`.
Prevention: avoid mixing string and numeric comparisons; add a parity test between Python renderer and PowerShell verifier.

### 1.3 Long-template edits fail repeatedly

Updating `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` required multiple attempts because the file has very long single lines (>2000 characters) and the edit tool fails on exact-string mismatches. Line-ending normalization and truncation in read output made it hard to construct a matching `old_string`.

Root cause: the template stores entire prompt steps on one line, exceeding comfortable edit-tool limits.
Prevention: break prompt step descriptions into multiple shorter lines; add automated template validation; prefer targeted substring replacements at stable anchors.

### 1.4 OCR cell format is duplicated across Python and PowerShell

`update-model-inventory.py` has `ocr_cell()` and `verify-and-distribute-registry.ps1` has `Format-OcrCell()`. Both must round numbers, format cost with two decimals and `<$0.01`, and order tokens identically. Any future format change must be made in two languages and tested against the same examples.

Root cause: two authoritative renderers for one display rule.
Prevention: make the PowerShell verifier call a Python helper, or generate the expected cell from the registry with a shared Python script and cache it.

Inline source references: [OpenOCR](https://open-ocr.com) rankings and engines feed the capability scores; [FlowX](https://research.flowx.ai) GAUGE models feed the latency cross-check.

### 1.5 Hard-coded expected row counts in `match-ocr-benchmarks.py`

```python
EXPECTED_ROWS = {
  'openocr_rankings': 178,
  'openocr_engines': 217,
  'openocr_models': 189,
  'flowx_gauge_models': 190,
}
```

These counts will drift as benchmarks add or remove models and will cause the script to fail on an otherwise healthy fetch.

Root cause: exact-count assertions against third-party data.
Prevention: replace with a tolerance band or a minimum-row sanity check; log actual vs expected deltas in the report without failing.

### 1.6 Registry writer rewrites the entire JSON file

`match-ocr-benchmarks.py --write-registry` dumps the whole registry with `json.dumps(..., indent=2)`, then `format-model-registry.py` rewrites it again. This produces large diffs, risks key-order drift, and makes it hard to see what actually changed.

Root cause: no per-entry patch path for benchmark updates.
Prevention: add a registry patch function that updates only `ocr` objects and metadata, then run the formatter; diff the file before/after to confirm only intended keys changed.

Inline source references: [OpenOCR](https://open-ocr.com) and [FlowX](https://research.flowx.ai) are third-party sources whose row counts change independently of this codebase.

### 1.7 Gate 6 blocks on pricing date freshness

After the OCR merge, Gate 6 failed because `model-pricing.json` `last_updated` was still `2026-11-25` while the registry was `2026-12-07`. Pricing was intentionally not changed, but the gate treats the date mismatch as a failure.

Root cause: Gate 6 assumes every registry update also updates pricing.
Prevention: allow Gate 6 to pass when pricing data is unchanged, or decouple pricing date validation from registry date validation.

### 1.8 Distribution is a separate manual step

`verify-and-distribute-registry.ps1 -Mode Distribute` must be invoked explicitly after Gate 9.4 passes. Forgetting it leaves `.devin/skills/llm-tools/` stale.

Root cause: distribution is not chained to the final verification gate.
Prevention: add a `-AutoDistribute` switch to `Gate94`/`VerifyAll`, or make Prompt 8 the mandatory next step in the generated instance.

### 1.9 No automated template consistency check

The generated prompts instance depends on correct renumbering, placeholder resolution, and conditional prompt removal. Mistakes in the template are only caught when a generated prompt is executed.

Root cause: no linter for the prompt template.
Prevention: add a small validator script that checks every prompt marker, sequential numbering, unresolved `[PLACEHOLDER]` tokens, and that conditional references match the declared conditions.

## 2. Optimization Recommendations

### 2.1 Single source of truth for OCR cell rendering

Options:
1. **PowerShell calls Python** (recommended): `verify-and-distribute-registry.ps1` invokes a lightweight Python script that returns the expected OCR cell for a registry entry. One renderer, one test target.
2. **Shared test fixture**: keep both implementations but add a regression test that generates cells for all 124 models and asserts parity.

Why recommended: eliminates drift and makes format changes local to `update-model-inventory.py`.

### 2.2 Add a regression test for Gate 5.5 and Gate 9.4

Create `test-ocr-gates.py` that:
- Builds synthetic registry models with OpenOCR-only, FlowX-only, both, and neither metrics.
- Runs the Gate 5.5 logic and asserts pass/fail per case.
- Generates inventory rows and verifies `Format-OcrCell`/`ocr_cell` parity.

This would have caught glitches 1.1 and 1.2 before the first full run.

### 2.3 Replace exact row counts with tolerance bands

Change `match-ocr-benchmarks.py` to:
- Log actual vs expected counts.
- Fail only when actual is outside a configurable percentage band (e.g., +/- 10%) or below a hard minimum.
- Record deviations in the match report, not as fatal errors.

### 2.4 Make registry OCR merge non-destructive

Refactor `match-ocr-benchmarks.py --write-registry` to:
1. Read the canonical registry.
2. Update only `ocr` objects and metadata (`_version`, `_updated`, `_comment`).
3. Write with `format-model-registry.py`.
4. Assert via diff that no other model fields changed.

This reduces diff noise and prevents accidental overwrites.

### 2.5 Decouple Gate 6 from registry date

Modify `Invoke-Gate6` to:
- Compare `model-pricing.json` `last_updated` against the most recent price-affecting change, not the registry `_updated` date.
- Accept a `-PricingDate` override or skip the date check when the change set has no pricing changes.

### 2.6 Automate distribution after final Gate

Add an `-AutoDistribute` switch to `VerifyAll` that runs `Invoke-Distribute` only when all gates pass. Update the template to use this switch in Prompt 9, removing the separate Prompt 8 distribution step.

### 2.7 Add a prompt-template linter

Create `lint-prompt-template.py` that validates:
- Every `[  NN / TOTAL ]` marker is sequential and consistent.
- No unresolved `[PLACEHOLDER]` tokens remain after placeholder substitution.
- Conditional prompt references have matching condition definitions.
- No prompt body line exceeds a configured length (to keep edits tractable).

Run the linter in Prompt 1 before the generated instance is accepted.

### 2.8 Improve the OCR legend

Current legend text in `update-model-inventory.py` does not mention:
- `measured_at` and `rankings_snapshot` dates.
- The FlowX `minimum thinking` mode caveat.
- The undocumented meaning of `Ba` (basics score).

Update the legend string to include these items so the inventory is self-documenting.

## 3. Effort and Trade-offs

- **Single-source OCR cell renderer**
  - Effort: Low (one script + PowerShell call)
  - Risk: Changes Gate 9.4 runtime; must test on Windows
  - Priority: High
- **OCR gate regression test**
  - Effort: Low
  - Risk: None
  - Priority: High
- **Tolerant row-count checks**
  - Effort: Low
  - Risk: May miss broken source pages
  - Priority: Medium
- **Non-destructive registry merge**
  - Effort: Medium
  - Risk: Refactor `write_registry`
  - Priority: Medium
- **Decouple Gate 6 pricing date**
  - Effort: Medium
  - Risk: Needs design decision on what "fresh" means
  - Priority: Medium
- **Auto-distribute after VerifyAll**
  - Effort: Low
  - Risk: Increases blast radius of a bad run
  - Priority: Medium
- **Prompt-template linter**
  - Effort: Medium
  - Risk: May require template reformatting
  - Priority: Low
- **Expand OCR legend**
  - Effort: Trivial
  - Risk: None
  - Priority: Low

## 4. Next Steps

1. **Fix legend** in `update-model-inventory.py` and regenerate `MODEL_INVENTORY.md` (trivial, low risk).
2. **Implement single-source OCR cell renderer** by extracting `ocr_cell()` into a reusable Python module and calling it from `verify-and-distribute-registry.ps1`.
3. **Add `test-ocr-gates.py`** with synthetic cases for provenance and cell parity.
4. **Refactor `match-ocr-benchmarks.py` row counts** to use tolerance bands and report deltas.
5. **Write a SPEC or TASKS plan** for Gate 6 decoupling and auto-distribution if accepted.
6. **Run `/verify`** on the resulting changes.

## 5. Sources

**Internal analysis / tested code:**
- `MDLOCRBMK-IN11-SC-PS1-GATE55`: `verify-and-distribute-registry.ps1` lines 236-266 - initial Gate 5.5 over-broad provenance check and fix [TESTED]
- `MDLOCRBMK-IN11-SC-PS1-FORMAT`: `verify-and-distribute-registry.ps1` lines 269-297 - PowerShell `Format-OcrCell` and the `0 -ne ''` bug [TESTED]
- `MDLOCRBMK-IN11-SC-PY-RENDER`: `update-model-inventory.py` lines 116-143 - Python `ocr_cell()` implementation [TESTED]
- `MDLOCRBMK-IN11-SC-PY-MATCH`: `match-ocr-benchmarks.py` lines 1-584 - matcher and registry writer [TESTED]
- `MDLOCRBMK-IN11-SC-TEMPLATE`: `_PROMPTS_ModelInventoryUpdate_TEMPLATE.md` - long-line edit fragility [TESTED]

## 6. Document History

**[2026-12-07 14:30]**
- Fixed: Timeline format, added Unicode pipeline diagram, converted effort table to list, added inline source links.

**[2026-12-07 14:15]**
- Initial INFO document created from the 2026-12-07 OCR integration run.
