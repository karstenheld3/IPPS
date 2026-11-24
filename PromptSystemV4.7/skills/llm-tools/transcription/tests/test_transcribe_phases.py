"""Transcription PDF phase tests (TC-17 to TC-22)."""

import importlib.util
import sys
import types
import unittest
from pathlib import Path
from types import SimpleNamespace

from _helpers import (
  assert_guard,
  assert_result,
  contract_lines,
  make_fixture_folder,
  remove_fixture_folder,
  run_unittest_main,
)

SCRIPT = Path(__file__).resolve().parent.parent / "transcribe-image-to-markdown.py"


def load_script():
  """Load the transcription script as a module without executing main()."""
  spec = importlib.util.spec_from_file_location("transcribe_script", str(SCRIPT))
  module = importlib.util.module_from_spec(spec)
  sys.modules["transcribe_script"] = module
  spec.loader.exec_module(module)
  return module


class TestPdfPhases(unittest.TestCase):
  """Stub-based tests for PDF prepare/run/finish phases."""

  tc_id = "TC-17"

  def setUp(self):
    self.script = load_script()
    self.fixture = make_fixture_folder(self._testMethodName)
    self.pdf_file = self.fixture / "report.pdf"
    self.pdf_file.write_text("fake pdf content", encoding="utf-8")
    self.working = self.fixture / "work"
    self.keys_file = self.fixture / ".api-keys.txt"
    self.keys_file.write_text("OPENAI_API_KEY=test\n", encoding="utf-8")
    self.poppler_folder = self.fixture / "poppler" / "Library" / "bin"
    self.poppler_folder.mkdir(parents=True)
    self.script.get_poppler_folder = lambda keys_file: self.poppler_folder

  def tearDown(self):
    remove_fixture_folder(self.fixture)

  def _args(self, phase="run", extra=None):
    values = {
      "input_pdf": self.pdf_file,
      "phase": phase,
      "working_folder": self.working,
      "keys_file": self.keys_file,
      "config_folder": None,
      "temp_folder": self.working / ".tmp",
      "model": "gpt-5.4-nano",
      "judge_model": "gpt-5.4-nano",
      "transcribe_prompt_file": None,
      "judge_prompt_file": None,
      "initial_candidates": 1,
      "min_score": 4.8,
      "max_refinements": 1,
      "workers": 48,
      "temperature": "medium",
      "reasoning_effort": "medium",
      "output_length": "medium",
      "force": False,
      "keep_temp": False,
    }
    if extra:
      values.update(extra)
    return SimpleNamespace(**values)

  def test_prepare_passes(self):
    """TC-17: prepare phase converts PDF and reports pages_converted OK."""
    self.tc_id = "TC-17"
    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"

    def fake_page_count(pdf_path, poppler_folder):
      return 3

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      for i in range(1, 4):
        (output_folder / f"report_page{i:03d}.jpg").write_text("jpg", encoding="utf-8")
      return 3

    self.script.pdf_page_count = fake_page_count
    self.script.convert_pdf = fake_convert

    exit_code = self.script.run_pdf_phase(self._args("prepare"))
    self.assertEqual(exit_code, 0)
    stdout = sys.stdout.getvalue() if hasattr(sys.stdout, "getvalue") else ""
    # Capturing stdout inside unittest is awkward; call directly with captured stdout
    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("prepare"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 0)
    lines = captured.splitlines()
    assert_guard(lines, "input_found", "OK", pages=3)
    assert_guard(lines, "pages_converted", "OK", expected=3, actual=3)
    assert_result(lines, passed=True, output=str(jpg_folder))

  def test_prepare_missing_pdf_fails(self):
    """TC-18: prepare phase fails input_found when PDF is missing."""
    self.tc_id = "TC-18"
    self.pdf_file.unlink()
    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("prepare"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1)
    lines = captured.splitlines()
    assert_guard(lines, "input_found", "FAIL", reason="file_not_found")
    assert_result(lines, passed=False)

  def test_prepare_zero_pages_fails(self):
    """TC-19: prepare phase fails input_found when PDF reports 0 pages."""
    self.tc_id = "TC-19"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 0
    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("prepare"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1)
    lines = captured.splitlines()
    assert_guard(lines, "input_found", "FAIL", reason="no_pages_or_encrypted")
    assert_result(lines, passed=False)

  def test_run_passes(self):
    """TC-20: run phase transcribes all pages and reports quality_scored OK."""
    self.tc_id = "TC-20"
    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"
    page_md_folder = self.working / "_agentwork" / "transcribe_report"

    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 2

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      for i in range(1, 3):
        (output_folder / f"report_page{i:03d}.jpg").write_text("jpg", encoding="utf-8")
      return 2
    self.script.convert_pdf = fake_convert

    def fake_process(worker_id, file_idx, total_files, image_path, output_path, args, api_keys, api_params, judge_api_params, provider, judge_provider, transcribe_prompt, judge_prompt, pricing, results_lock, temp_dir, keep_temp):
      output_path.parent.mkdir(parents=True, exist_ok=True)
      output_path.write_text("page text", encoding="utf-8")
      return {
        "final_score": 4.9,
        "total_input_tokens": 100,
        "total_output_tokens": 50,
        "total_cost_usd": 0.0,
      }
    self.script.process_single_image = fake_process

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("run"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 0)
    lines = captured.splitlines()
    assert_guard(lines, "pages_transcribed", "OK", expected=2, actual=2)
    assert_guard(lines, "quality_scored", "OK", min_score=4.8, failed_pages=0)
    assert_result(lines, passed=True, output=str(page_md_folder))

  def test_run_low_score_fails(self):
    """TC-21: run phase fails quality_scored when a page scores below threshold."""
    self.tc_id = "TC-21"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 2

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      for i in range(1, 3):
        (output_folder / f"report_page{i:03d}.jpg").write_text("jpg", encoding="utf-8")
      return 2
    self.script.convert_pdf = fake_convert

    def fake_process(worker_id, file_idx, total_files, image_path, output_path, args, api_keys, api_params, judge_api_params, provider, judge_provider, transcribe_prompt, judge_prompt, pricing, results_lock, temp_dir, keep_temp):
      output_path.parent.mkdir(parents=True, exist_ok=True)
      output_path.write_text("page text", encoding="utf-8")
      score = 4.5 if file_idx == 2 else 4.9
      return {"final_score": score}
    self.script.process_single_image = fake_process

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("run"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1)
    lines = captured.splitlines()
    assert_guard(lines, "quality_scored", "FAIL", failed_pages=1)
    assert_result(lines, passed=False)

  def test_finish_passes(self):
    """TC-22: finish phase stitches pages, byte-checks, and removes temps."""
    self.tc_id = "TC-22"
    page_md_folder = self.working / "_agentwork" / "transcribe_report"
    page_md_folder.mkdir(parents=True)
    for i in range(1, 3):
      (page_md_folder / f"page_{i:03d}.md").write_text(f"Page {i} content", encoding="utf-8")
    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"
    jpg_folder.mkdir(parents=True)

    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 2
    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("finish"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 0, f"captured stdout:\n{captured}")
    lines = captured.splitlines()
    assert_guard(lines, "pages_transcribed", "OK", expected=2, actual=2)
    assert_guard(lines, "stitch_complete", "OK")
    assert_guard(lines, "temp_removed", "OK")
    assert_result(lines, passed=True, output=str(self.pdf_file.parent / "_markdown" / "report.md"))
    self.assertFalse(jpg_folder.exists())
    self.assertFalse(page_md_folder.exists())

  def test_run_resume_skips_existing(self):
    """TC-23: run phase skips existing non-empty page files."""
    self.tc_id = "TC-23"
    page_md_folder = self.working / "_agentwork" / "transcribe_report"
    page_md_folder.mkdir(parents=True)
    (page_md_folder / "page_001.md").write_text("existing page 1", encoding="utf-8")

    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 2

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      for i in range(1, 3):
        (output_folder / f"report_page{i:03d}.jpg").write_text("jpg", encoding="utf-8")
      return 2
    self.script.convert_pdf = fake_convert

    processed = []
    def fake_process(worker_id, file_idx, total_files, image_path, output_path, args, api_keys, api_params, judge_api_params, provider, judge_provider, transcribe_prompt, judge_prompt, pricing, results_lock, temp_dir, keep_temp):
      processed.append(file_idx)
      output_path.parent.mkdir(parents=True, exist_ok=True)
      output_path.write_text("new page", encoding="utf-8")
      return {"final_score": 4.9}
    self.script.process_single_image = fake_process

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("run"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 0, captured)
    self.assertEqual(processed, [2])
    self.assertEqual((page_md_folder / "page_001.md").read_text(encoding="utf-8"), "existing page 1")

  def test_run_force_reprocesses(self):
    """TC-24: run phase with --force reprocesses existing page files."""
    self.tc_id = "TC-24"
    page_md_folder = self.working / "_agentwork" / "transcribe_report"
    page_md_folder.mkdir(parents=True)
    (page_md_folder / "page_001.md").write_text("existing page 1", encoding="utf-8")

    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 1

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      (output_folder / "report_page001.jpg").write_text("jpg", encoding="utf-8")
      return 1
    self.script.convert_pdf = fake_convert

    def fake_process(worker_id, file_idx, total_files, image_path, output_path, args, api_keys, api_params, judge_api_params, provider, judge_provider, transcribe_prompt, judge_prompt, pricing, results_lock, temp_dir, keep_temp):
      output_path.parent.mkdir(parents=True, exist_ok=True)
      output_path.write_text("reprocessed page", encoding="utf-8")
      return {"final_score": 4.9}
    self.script.process_single_image = fake_process

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("run", {"force": True}))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 0, captured)
    self.assertEqual((page_md_folder / "page_001.md").read_text(encoding="utf-8"), "reprocessed page")

  def test_prepare_conversion_count_mismatch_fails(self):
    """TC-25: prepare phase fails pages_converted when JPG count mismatches."""
    self.tc_id = "TC-25"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 3

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      for i in range(1, 3):
        (output_folder / f"report_page{i:03d}.jpg").write_text("jpg", encoding="utf-8")
      return 2
    self.script.convert_pdf = fake_convert

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("prepare"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1, captured)
    lines = captured.splitlines()
    assert_guard(lines, "pages_converted", "FAIL", expected=3, actual=2)

  def test_run_missing_jpgs_fails(self):
    """TC-26: run phase fails when JPG folder does not match page count."""
    self.tc_id = "TC-26"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 3

    def fake_convert(pdf_path, output_folder, poppler_folder):
      output_folder.mkdir(parents=True, exist_ok=True)
      for i in range(1, 3):
        (output_folder / f"report_page{i:03d}.jpg").write_text("jpg", encoding="utf-8")
      return 2
    self.script.convert_pdf = fake_convert

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("run"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1, captured)
    lines = captured.splitlines()
    assert_guard(lines, "pages_converted", "FAIL", expected=3, actual=2)

  def test_finish_stitch_mismatch_keeps_temps(self):
    """TC-27: finish phase keeps intermediates when stitch byte check fails."""
    self.tc_id = "TC-27"
    page_md_folder = self.working / "_agentwork" / "transcribe_report"
    page_md_folder.mkdir(parents=True)
    (page_md_folder / "page_001.md").write_text("Page 1 content", encoding="utf-8")
    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"
    jpg_folder.mkdir(parents=True)

    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 1
    # Corrupt the byte check by writing a different file size behind the scenes
    original_stitch = self.script.stitch_pages
    def corrupt_stitch(page_folder, output_path):
      output_path.parent.mkdir(parents=True, exist_ok=True)
      output_path.write_text("corrupt output\nextra bytes", encoding="utf-8", newline="")
      return "corrupt output\nextra bytes", 1
    self.script.stitch_pages = corrupt_stitch

    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("finish"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1, captured)
    lines = captured.splitlines()
    assert_guard(lines, "stitch_complete", "FAIL")
    self.assertTrue(jpg_folder.exists())
    self.assertTrue(page_md_folder.exists())

  def test_finish_missing_page_files_fails(self):
    """TC-28: finish phase fails pages_transcribed when page files are missing."""
    self.tc_id = "TC-28"
    page_md_folder = self.working / "_agentwork" / "transcribe_report"
    page_md_folder.mkdir(parents=True)
    (page_md_folder / "page_001.md").write_text("Page 1 content", encoding="utf-8")
    jpg_folder = self.working / "_agentwork" / ".tmp_jpg_report"
    jpg_folder.mkdir(parents=True)

    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 2
    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      exit_code = self.script.run_pdf_phase(self._args("finish"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    self.assertEqual(exit_code, 1, captured)
    lines = captured.splitlines()
    assert_guard(lines, "pages_transcribed", "FAIL", expected=2, actual=1)

  def test_contract_line_format(self):
    """TC-77/TC-78: contract lines follow expected format."""
    self.tc_id = "TC-77"
    self.script.pdf_page_count = lambda pdf_path, poppler_folder: 0
    import io
    old_stdout = sys.stdout
    sys.stdout = io.StringIO()
    try:
      self.script.run_pdf_phase(self._args("prepare"))
    finally:
      captured = sys.stdout.getvalue()
      sys.stdout = old_stdout
    lines = captured.splitlines()
    self.assertTrue(any(line.startswith("GUARD: ") for line in lines))
    self.assertTrue(any(line.startswith("RESULT: ") for line in lines))
    parsed = contract_lines(lines)
    self.assertIn("input_found", parsed["guards"])


if __name__ == "__main__":
  run_unittest_main("Transcription PDF Phase Tests")
