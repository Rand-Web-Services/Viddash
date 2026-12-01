"""Notify IndexNow of deployed canonical URLs, never on ordinary page visits.

Run inside the production container after deployment:
python scripts/indexnow.py --all
python scripts/indexnow.py --url https://viddash.app/tools
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

import requests


def changed_urls(base, sitemap_urls, changed, pages):
    changed = {path.replace('\\', '/') for path in changed}
    if changed.intersection({'app.py', 'editorial.py', 'templates/article.html'}) or any(
            path.startswith('templates/partials/') for path in changed):
        return sorted(sitemap_urls)
    urls = {base + ('/' + path if path else '/') for path, template in pages.items()
            if 'templates/' + template in changed}
    for path in changed:
        if path.startswith('content/articles/') and path.endswith('.json'):
            urls.add(base + '/guides/' + Path(path).stem)
    # Unpublished drafts are excluded. Use --url explicitly for deleted URLs.
    return sorted(url for url in urls if url in sitemap_urls)


def submit(base, key, urls, session=requests):
    base = base.rstrip('/')
    parsed = urlparse(base)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.path or parsed.query or parsed.fragment:
        raise ValueError('Use the canonical HTTPS site origin')
    if not re.fullmatch(r'[A-Za-z0-9-]{8,128}', key):
        raise ValueError('Set INDEXNOW_KEY to a valid 8–128 character key')
    urls = sorted(set(urls))
    if not urls:
        return {'status': 'skipped', 'urls': 0}
    if len(urls) > 10000:
        raise ValueError('Submit no more than 10,000 URLs per request')
    for url in urls:
        target = urlparse(url)
        if target.scheme != 'https' or target.netloc != parsed.netloc or target.query or target.fragment:
            raise ValueError('Only canonical URLs on this host may be submitted')
    key_url = f'{base}/{key}.txt'
    verification = session.get(key_url, timeout=20, allow_redirects=False)
    if verification.status_code != 200 or verification.text.strip() != key:
        raise ValueError('The public ownership key is not available yet')
    response = session.post('https://api.indexnow.org/indexnow', json={
        'host': parsed.hostname, 'key': key, 'keyLocation': key_url, 'urlList': urls,
    }, timeout=30)
    if response.status_code not in (200, 202):
        raise RuntimeError(f'IndexNow returned HTTP {response.status_code}; no automatic retry')
    return {'status': 'received' if response.status_code == 200 else 'key_validation_pending',
            'http_status': response.status_code, 'urls': len(urls), 'url_list': urls,
            'note': 'Receipt does not guarantee crawling or indexing.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--all', action='store_true')
    mode.add_argument('--url', action='append')
    mode.add_argument('--changed-stdin', action='store_true', help='JSON array of changed repo paths on stdin')
    args = parser.parse_args()
    base = os.environ.get('VIDDASH_PUBLIC_URL', 'https://viddash.app').rstrip('/')
    urls = args.url
    if not urls:
        response = requests.get(base + '/sitemap.xml', timeout=20)
        response.raise_for_status()
        urls = [element.text for element in ET.fromstring(response.content).findall('{*}url/{*}loc')]
        if args.changed_stdin:
            sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
            from app import PUBLIC_PAGES
            urls = changed_urls(base, set(urls), json.load(sys.stdin), PUBLIC_PAGES)
    print(json.dumps(submit(base, os.environ.get('INDEXNOW_KEY', ''), urls), indent=2))


if __name__ == '__main__':
    main()
