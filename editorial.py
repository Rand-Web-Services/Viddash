"""File-backed editorial catalog; only reviewed, published records are public."""
import json
import hashlib
import logging
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

CONTENT_ROOT = Path(__file__).resolve().parent / 'content'


def content_digest(article):
    copy = {key: value for key, value in article.items()
            if key not in ('review', 'status', 'published', 'updated')}
    return hashlib.sha256(json.dumps(copy, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def validate_article(article, publication=False):
    errors = []
    for key in ('slug', 'title', 'description', 'question_id', 'answer', 'author', 'status', 'cta'):
        if not isinstance(article.get(key), str) or not article[key].strip():
            errors.append(f'Missing {key}')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', article.get('slug', '')):
        errors.append('Invalid slug')
    if len(article.get('title', '')) > 60 or len(article.get('description', '')) > 160:
        errors.append('Title or description is too long')
    if article.get('status') not in ('draft', 'delivered', 'reviewed', 'approved', 'published'):
        errors.append('Invalid editorial state')
    claims = article.get('claims', [])
    ids = [claim.get('id') for claim in claims]
    if not claims or len(ids) != len(set(ids)):
        errors.append('Claims must have unique IDs')
    for claim in claims:
        if not all(claim.get(key) for key in ('id', 'claim', 'source', 'excerpt', 'checked')):
            errors.append('Incomplete claim ledger')
        try:
            date.fromisoformat(claim.get('checked', ''))
        except (TypeError, ValueError):
            errors.append('Invalid claim check date')
    blocks = [article] + article.get('sections', []) + article.get('faqs', [])
    for block in blocks:
        references = block.get('claim_ids', [])
        if not references or any(ref not in ids for ref in references):
            errors.append('Every answer, section, and FAQ needs valid claim references')
    if not article.get('sections'):
        errors.append('Article needs sections')
    for section in article.get('sections', []):
        if not section.get('heading') or not (section.get('paragraphs') or section.get('steps')):
            errors.append('Each section needs a heading and visible content')
        for key in ('paragraphs', 'steps'):
            if key in section and (not isinstance(section[key], list) or
                                   any(not isinstance(value, str) or not value.strip() for value in section[key])):
                errors.append('Section content must be a list of nonempty strings')
    for faq in article.get('faqs', []):
        if not faq.get('question') or not faq.get('answer'):
            errors.append('FAQs need a visible question and answer')
    tool = article.get('tool_path', '')
    if not tool.startswith('/') or tool.startswith('//') or '?' in tool or '#' in tool:
        errors.append('Tool link must be an internal path without query parameters')
    for source in article.get('sources', []):
        if urlparse(source.get('url', '')).scheme != 'https' or not source.get('title'):
            errors.append('Public sources need titled HTTPS links')
    if not article.get('sources'):
        errors.append('Article needs public source links')
    text = json.dumps(article)
    if re.search(r'\[(?:GAP|EXPERT|TODO)\b|\{(?:Product|Company|editor)\}', text):
        errors.append('Unresolved editorial placeholder')
    if publication:
        for key in ('published', 'updated'):
            try:
                date.fromisoformat(article.get(key, ''))
            except (ValueError, TypeError):
                errors.append(f'Valid {key} date required')
        if article.get('published') and article.get('updated') and article['updated'] < article['published']:
            errors.append('Updated date cannot precede publication')
        review = article.get('review', {})
        if not review.get('approved_by') or not review.get('approved_on'):
            errors.append('Recorded owner approval required for publication')
        if review.get('open_items'):
            errors.append('Resolve review items before publication')
        try:
            date.fromisoformat(review.get('approved_on', ''))
        except (ValueError, TypeError):
            errors.append('Valid approval date required')
        if review.get('content_digest') != content_digest(article):
            errors.append('Approval must match the current article content digest')
        if not all(claim.get('verdict') == 'supported' for claim in claims):
            errors.append('All claims must be reviewed as supported')
    return errors


def load_articles(root=CONTENT_ROOT, published_only=True):
    articles = []
    slugs, questions = set(), set()
    for path in sorted((Path(root) / 'articles').glob('*.json')):
        try:
            article = json.loads(path.read_text(encoding='utf-8'))
        except json.JSONDecodeError:
            if not published_only:
                raise
            logging.getLogger(__name__).warning('Skipping malformed editorial record: %s', path.name)
            continue
        if published_only and article.get('status') != 'published':
            continue
        errors = validate_article(article, publication=article.get('status') == 'published')
        if errors:
            raise ValueError(f'{path.name}: {"; ".join(errors)}')
        if article['slug'] in slugs or article['question_id'] in questions:
            raise ValueError('Duplicate article slug or target question; update the existing article')
        slugs.add(article['slug'])
        questions.add(article['question_id'])
        if not published_only or article['status'] == 'published':
            articles.append(article)
    if any(article['status'] == 'published' for article in articles):
        questions = json.loads((Path(root) / 'questions.json').read_text(encoding='utf-8'))
        if questions.get('status') != 'approved' or not questions.get('approved_by') or questions.get('baseline') != 'measured':
            raise ValueError('Publication requires approved focus questions and a recorded baseline')
    return sorted(articles, key=lambda item: item.get('published') or '', reverse=True)
