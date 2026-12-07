"""Test a vendor-aware token matcher: registry models against OpenOCR (rankings + engines) and FlowX OCR rows. Standard library only."""
import csv
import difflib
import json
import re
import sys
from pathlib import Path

SESSION_FOLDER = Path(__file__).resolve().parents[1]
CSV_FOLDER = Path(__file__).resolve().parent / 'output' / '2026-12-07'
REGISTRY_PATH = Path(r'e:\dev\IPPS\PromptSystemV4.7\skills\llm-tools\model-registry.json')
NON_TEXT = {'computer-use-preview', 'gpt-image-1.5', 'gpt-4o-image'}
SUGGEST_SCORE = 0.70


def read_csv(name: str) -> list:
  with (CSV_FOLDER / name).open('r', encoding='utf-8', newline='') as handle:
    return list(csv.DictReader(handle))


def token_set(text: str) -> frozenset:
  retVal = set(re.findall(r'[a-z0-9.]+', text.lower()))
  return frozenset(token.rstrip('.') for token in retVal)


def numeric_tokens(text: str) -> frozenset:
  retVal = frozenset(token for token in token_set(text) if any(character.isdigit() for character in token))
  return retVal


def drop_tokens(base: frozenset, drop: set) -> frozenset:
  retVal = frozenset(token for token in base if token not in drop)
  return retVal


def canonical_key(canonical_model_id: str) -> str:
  retVal = canonical_model_id.split('/', 1)[-1].lower()
  return retVal


def base_id(model_id: str) -> str:
  retVal = re.sub(r'-\d{8}$', '', model_id)
  return retVal


def load_vendor_tokens(registry_names: list) -> set:
  retVal = set()
  for text in registry_names:
    retVal |= token_set(text)
  return retVal


def load_candidates():
  flowx_candidates = {}
  for row in read_csv('flowx_gauge_models.csv'):
    if 'ocr.document' in row['task']:
      key = canonical_key(row['model'])
      flowx_candidates[key] = {'name': row['model'], 'latency_s': row['latency_s'], 'mode': row['mode'], 'tokens': token_set(row['model']), 'vendor_tokens': frozenset()}
  openocr_canonical = {}
  for row in read_csv('openocr_engines.csv'):
    key = canonical_key(row['canonical_model_id']) if row.get('canonical_model_id') else ''
    if not key:
      continue
    openocr_canonical[key] = {'name': row['name'], 'tokens': token_set(row['name']), 'vendor': row['provider'].lower(), 'vendor_tokens': token_set(row['provider'])}
  rankings_candidates = {}
  for row in read_csv('openocr_rankings.csv'):
    key = canonical_key(row['model'])
    rankings_candidates[key] = {'name': row['model'], 'tokens': token_set(row['model']), 'vendor': (row['vendor'] or '').lower(), 'vendor_tokens': token_set(row['vendor'] or ''),
      'route': row['route'], 'quality': row['quality'], 'quality_ci': row['quality_ci'], 'scans': row['scans'], 'math': row['math'],
      'tables': row['tables'], 'columns': row['columns'], 'speed': row['speed_s_per_page'], 'blank_page': row['blank_page'], 'basics': row['basics']}
  return flowx_candidates, openocr_canonical, rankings_candidates


def name_forms(model_id: str, name: str, vendor_tokens: set) -> list:
  forms, seen = [], set()
  for text in (name, model_id, base_id(model_id)):
    if not text:
      continue
    for form in (token_set(text), drop_tokens(token_set(text), vendor_tokens)):
      if form and form not in seen:
        forms.append(form)
        seen.add(form)
  return forms


def suggest(forms: list, candidates: dict, top: int = 3) -> list:
  scored = []
  for key, candidate in candidates.items():
    candidate_variants = [candidate['tokens'], drop_tokens(candidate['tokens'], candidate['vendor_tokens'])]
    candidate_strings = [' '.join(sorted(variant)) for variant in candidate_variants if variant]
    form_strings = [' '.join(sorted(form)) for form in forms if form]
    ratio = max(difflib.SequenceMatcher(None, form_string, candidate_string).ratio() for form_string in form_strings for candidate_string in candidate_strings)
    if ratio >= SUGGEST_SCORE:
      scored.append((ratio, key, candidate['name']))
  scored.sort(reverse=True)
  return [{'key': key, 'name': name, 'score': round(ratio, 3)} for ratio, key, name in scored[:top]]


def tier_match(forms: list, candidates: dict, vendor_tokens: set):
  for key, candidate in candidates.items():
    candidate_variants = [candidate['tokens'], drop_tokens(candidate['tokens'], candidate['vendor_tokens']), drop_tokens(candidate['tokens'], vendor_tokens)]
    for form in forms:
      for variant in candidate_variants:
        if variant and variant == form and numeric_tokens(' '.join(sorted(variant))) == numeric_tokens(' '.join(sorted(form))):
          return key
  return None


def match_model(model: dict, flowx_candidates: dict, openocr_canonical: dict, rankings_candidates: dict, vendor_tokens: set) -> dict:
  model_id, name, provider = model['model_id'], model.get('name', model['model_id']), model['provider'].lower()
  forms = name_forms(model_id, name, vendor_tokens)
  entry = {'model_id': model_id, 'enabled': model.get('enabled', False), 'provider': provider, 'status': model.get('status', '')}
  flowx_key = canonical_key(model_id) if canonical_key(model_id) in flowx_candidates else tier_match(forms, flowx_candidates, vendor_tokens)
  if flowx_key:
    entry['flowx'] = {'match': flowx_candidates[flowx_key]}
  else:
    entry['flowx_suggest'] = suggest(forms, flowx_candidates)
  engines_key = canonical_key(model_id) if canonical_key(model_id) in openocr_canonical else tier_match(forms, openocr_canonical, vendor_tokens)
  if engines_key:
    entry['openocr_engines'] = {'match': openocr_canonical[engines_key]}
  if 'openocr_engines' in entry:
    engines_match = entry['openocr_engines']['match']
    engines_forms = [engines_match['tokens'], drop_tokens(engines_match['tokens'], engines_match['vendor_tokens']), drop_tokens(engines_match['tokens'], vendor_tokens)]
    rankings_key = tier_match(engines_forms + forms, rankings_candidates, vendor_tokens)
    if rankings_key:
      entry['openocr_rankings'] = rankings_candidates[rankings_key]
  if 'openocr_engines' not in entry:
    entry['openocr_suggest'] = suggest(forms, openocr_canonical)
  return entry


def make_json_safe(value):
  if isinstance(value, frozenset):
    return sorted(value)
  if isinstance(value, dict):
    return {key: make_json_safe(item) for key, item in value.items()}
  if isinstance(value, list):
    return [make_json_safe(item) for item in value]
  return value


def main():
  registry = json.loads(REGISTRY_PATH.read_text(encoding='utf-8'))
  flowx_candidates, openocr_canonical, rankings_candidates = load_candidates()
  all_provider_names = [model['provider'] for model in registry['models']]
  all_provider_names += [candidate['vendor'] for candidate in openocr_canonical.values()]
  all_provider_names += [candidate['vendor'] for candidate in rankings_candidates.values()]
  vendor_tokens = load_vendor_tokens(all_provider_names)
  report = {'registry_version': registry['_version'], 'matches': [], 'unmatched_enabled': [], 'unmatched_other': []}
  for model in registry['models']:
    if model['model_id'] in NON_TEXT or model.get('status') == 'retired':
      continue
    entry = match_model(model, flowx_candidates, openocr_canonical, rankings_candidates, vendor_tokens)
    if 'flowx' not in entry and 'openocr_engines' not in entry:
      bucket = 'unmatched_enabled' if entry['enabled'] else 'unmatched_other'
      report[bucket].append(entry['model_id'])
    report['matches'].append(entry)
  with_flowx = sum(1 for entry in report['matches'] if 'flowx' in entry)
  with_openocr = sum(1 for entry in report['matches'] if 'openocr_engines' in entry)
  with_rankings = sum(1 for entry in report['matches'] if 'openocr_rankings' in entry)
  print(f"registry models evaluated: {len(report['matches'])}")
  print(f'flowx matched: {with_flowx} ; openocr engines matched: {with_openocr} ; rankings joined: {with_rankings}')
  enabled_total = sum(1 for entry in report['matches'] if entry['enabled'])
  enabled_with_any = sum(1 for entry in report['matches'] if entry['enabled'] and ('flowx' in entry or 'openocr_engines' in entry))
  enabled_both = sum(1 for entry in report['matches'] if entry['enabled'] and 'flowx' in entry and 'openocr_engines' in entry)
  print(f'enabled models: {enabled_total}, with any OCR data: {enabled_with_any}, with both sources: {enabled_both}')
  print(f"unmatched enabled ({len(report['unmatched_enabled'])}): {report['unmatched_enabled']}")
  print(f"unmatched other: ({len(report['unmatched_other'])})")
  for probe in ('gpt-6-luna', 'claude-opus-5-5', 'gemini-4-argon', 'gpt-6.1-sol'):
    for entry in report['matches']:
      if entry['model_id'] == probe:
        probe_view = {}
        for key, value in entry.items():
          if key.endswith('suggest'):
            probe_view[key] = value[:1]
          elif key in ('flowx', 'openocr_engines'):
            probe_view[key] = value['match']['name']
          elif key == 'openocr_rankings':
            probe_view[key] = {'name': value['name'], 'quality': value['quality'], 'speed': value['speed']}
          elif key in ('model_id', 'enabled'):
            probe_view[key] = value
        print(f"SAMPLE {probe}: {json.dumps(probe_view, ensure_ascii=False)}")
  output_path = CSV_FOLDER / 'match_report.json'
  output_path.write_text(json.dumps(make_json_safe(report), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
  print(f'RESULT report={output_path}')


if __name__ == '__main__':
  try:
    main()
  except Exception as error:
    print(f'ERROR {error}')
    sys.exit(1)
