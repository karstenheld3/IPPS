#!/usr/bin/env python3
"""
test-ocr-gates.py - Regression tests for OCR benchmark gates.

Tests:
1. ocr_cell() output matches expected display strings for representative OCR objects.
2. Gate 5.5 provenance logic passes/fails for OpenOCR-only, FlowX-only, both,
   neither, and absent_reason cases.

Run: python test-ocr-gates.py
"""
import sys, os

import importlib.util

_update_model_inventory_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "update-model-inventory.py")
_spec = importlib.util.spec_from_file_location("update_model_inventory", _update_model_inventory_path)
_update_model_inventory = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_update_model_inventory)
ocr_cell = _update_model_inventory.ocr_cell


KNOWN_NON_TEXT = {"computer-use-preview", "gpt-image-1.5"}
OPENOCR_METRICS = {"quality", "quality_ci", "scans", "math", "tables", "columns",
                   "blank_page", "basics", "speed_s_per_page", "speed_route",
                   "cost_usd_per_page", "cost_basis"}
VALID_ABSENT_REASONS = {"openocr_not_measured", "flowx_not_measured", "both"}


def gate55_check(model):
  """Return list of problem strings for the model; empty list means pass."""
  retVal = []
  if model["model_id"] in KNOWN_NON_TEXT or model.get("status") == "retired":
    return retVal
  ocr = model.get("ocr")
  if not ocr:
    retVal.append(f"{model['model_id']}: missing ocr object")
    return retVal
  if not ocr.get("benchmark"):
    retVal.append(f"{model['model_id']}: ocr.benchmark missing")
  has_openocr = any(ocr.get(metric) is not None and ocr.get(metric) != ""
                    for metric in OPENOCR_METRICS)
  has_flowx = (ocr.get("flowx_latency_s") is not None and ocr.get("flowx_latency_s") != "") or \
              (ocr.get("flowx_mode") is not None and ocr.get("flowx_mode") != "")
  if not has_openocr and not has_flowx:
    if not ocr.get("absent_reason"):
      retVal.append(f"{model['model_id']}: absent_reason required when all metrics are null")
    elif ocr.get("absent_reason") not in VALID_ABSENT_REASONS:
      retVal.append(f"{model['model_id']}: absent_reason '{ocr['absent_reason']}' is not valid")
    return retVal
  if has_openocr:
    for field in ("measured_at", "rankings_snapshot", "source", "accessed"):
      if not ocr.get(field):
        retVal.append(f"{model['model_id']}: provenance field '{field}' missing despite non-null OpenOCR metrics")
  return retVal


def test_ocr_cell_cases():
  cases = [
    ({}, "-", "no OCR object"),
    ({"ocr": {}}, "-", "empty OCR object"),
    ({"ocr": {"benchmark": "openocr", "absent_reason": "both"}}, "-", "absent both sources"),
    ({"ocr": {"benchmark": "openocr", "scans": 62, "math": 0.0, "tables": 80,
              "columns": 81, "blank_page": 100, "basics": 99,
              "speed_s_per_page": 4.8, "cost_usd_per_page": 0.014,
              "cost_basis": "estimate", "flowx_latency_s": 2.6,
              "measured_at": "2026-12-07", "rankings_snapshot": "2026-12-07",
              "source": "https://open-ocr.com", "accessed": "2026-12-07"}},
     "Sc62 Ma0 Ta80 Co81 Bl100 Ba99 Sp480s $1.40* Fx260s", "full claude-opus-5-5-like cell"),
    ({"ocr": {"benchmark": "openocr", "scans": 0, "math": None, "tables": None,
              "columns": None, "blank_page": None, "basics": None,
              "speed_s_per_page": None, "cost_usd_per_page": None,
              "measured_at": "2026-12-07", "rankings_snapshot": "2026-12-07",
              "source": "https://open-ocr.com", "accessed": "2026-12-07"}},
     "Sc0", "zero score and null metrics omitted"),
    ({"ocr": {"benchmark": "openocr", "cost_usd_per_page": 0.00004}},
     "<$0.01", "cost below threshold"),
    ({"ocr": {"benchmark": "openocr", "cost_usd_per_page": 0.0004}},
     "$0.04", "cost below 10 cents keeps two decimals"),
    ({"ocr": {"benchmark": "openocr", "cost_usd_per_page": 0.009}},
     "$0.90", "cost just below $1 keeps trailing zero"),
    ({"ocr": {"benchmark": "openocr", "cost_usd_per_page": 0.1234}},
     "$12.34", "cost above $10 keeps two decimals"),
    ({"ocr": {"benchmark": "flowx", "flowx_latency_s": 1.5, "flowx_mode": "minimum_thinking"}},
     "Fx150s", "FlowX-only latency"),
  ]
  failures = []
  for model, expected, description in cases:
    actual = ocr_cell(model)
    if actual != expected:
      failures.append(f"ocr_cell case '{description}': expected '{expected}', got '{actual}'")
  return failures


def test_gate55_cases():
  cases = [
    ({"model_id": "claude-opus-5-5", "status": "available",
      "ocr": {"benchmark": "openocr", "scans": 62, "measured_at": "2026-12-07",
              "rankings_snapshot": "2026-12-07", "source": "https://open-ocr.com", "accessed": "2026-12-07"}},
     True, "OpenOCR-only with provenance"),
    ({"model_id": "gpt-5-4-pro", "status": "available",
      "ocr": {"benchmark": "flowx", "flowx_latency_s": 2.1, "flowx_mode": "minimum_thinking"}},
     True, "FlowX-only without OpenOCR provenance"),
    ({"model_id": "test-both", "status": "available",
      "ocr": {"benchmark": "openocr", "scans": 50,
              "measured_at": "2026-12-07", "rankings_snapshot": "2026-12-07",
              "source": "https://open-ocr.com", "accessed": "2026-12-07",
              "flowx_latency_s": 2.0, "flowx_mode": "minimum_thinking"}},
     True, "both sources with OpenOCR provenance"),
    ({"model_id": "test-neither", "status": "available",
      "ocr": {"benchmark": "openocr", "absent_reason": "both"}},
     True, "no metrics with valid absent_reason"),
    ({"model_id": "test-missing-reason", "status": "available",
      "ocr": {"benchmark": "openocr"}},
     False, "no metrics and no absent_reason"),
    ({"model_id": "test-bad-reason", "status": "available",
      "ocr": {"benchmark": "openocr", "absent_reason": "not_sure"}},
     False, "invalid absent_reason"),
    ({"model_id": "test-missing-provenance", "status": "available",
      "ocr": {"benchmark": "openocr", "scans": 50}},
     False, "OpenOCR metric without provenance"),
    ({"model_id": "gpt-5", "status": "retired",
      "ocr": {}},
     True, "retired model skipped"),
    ({"model_id": "computer-use-preview", "status": "available",
      "ocr": {}},
     True, "known non-text model skipped"),
  ]
  failures = []
  for model, should_pass, description in cases:
    problems = gate55_check(model)
    passed = len(problems) == 0
    if passed != should_pass:
      failures.append(f"Gate55 case '{description}': expected pass={should_pass}, got problems={problems}")
  return failures


def main():
  failures = test_ocr_cell_cases() + test_gate55_cases()
  if failures:
    print("FAIL:")
    for failure in failures:
      print(f"  - {failure}")
    sys.exit(1)
  print("OK: all OCR gate regression tests passed")


if __name__ == "__main__":
  main()
