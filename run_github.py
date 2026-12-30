"""One-off GitHub Actions run; writes diagnostics without printing player names."""
import argparse
import json
from pathlib import Path
from extractor import DEFAULT_URL, capture, parse

parser = argparse.ArgumentParser()
parser.add_argument('--url', default=DEFAULT_URL)
args = parser.parse_args()
out = Path('output')
out.mkdir(exist_ok=True)
try:
    result = capture(args.url)
    rows = parse(result)
    report = {
        'metadata': {k: result[k] for k in ('url', 'final_url', 'title', 'http_status')},
        'table_rows': rows,
        'views': [{'view': item['tab'], 'text': item['text']} for item in result['pages']],
    }
    (out / 'diagnostic.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    (out / 'summary.txt').write_text(
        f"HTTP status: {result['http_status']}\nFinal URL: {result['final_url']}\n"
        f"Extracted HTML table rows: {len(rows)}\n"
        'See diagnostic.json for page text and table data.\n', encoding='utf-8'
    )
    print(f"Capture completed. HTTP {result['http_status']}; table rows: {len(rows)}. Download private artifact to inspect.")
except Exception as exc:
    (out / 'summary.txt').write_text(f'Capture failed: {type(exc).__name__}: {exc}\n', encoding='utf-8')
    print(f'Capture failed: {type(exc).__name__}. See artifact summary.')
    raise
