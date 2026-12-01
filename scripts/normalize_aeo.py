"""Normalize saved Treg API samples without counting retrieved-but-uncited pages.

python scripts/normalize_aeo.py --input .private/aeo/2026-12-01 --output content/measurements/2026-12-01-observations.json
"""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from editorial import CONTENT_ROOT


def normalize(raw, question_id, version, captured):
    body = raw.get('body') or {}
    endpoint = raw.get('endpoint_id', '')
    engine = 'Perplexity Agent API' if endpoint.startswith('perplexity.') else 'You.com Answer API'
    row = {'id': engine + ':' + str(raw.get('call_id')), 'question_id': question_id,
           'question_version': version, 'engine': engine,
           'model': body.get('model') or 'not disclosed by API',
           'live_search': True, 'timestamp': captured,
           'status': 'failed', 'recommended': None, 'api_sample': True}
    if raw.get('status') != 200 or raw.get('error'):
        row['error'] = raw.get('error') or f'HTTP {raw.get("status")}'
        return row
    if endpoint.startswith('perplexity.'):
        outputs = body.get('output', [])
        row['answer'] = '\n'.join(part['text'] for item in outputs
                                 if item.get('type') == 'message'
                                 for part in item.get('content', []) if part.get('type') == 'output_text')
        cited_ids = set()
        for match in re.finditer(r'\[(\d+(?:\s*,\s*\d+)*)\]', row['answer']):
            cited_ids.update(int(value) for value in match.group(1).split(','))
        results = [result for item in outputs if item.get('type') == 'search_results'
                   for result in item.get('results', [])]
        row['citations'] = list(dict.fromkeys(result['url'] for result in results
                                             if str(result.get('id')) in {str(value) for value in cited_ids} and result.get('url')))
        row['live_search'] = bool(results)
        if body.get('created_at'):
            row['timestamp'] = datetime.fromtimestamp(body['created_at'], timezone.utc).isoformat()
        if body.get('status') != 'completed':
            row['error'] = 'Incomplete provider response'
            return row
    elif endpoint == 'you.web.answer':
        row['answer'] = body.get('answer', '')
        row['citations'] = list(dict.fromkeys(citation['source'] for citation in body.get('citations', [])
                                             if citation.get('source')))
    else:
        raise ValueError('Unsupported API endpoint')
    if row['answer'].strip():
        row['status'] = 'success'
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    questions = json.loads((CONTENT_ROOT / 'questions.json').read_text(encoding='utf-8'))
    rows = []
    for path in sorted(args.input.glob('*.json')):
        match = re.fullmatch(r'(?:pplx|you)-(F\d+)\.json', path.name)
        if match:
            captured = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()
            row = normalize(json.loads(path.read_text(encoding='utf-8')), match.group(1), questions['version'], captured)
            row['raw_file'] = str(path)
            rows.append(row)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Saved {len(rows)} normalized observations to {args.output}')


if __name__ == '__main__':
    main()
