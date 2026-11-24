"""Re-serialize model-pricing.json to the canonical 1-line-per-model layout.

Layout:
  - Header keys (_pricing_tier, _context_window_k, last_updated) one per line
  - pricing: { openai: { ... }, ... } with each provider on its own line
  - Each model: one compact {"k": v, ...} line, 6-space indent
  - Nested long_context objects stay compact on the same model line
  - sources[]: one item per line (if present)

Usage:
  python format-model-pricing.py --pricing-file <path> [--check]
  --check: exit 1 if file is not already in canonical layout, write nothing
"""
import argparse
import json
import sys
from pathlib import Path


def dump_scalar(value):
  return json.dumps(value, ensure_ascii=False)


def dump_compact(obj):
  if isinstance(obj, dict):
    parts = [f"{json.dumps(k)}: {dump_compact(v)}" for k, v in obj.items()]
    return "{" + ", ".join(parts) + "}"
  if isinstance(obj, list):
    return "[" + ", ".join(dump_compact(v) for v in obj) + "]"
  return dump_scalar(obj)


def format_pricing(data: dict) -> str:
  lines = ["{"]

  # Header keys (preserve order, keep non-pricing, non-sources at top)
  header_order = ["_pricing_tier", "_context_window_k", "last_updated"]
  header_keys = [k for k in header_order if k in data]
  header_keys += [k for k in data if k not in header_keys and k not in ("pricing", "sources")]
  for i, k in enumerate(header_keys):
    comma = "," if i < len(header_keys) - 1 or "pricing" in data or "sources" in data else ""
    lines.append(f"  {json.dumps(k)}: {json.dumps(data[k], ensure_ascii=False)}{comma}")

  # pricing section
  if "pricing" in data:
    if header_keys:
      lines.append("  ")
    lines.append('  "pricing": {')
    providers = data["pricing"]
    for pi, (provider, models) in enumerate(providers.items()):
      lines.append(f'    "{provider}": {{')
      for mi, (model_id, model_data) in enumerate(models.items()):
        body = dump_compact(model_data)
        comma = "," if mi < len(models) - 1 else ""
        lines.append(f'      "{model_id}": {body}{comma}')
      provider_comma = "," if pi < len(providers) - 1 else ""
      lines.append(f'    }}{provider_comma}')
    sources_comma = "," if "sources" in data else ""
    lines.append(f'  }}{sources_comma}')

  # sources section
  if "sources" in data:
    if "pricing" in data:
      lines.append("  ")
    lines.append('  "sources": [')
    for i, source in enumerate(data["sources"]):
      comma = "," if i < len(data["sources"]) - 1 else ""
      lines.append(f'    {json.dumps(source, ensure_ascii=False)}{comma}')
    lines.append("  ]")

  lines.append("}")
  return "\n".join(lines) + "\n"


def main():
  parser = argparse.ArgumentParser(description="Format model-pricing.json to 1-line-per-model layout")
  parser.add_argument("--pricing-file", type=Path, required=True)
  parser.add_argument("--check", action="store_true", help="Verify only, exit 1 on mismatch")
  args = parser.parse_args()

  original_text = args.pricing_file.read_text(encoding="utf-8")
  data = json.loads(original_text)
  formatted = format_pricing(data)

  if json.loads(formatted) != data:
    print("ERROR: round-trip mismatch, aborting", file=sys.stderr)
    sys.exit(2)

  if args.check:
    if original_text == formatted:
      print(f"OK: {args.pricing_file} is in canonical layout")
      sys.exit(0)
    print(f"FAIL: {args.pricing_file} is not in canonical layout", file=sys.stderr)
    sys.exit(1)

  args.pricing_file.write_text(formatted, encoding="utf-8")
  model_count = sum(len(models) for models in data.get("pricing", {}).values())
  retVal = formatted.count("\n")
  print(f"Formatted {args.pricing_file}: {len(data.get('pricing', {}))} providers, {model_count} models, {retVal} lines")


if __name__ == "__main__":
  main()
