"""Download OpenOCR (metrics) and FlowX GAUGE (speed) with curl and write CSV files. Standard library only."""
import csv
import json
import re
import subprocess
import sys
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

SESSION_FOLDER = Path(__file__).resolve().parents[1]
TODAY = datetime.now().strftime('%Y-%m-%d')
RAW_FOLDER = SESSION_FOLDER / '_download_gitignore' / TODAY
CSV_FOLDER = Path(__file__).resolve().parent / 'output' / TODAY
USER_AGENT = 'Mozilla/5.0 (compatible; ModelRegistryFetch/1.0)'
PIECE_SEPARATOR = '\u241f'

SOURCES = {
  'openocr_rankings.html': 'https://open-ocr.com/rankings',
  'openocr_engines.json': 'https://api.open-ocr.com/v1/engines',
  'openocr_models.json': 'https://api.open-ocr.com/v1/models',
  'flowx_models.html': 'https://research.flowx.ai/benchmarks/models',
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


def parse_rows(html_path: Path) -> list:
  parser = TableRowParser()
  parser.feed(html_path.read_text(encoding='utf-8'))
  return parser.rows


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


def openocr_rankings_rows() -> list:
  retVal = []
  for raw_cells in parse_rows(RAW_FOLDER / 'openocr_rankings.html'):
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


def flowx_rows() -> list:
  retVal = []
  current_task = ''
  for raw_cells in parse_rows(RAW_FOLDER / 'flowx_models.html'):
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


def main():
  RAW_FOLDER.mkdir(parents=True, exist_ok=True)
  for file_name, url in SOURCES.items():
    download(url, RAW_FOLDER / file_name)
    print(f'downloaded {file_name}: {(RAW_FOLDER / file_name).stat().st_size} bytes')
  ranking_fields = [
    'rank', 'model', 'vendor', 'route', 'quality', 'quality_ci', 'scans', 'math', 'tables', 'columns', 'speed_s_per_page', 'speed_s_per_100_pages',
    'price_text', 'price_usd_per_page', 'price_usd_per_100_pages', 'token_estimate', 'blank_page', 'basics', 'raw_cells',
  ]
  write_csv(CSV_FOLDER / 'openocr_rankings.csv', ranking_fields, openocr_rankings_rows())
  for json_name in ('openocr_engines', 'openocr_models'):
    rows = flatten_json_rows(RAW_FOLDER / f'{json_name}.json')
    field_names = []
    for row in rows:
      for key in row:
        if key not in field_names:
          field_names.append(key)
    write_csv(CSV_FOLDER / f'{json_name}.csv', field_names, rows)
  flowx_fields = [
    'task', 'model', 'mode', 'note', 'type', 'score', 'margin', 'n', 'repeats', 'consistency', 'validity',
    'latency_text', 'latency_s', 'latency_s_per_100_calls', 'cost_usd_per_1k_text', 'cost_usd_per_1k',
  ]
  write_csv(CSV_FOLDER / 'flowx_gauge_models.csv', flowx_fields, flowx_rows())


if __name__ == '__main__':
  try:
    main()
  except Exception as error:
    print(f'ERROR {error}')
    sys.exit(1)
