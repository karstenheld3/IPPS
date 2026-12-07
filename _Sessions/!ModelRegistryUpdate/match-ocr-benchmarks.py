"""Fetch OCR benchmarks, parse them to CSV, and match registry models. Standard library plus curl.exe."""
import argparse
import csv
import difflib
import json
import re
import subprocess
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

USER_AGENT = 'Mozilla/5.0 (compatible; ModelRegistryFetch/1.0)'
PIECE_SEPARATOR = '\u241f'
NON_TEXT = {'computer-use-preview', 'gpt-image-1.5', 'gpt-4o-image'}
SUGGEST_SCORE = 0.70

SOURCES = {
  'openocr_rankings.html': 'https://open-ocr.com/rankings',
  'openocr_engines.json': 'https://api.open-ocr.com/v1/engines',
  'openocr_models.json': 'https://api.open-ocr.com/v1/models',
  'flowx_models.html': 'https://research.flowx.ai/benchmarks/models',
}

EXPECTED_ROWS = {
  'openocr_rankings': 178,
  'openocr_engines': 217,
  'openocr_models': 189,
  'flowx_gauge_models': 190,
}


def download(url: str, target: Path):
  command = ['curl.exe', '-sSL', '--fail', '--max-time', '60', '--retry', '3', '--retry-delay', '2', '-A', USER_AGENT, '-o', str(target), url]
  result = subprocess.run(command, capture_output=True, text=True, check=False)
  if result.returncode != 0 or not target.exists() or target.stat().st_size == 0:
    raise RuntimeError(f'download failed {url}: exit={result.returncode} {result.stderr.strip()}')


class TableRowParser(HTMLParser):
  def __init__(self):
    super().__init__()
    self.rows = []
    self.current_row = None
    self.current_cell = None

  def handle_starttag(self, tag, attrs):
    if tag == 'tr':
      self.current_row = []
    elif tag in ('td', 'th') and self.current_row is not None:
      self.current_cell = []

  def handle_endtag(self, tag):
    if tag in ('td', 'th') and self.current_cell is not None and self.current_row is not None:
      pieces = [clean_text(piece) for piece in self.current_cell if clean_text(piece)]
      self.current_row.append(PIECE_SEPARATOR.join(pieces))
      self.current_cell = None
    elif tag == 'tr' and self.current_row is not None:
      self.rows.append(self.current_row)
      self.current_row = None

  def handle_data(self, data):
    if self.current_cell is not None:
      self.current_cell.append(data)


def clean_text(text: str) -> str:
  retVal = re.sub(r'\s+', ' ', text).strip()
  retVal = retVal.replace('± ', '±').replace(' ·', ' ·')
  return retVal


def plain(cell: str) -> str:
  return clean_text(cell.replace(PIECE_SEPARATOR, ' '))


def seconds_from_text(text: str):
  match = re.search(r'(\d[\d,]*\.?\d*)\s*(ms|s|min)\b', text)
  if not match:
    return None
  value = float(match.group(1).replace(',', ''))
  return {'ms': value / 1000, 's': value, 'min': value * 60}[match.group(2)]


def first_number(text: str):
  match = re.search(r'-?\d[\d,]*\.?\d*', text)
  return float(match.group(0).replace(',', '')) if match else None


def write_csv(path: Path, field_names: list, rows: list):
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open('w', encoding='utf-8', newline='') as handle:
    writer = csv.DictWriter(handle, fieldnames=field_names, extrasaction='ignore')
    writer.writeheader()
    for row in rows:
      writer.writerow(row)
  print(f'wrote {path.name}: {len(rows)} rows')


def openocr_rankings_rows(raw_folder: Path) -> list:
  retVal = []
  for raw_cells in parse_rows(raw_folder / 'openocr_rankings.html'):
    cells = [plain(cell) for cell in raw_cells]
    if len(cells) < 10 or not cells[0].isdigit():
      continue
    quality_match = re.search(r'([\d.]+)\s*±\s*([\d.]+)', cells[2])
    speed_seconds = seconds_from_text(cells[7])
    price_numbers = re.findall(r'\$(\d*\.\d+)', cells[8])
    price_per_page = float(price_numbers[0]) if price_numbers else None
    model_pieces = raw_cells[1].split(PIECE_SEPARATOR)
    model_text = model_pieces[0]
    route_text = ' '.join(model_pieces[1:]) if len(model_pieces) > 1 else ''
    if not route_text:
      model_text, _, route_text = model_text.rpartition(' via ')
    vendor_text = route_text.partition('·')[0].strip() if '·' in route_text else ''
    route_text = route_text.rpartition('via ')[2].strip()
    retVal.append({
      'rank': int(cells[0]), 'model': model_text.strip(), 'vendor': vendor_text, 'route': route_text,
      'quality': quality_match.group(1) if quality_match else '', 'quality_ci': quality_match.group(2) if quality_match else '',
      'scans': first_number(cells[3]), 'math': first_number(cells[4]), 'tables': first_number(cells[5]), 'columns': first_number(cells[6]),
      'speed_s_per_page': speed_seconds, 'speed_s_per_100_pages': round(speed_seconds * 100, 1) if speed_seconds is not None else None,
      'price_text': cells[8], 'price_usd_per_page': price_per_page, 'price_usd_per_100_pages': round(price_per_page * 100, 4) if price_per_page is not None else None,
      'token_estimate': '*' in cells[8], 'blank_page': first_number(cells[9]) if re.search(r'\d', cells[9]) else None,
      'basics': first_number(cells[10]) if len(cells) > 10 and re.search(r'\d', cells[10]) else None,
      'raw_cells': ' | '.join(cells),
    })
  return retVal


def parse_rows(html_path: Path) -> list:
  parser = TableRowParser()
  parser.feed(html_path.read_text(encoding='utf-8'))
  return parser.rows


def flatten_json_rows(json_path: Path) -> list:
  retVal = []
  for entry in json.loads(json_path.read_text(encoding='utf-8'))['data']:
    row = {}
    for key, value in entry.items():
      if isinstance(value, dict) and key == 'benchmark':
        for sub_key in ('hard_score', 'easy_score', 'ci', 'measured_at'):
          row[f'benchmark_{sub_key}'] = (value or {}).get(sub_key)
      elif isinstance(value, (str, int, float, bool)) or value is None:
        row[key] = value
    if entry.get('benchmark') is None:
      for sub_key in ('hard_score', 'easy_score', 'ci', 'measured_at'):
        row[f'benchmark_{sub_key}'] = None
    retVal.append(row)
  return retVal


def flowx_rows(raw_folder: Path) -> list:
  retVal = []
  current_task = ''
  for raw_cells in parse_rows(raw_folder / 'flowx_models.html'):
    cells = [plain(cell) for cell in raw_cells]
    if len(cells) == 1:
      current_task = cells[0]
      continue
    if len(cells) < 9 or cells[0] == 'Model':
      continue
    model_pieces = raw_cells[0].split(PIECE_SEPARATOR)
    model_text, mode_text, note_text = model_pieces[0], '', ''
    for piece in model_pieces[1:]:
      if piece.startswith('·'):
        mode_text = piece.lstrip('· ').strip()
      else:
        note_text = piece
    score_match = re.search(r'([\d.]+)\s*±\s*([\d.]+)', cells[2])
    latency_seconds = seconds_from_text(cells[7])
    retVal.append({
      'task': current_task, 'model': model_text.strip(), 'mode': mode_text, 'note': note_text, 'type': cells[1],
      'score': score_match.group(1) if score_match else '', 'margin': score_match.group(2) if score_match else '',
      'n': cells[3], 'repeats': cells[4], 'consistency': cells[5], 'validity': cells[6],
      'latency_text': cells[7], 'latency_s': latency_seconds, 'latency_s_per_100_calls': round(latency_seconds * 100, 1) if latency_seconds is not None else None,
      'cost_usd_per_1k_text': cells[8], 'cost_usd_per_1k': first_number(cells[8]) if '$' in cells[8] else None,
    })
  return retVal


def read_csv(csv_folder: Path, name: str) -> list:
  with (csv_folder / name).open('r', encoding='utf-8', newline='') as handle:
    return list(csv.DictReader(handle))


def token_set(text: str) -> frozenset:
  raw_tokens = set(re.findall(r'[a-z0-9.]+', text.lower()))
  retVal = frozenset(token.rstrip('.') for token in raw_tokens)
  return retVal


def numeric_tokens(text: str) -> tuple:
  tokens = [token.rstrip('.') for token in re.findall(r'[a-z0-9.]+', text.lower())]
  numeric = sorted(token for token in tokens if any(character.isdigit() for character in token))
  retVal = tuple(numeric)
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


def load_candidates(csv_folder: Path, date: str):
  flowx_candidates = {}
  for row in read_csv(csv_folder, f'{date}_flowx_gauge_models.csv'):
    if 'ocr.document' in row['task']:
      key = canonical_key(row['model'])
      flowx_candidates[key] = {
        'name': row['model'], 'text': row['model'], 'latency_s': row['latency_s'], 'mode': row['mode'],
        'tokens': token_set(row['model']), 'numeric': numeric_tokens(row['model']), 'vendor_tokens': frozenset(),
      }
  openocr_canonical = {}
  for row in read_csv(csv_folder, f'{date}_openocr_engines.csv'):
    key = canonical_key(row['canonical_model_id']) if row.get('canonical_model_id') else ''
    if not key:
      continue
    openocr_canonical[key] = {
      'name': row['name'], 'text': row['name'], 'canonical_model_id': row['canonical_model_id'],
      'benchmark_measured_at': row.get('benchmark_measured_at', ''),
      'tokens': token_set(row['name']), 'numeric': numeric_tokens(row['name']),
      'vendor': row['provider'].lower(), 'vendor_tokens': token_set(row['provider']),
    }
  rankings_candidates = {}
  for row in read_csv(csv_folder, f'{date}_openocr_rankings.csv'):
    key = canonical_key(row['model'])
    rankings_candidates[key] = {
      'name': row['model'], 'text': row['model'], 'tokens': token_set(row['model']),
      'numeric': numeric_tokens(row['model']),
      'vendor': (row['vendor'] or '').lower(), 'vendor_tokens': token_set(row['vendor'] or ''),
      'route': row['route'], 'quality': row['quality'], 'quality_ci': row['quality_ci'],
      'scans': row['scans'], 'math': row['math'], 'tables': row['tables'], 'columns': row['columns'],
      'speed': row['speed_s_per_page'], 'blank_page': row['blank_page'], 'basics': row['basics'],
      'price_usd_per_page': row['price_usd_per_page'], 'token_estimate': row['token_estimate'],
    }
  return flowx_candidates, openocr_canonical, rankings_candidates


def name_forms(model_id: str, name: str, vendor_tokens: set) -> list:
  forms, seen = [], set()
  for text in (name, model_id, base_id(model_id)):
    if not text:
      continue
    for form in (token_set(text), drop_tokens(token_set(text), vendor_tokens)):
      numeric = numeric_tokens(text)
      key = (form, numeric)
      if form and key not in seen:
        forms.append({'tokens': form, 'numeric': numeric})
        seen.add(key)
  return forms


def suggest(forms: list, candidates: dict, top: int = 3) -> list:
  scored = []
  for key, candidate in candidates.items():
    candidate_variants = [candidate['tokens'], drop_tokens(candidate['tokens'], candidate['vendor_tokens'])]
    candidate_strings = [' '.join(sorted(variant)) for variant in candidate_variants if variant]
    form_strings = [' '.join(sorted(form['tokens'])) for form in forms if form['tokens']]
    ratio = max(
      difflib.SequenceMatcher(None, form_string, candidate_string).ratio()
      for form_string in form_strings
      for candidate_string in candidate_strings
    )
    if ratio >= SUGGEST_SCORE:
      scored.append((ratio, key, candidate['name']))
  scored.sort(reverse=True)
  return [{'key': key, 'name': name, 'score': round(ratio, 3)} for ratio, key, name in scored[:top]]


def tier_match(forms: list, candidates: dict, vendor_tokens: set):
  for key, candidate in candidates.items():
    candidate_variants = [
      {'tokens': candidate['tokens'], 'numeric': candidate['numeric']},
      {'tokens': drop_tokens(candidate['tokens'], candidate['vendor_tokens']), 'numeric': candidate['numeric']},
      {'tokens': drop_tokens(candidate['tokens'], vendor_tokens), 'numeric': candidate['numeric']},
    ]
    for form in forms:
      for variant in candidate_variants:
        if variant['tokens'] and variant['tokens'] == form['tokens'] and variant['numeric'] == form['numeric']:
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
    engines_forms = [
      {'tokens': engines_match['tokens'], 'numeric': engines_match['numeric']},
      {'tokens': drop_tokens(engines_match['tokens'], engines_match['vendor_tokens']), 'numeric': engines_match['numeric']},
      {'tokens': drop_tokens(engines_match['tokens'], vendor_tokens), 'numeric': engines_match['numeric']},
    ]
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


def check_row_count(name: str, actual: int):
  expected = EXPECTED_ROWS[name]
  diff = abs(actual - expected)
  status = 'PASS' if diff <= 3 else 'FAIL'
  note = '' if diff <= 3 else f' expected {expected}'
  print(f'row_count {name}: {actual} (expected {expected}, {status}{note})')
  return status == 'PASS'


def extract_rankings_snapshot(raw_folder: Path) -> str:
  text = (raw_folder / 'openocr_rankings.html').read_text(encoding='utf-8')
  for match in re.finditer(r'"publishedAt":"(\d{4}-\d{2}-\d{2})', text):
    return match.group(1)
  match = re.search(r'published\s+(\d{4}-\d{2}-\d{2})', text)
  if match:
    return match.group(1)
  return None


def extract_benchmark(raw_folder: Path) -> str:
  text = (raw_folder / 'openocr_rankings.html').read_text(encoding='utf-8')
  match = re.search(r'([\w-]+)\s+corpus,\s+version\s+(\w+)', text)
  if match:
    return f'{match.group(1)}/{match.group(2)}'
  return None


def to_float(value):
  if value is None or value == '':
    return None
  try:
    return float(value)
  except (ValueError, TypeError):
    return None


def build_ocr_object(entry: dict, rankings_snapshot: str, benchmark_name: str, accessed: str) -> dict:
  ocr = {
    'benchmark': benchmark_name,
    'quality': None, 'quality_ci': None,
    'scans': None, 'math': None, 'tables': None, 'columns': None, 'blank_page': None, 'basics': None,
    'speed_s_per_page': None, 'speed_route': None,
    'cost_usd_per_page': None, 'cost_basis': None,
    'flowx_latency_s': None, 'flowx_mode': None,
    'measured_at': None, 'rankings_snapshot': rankings_snapshot,
    'source': None, 'accessed': accessed,
    'absent_reason': None,
  }
  has_openocr = 'openocr_engines' in entry
  has_flowx = 'flowx' in entry
  if not has_openocr and not has_flowx:
    ocr['absent_reason'] = 'both'
    return ocr
  if has_openocr:
    engines = entry['openocr_engines']['match']
    measured = engines.get('benchmark_measured_at') or ''
    ocr['measured_at'] = measured[:10] if measured else None
    canonical_id = (engines.get('canonical_model_id') or '').lstrip('~')
    if canonical_id:
      ocr['source'] = f'https://open-ocr.com/rankings/{canonical_id}'
  if 'openocr_rankings' in entry:
    rankings = entry['openocr_rankings']
    ocr['quality'] = to_float(rankings.get('quality'))
    ocr['quality_ci'] = to_float(rankings.get('quality_ci'))
    for key in ('scans', 'math', 'tables', 'columns', 'blank_page', 'basics'):
      ocr[key] = to_float(rankings.get(key))
    ocr['speed_s_per_page'] = to_float(rankings.get('speed'))
    ocr['speed_route'] = rankings.get('route') or None
    ocr['cost_usd_per_page'] = to_float(rankings.get('price_usd_per_page'))
    token_estimate = rankings.get('token_estimate')
    ocr['cost_basis'] = 'estimate' if token_estimate and str(token_estimate).lower() in ('true', '1', 'yes') else 'flat'
  if has_flowx:
    flowx = entry['flowx']['match']
    ocr['flowx_latency_s'] = to_float(flowx.get('latency_s'))
    ocr['flowx_mode'] = flowx.get('mode') or None
  if not has_openocr:
    ocr['absent_reason'] = 'openocr_not_measured'
  elif not has_flowx:
    ocr['absent_reason'] = 'flowx_not_measured'
  return ocr


def write_registry(registry: dict, registry_path: Path, report: dict, date: str, raw_folder: Path):
  rankings_snapshot = extract_rankings_snapshot(raw_folder)
  benchmark_name = extract_benchmark(raw_folder)
  accessed = date
  matches_by_id = {entry['model_id']: entry for entry in report['matches']}
  for model in registry['models']:
    model_id = model['model_id']
    entry = matches_by_id.get(model_id, {'model_id': model_id})
    model['ocr'] = build_ocr_object(entry, rankings_snapshot, benchmark_name, accessed)
  registry['_version'] = '1.17.0'
  registry['_updated'] = date
  if 'ocr' not in registry['_comment']:
    registry['_comment'] += ' ocr = OCR benchmark object (olmocr-hard-20/v2) with quality, quality_ci, category scores (scans/math/tables/columns/blank_page/basics), speed_s_per_page, speed_route, cost_usd_per_page, cost_basis, flowx_latency_s, flowx_mode, measured_at, rankings_snapshot, source, accessed, absent_reason; null metrics mean the source did not measure this model.'
  registry_path.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
  print(f'Wrote registry {registry_path} with ocr objects (version {registry["_version"]})')


def main():
  parser = argparse.ArgumentParser(description='Fetch OCR benchmarks and match them to the model registry.')
  parser.add_argument('--run-folder', required=True, help='working folder for CSVs and match report')
  parser.add_argument('--date', required=True, help='run date YYYY-MM-DD, used as file prefix')
  parser.add_argument('--registry-file', required=True, help='path to model-registry.json')
  parser.add_argument('--download', action='store_true', help='download raw sources with curl before parsing')
  parser.add_argument('--write-registry', action='store_true', help='merge matched OCR data into model-registry.json')
  args = parser.parse_args()

  run_folder = Path(args.run_folder)
  date = args.date
  registry_path = Path(args.registry_file)
  raw_folder = run_folder.parent / 'T04_MDLOCRBMK_OCRBenchmarks_2026-12-07' / '_download_gitignore' / date

  print(f'run_folder={run_folder}')
  print(f'raw_folder={raw_folder}')
  print(f'registry={registry_path}')

  if args.download:
    raw_folder.mkdir(parents=True, exist_ok=True)
    for file_name, url in SOURCES.items():
      download(url, raw_folder / file_name)
      print(f'downloaded {file_name}: {(raw_folder / file_name).stat().st_size} bytes')

  missing = [file_name for file_name in SOURCES if not (raw_folder / file_name).exists()]
  if missing:
    print(f'ERROR missing raw files: {missing}; run with --download')
    return 1

  ranking_fields = [
    'rank', 'model', 'vendor', 'route', 'quality', 'quality_ci', 'scans', 'math', 'tables', 'columns',
    'speed_s_per_page', 'speed_s_per_100_pages', 'price_text', 'price_usd_per_page', 'price_usd_per_100_pages',
    'token_estimate', 'blank_page', 'basics', 'raw_cells',
  ]
  rankings = openocr_rankings_rows(raw_folder)
  write_csv(run_folder / f'{date}_openocr_rankings.csv', ranking_fields, rankings)

  for json_name in ('openocr_engines', 'openocr_models'):
    rows = flatten_json_rows(raw_folder / f'{json_name}.json')
    field_names = []
    for row in rows:
      for key in row:
        if key not in field_names:
          field_names.append(key)
    write_csv(run_folder / f'{date}_{json_name}.csv', field_names, rows)

  flowx_fields = [
    'task', 'model', 'mode', 'note', 'type', 'score', 'margin', 'n', 'repeats', 'consistency', 'validity',
    'latency_text', 'latency_s', 'latency_s_per_100_calls', 'cost_usd_per_1k_text', 'cost_usd_per_1k',
  ]
  flowx = flowx_rows(raw_folder)
  write_csv(run_folder / f'{date}_flowx_gauge_models.csv', flowx_fields, flowx)

  registry = json.loads(registry_path.read_text(encoding='utf-8'))
  flowx_candidates, openocr_canonical, rankings_candidates = load_candidates(run_folder, date)
  all_provider_names = [model['provider'] for model in registry['models']]
  all_provider_names += [candidate['vendor'] for candidate in openocr_canonical.values()]
  all_provider_names += [candidate['vendor'] for candidate in rankings_candidates.values()]
  vendor_tokens = load_vendor_tokens(all_provider_names)

  report = {
    'registry_version': registry['_version'],
    'matches': [],
    'unmatched': [],
    'unmatched_enabled': [],
    'unmatched_other': [],
    'suggestions': {},
  }
  for model in registry['models']:
    if model['model_id'] in NON_TEXT or model.get('status') == 'retired':
      continue
    entry = match_model(model, flowx_candidates, openocr_canonical, rankings_candidates, vendor_tokens)
    if 'flowx' not in entry and 'openocr_engines' not in entry:
      report['unmatched'].append(entry['model_id'])
      bucket = 'unmatched_enabled' if entry['enabled'] else 'unmatched_other'
      report[bucket].append(entry['model_id'])
      report['suggestions'][entry['model_id']] = {
        'flowx': entry.get('flowx_suggest', []),
        'openocr': entry.get('openocr_suggest', []),
      }
    report['matches'].append(entry)

  with_flowx = sum(1 for entry in report['matches'] if 'flowx' in entry)
  with_openocr = sum(1 for entry in report['matches'] if 'openocr_engines' in entry)
  with_rankings = sum(1 for entry in report['matches'] if 'openocr_rankings' in entry)
  enabled_total = sum(1 for entry in report['matches'] if entry['enabled'])
  enabled_with_any = sum(1 for entry in report['matches'] if entry['enabled'] and ('flowx' in entry or 'openocr_engines' in entry))
  enabled_both = sum(1 for entry in report['matches'] if entry['enabled'] and 'flowx' in entry and 'openocr_engines' in entry)

  report['summary'] = {
    'registry_models_evaluated': len(report['matches']),
    'flowx_matched': with_flowx,
    'openocr_engines_matched': with_openocr,
    'openocr_rankings_joined': with_rankings,
    'enabled_models': enabled_total,
    'enabled_with_any_ocr_data': enabled_with_any,
    'enabled_with_both_sources': enabled_both,
    'unmatched_enabled_count': len(report['unmatched_enabled']),
    'unmatched_other_count': len(report['unmatched_other']),
  }

  print(f"registry models evaluated: {len(report['matches'])}")
  print(f'flowx matched: {with_flowx} ; openocr engines matched: {with_openocr} ; rankings joined: {with_rankings}')
  print(f'enabled models: {enabled_total}, with any OCR data: {enabled_with_any}, with both sources: {enabled_both}')
  print(f"unmatched enabled ({len(report['unmatched_enabled'])}): {report['unmatched_enabled']}")
  print(f"unmatched other: ({len(report['unmatched_other'])})")

  for probe in ('gpt-6-luna', 'claude-opus-5-5', 'gemini-4-argon', 'gpt-6.1-sol'):
    for entry in report['matches']:
      if entry['model_id'] != probe:
        continue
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

  row_checks = [
    check_row_count('openocr_rankings', len(rankings)),
    check_row_count('openocr_engines', len(flatten_json_rows(raw_folder / 'openocr_engines.json'))),
    check_row_count('openocr_models', len(flatten_json_rows(raw_folder / 'openocr_models.json'))),
    check_row_count('flowx_gauge_models', len(flowx)),
  ]

  output_path = run_folder / f'{date}_OCR-Match.json'
  output_path.write_text(json.dumps(make_json_safe(report), indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
  print(f'RESULT report={output_path}')

  if args.write_registry:
    write_registry(registry, registry_path, report, date, raw_folder)

  if not all(row_checks):
    print('WARNING one or more row counts are outside tolerance')
  return 0


if __name__ == '__main__':
  try:
    sys.exit(main())
  except Exception as error:
    print(f'ERROR {error}')
    sys.exit(1)
