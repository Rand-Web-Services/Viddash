"""Validate the content catalog or summarize recorded AI-search observations.

Usage: python scripts/editorial.py check
       python scripts/editorial.py report --observations observations.json
       python scripts/editorial.py preview --slug reduce-gif-file-size --output preview.html
"""
import argparse
from datetime import datetime
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from editorial import CONTENT_ROOT, load_articles


def summarize(observations, questions):
    known = {question['id']: question for question in questions['questions']}
    groups = defaultdict(lambda: {'answers': 0, 'named': 0, 'recommended': 0,
                                 'recommendation_unknown': 0, 'cited': 0, 'failed': 0})
    seen, covered, timestamps = {}, set(), []
    for row in observations:
        for field in ('id', 'question_id', 'question_version', 'engine', 'model', 'live_search', 'timestamp', 'status'):
            if field not in row:
                raise ValueError(f'Observation missing {field}')
        if row['id'] in seen:
            if seen[row['id']] != row:
                raise ValueError('Conflicting observations share an ID')
            continue
        seen[row['id']] = row
        timestamp = datetime.fromisoformat(row['timestamp'].replace('Z', '+00:00'))
        if timestamp.tzinfo is None:
            raise ValueError('Observation timestamps must include a timezone')
        timestamps.append(timestamp)
        if row['question_id'] not in known or row['question_version'] != questions['version']:
            raise ValueError('Observation question or question-set version mismatch')
        if not isinstance(row['live_search'], bool):
            raise ValueError('live_search must be true or false')
        counts = groups[(row['engine'], row['model'], row['live_search'])]
        if row['status'] != 'success':
            counts['failed'] += 1
            continue
        if not isinstance(row.get('answer'), str) or not isinstance(row.get('citations'), list):
            raise ValueError('Successful observations need answer text and citation URLs')
        covered.add(row['question_id'])
        counts['answers'] += 1
        # Drop URLs and explicit source chips. Link anchor text remains answer text.
        plain = re.sub(r'\[([^]]+)\]\([^)]+\)', r'\1', row['answer'])
        plain = re.sub(r'https?://\S+|【[^】]*】|cite.*?|\[\d+\]', '', plain)
        counts['named'] += bool(re.search(r'\bViddash\b', plain, re.I))
        recommendation = row.get('recommended')
        if recommendation is not None and type(recommendation) is not bool:
            raise ValueError('recommended must be true, false, or null after human assessment')
        counts['recommended'] += recommendation is True
        counts['recommendation_unknown'] += recommendation is None
        counts['cited'] += any(urlparse(url).hostname in ('viddash.app', 'www.viddash.app') for url in row['citations'])
    return {
        'state': 'measured' if covered else 'unmeasured',
        'question_set_version': questions['version'],
        'question_approval': questions['status'],
        'observation_range': {'start': min(timestamps).isoformat(), 'end': max(timestamps).isoformat()} if timestamps else None,
        'questions_with_successful_answers': sorted(covered),
        'questions_without_successful_answers': sorted(set(known) - covered),
        'groups': [{'engine': engine, 'model': model, 'live_search': search, **counts}
                   for (engine, model, search), counts in sorted(groups.items())],
        'note': 'Name presence, reviewed recommendation, and citation are separate metrics. These are monitored questions, not measured user search demand.',
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'report', 'preview'])
    parser.add_argument('--observations', type=Path)
    parser.add_argument('--slug')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    articles = load_articles(published_only=False)
    questions = json.loads((CONTENT_ROOT / 'questions.json').read_text(encoding='utf-8'))
    if args.command == 'check':
        ids = {question['id'] for question in questions['questions']}
        for article in articles:
            if article['question_id'] not in ids:
                raise ValueError('Article references an unknown focus question')
            for claim in article['claims']:
                local_sources = [Path(part.strip().split('::')[0]) for part in claim['source'].split(';')]
                texts = [path.read_text(encoding='utf-8') for path in local_sources if path.is_file()]
                if texts:
                    for excerpt in claim.get('excerpts', [claim['excerpt']]):
                        if not any(excerpt in text for text in texts):
                            raise ValueError(f'{article["slug"]} {claim["id"]}: excerpt no longer matches source')
        print(f'{len(articles)} articles validated; {len(load_articles())} published; question set: {questions["status"]}')
    elif args.command == 'report':
        observations = json.loads(args.observations.read_text(encoding='utf-8')) if args.observations else []
        print(json.dumps(summarize(observations, questions), indent=2))
    else:
        if not args.output or not args.slug:
            parser.error('preview needs --slug and --output')
        article = next((item for item in articles if item['slug'] == args.slug), None)
        if not article:
            parser.error('Unknown article slug')
        from app import app
        with app.test_request_context('/resources'):
            app.preprocess_request()
            from flask import render_template
            html = render_template('article.html', article=article)
        args.output.write_text(html.replace('<head>', '<head><meta name="robots" content="noindex,nofollow" />', 1), encoding='utf-8')
        print(f'Local draft preview: {args.output.resolve()}')


if __name__ == '__main__':
    main()
