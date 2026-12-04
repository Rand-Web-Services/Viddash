"""Validate and render this isolated proposal without editing live records."""
from pathlib import Path
import difflib
import ast
from html import escape
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
FOLDER = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from editorial import validate_article

article = json.loads((FOLDER / 'proposal.json').read_text(encoding='utf-8'))
errors = validate_article(article, publication=False)
if errors:
    raise ValueError('; '.join(errors))
for claim in article['claims']:
    sources = [(ROOT / source.strip().split('::')[0]).read_text(encoding='utf-8')
               for source in claim['source'].split(';')]
    for excerpt in claim['excerpts']:
        if not any(excerpt in source for source in sources):
            raise ValueError(f'{claim["id"]}: excerpt does not match source: {excerpt}')

template = subprocess.check_output(
    ['git', 'show', article['proposal']['base_commit'] + ':templates/youtube-transcript-generator.html'], cwd=ROOT,
).decode('utf-8')
old_hero = 'Generate a searchable transcript, then jump from every paragraph, chapter draft, and key quote to the exact timestamp in the original YouTube video.'
if old_hero not in template:
    raise ValueError('Base template changed; recheck placement before generating a patch')
proposed = template.replace(old_hero, escape(article['answer']), 1)
proposed = proposed.replace('jump to the exact moment on YouTube', 'open the start of the relevant transcript block')
proposed = re.sub(r'(<meta name="description" content=")[^"]*("\s*/>)',
                  lambda match: match[1] + escape(article['description'], quote=True) + match[2], proposed, count=1)
blocks = []
for section in article['sections']:
    body = ''.join(f'<p>{escape(paragraph)}</p>' for paragraph in section['paragraphs'])
    if section.get('steps'):
        body += '<ol>' + ''.join(f'<li>{escape(step)}</li>' for step in section['steps']) + '</ol>'
    blocks.append(f'<section class="yt-difference app-container"><h2>{escape(section["heading"])}</h2>{body}</section>')
marker = '      <section class="yt-difference app-container" aria-labelledby="difference-title">'
proposed = proposed.replace(marker, '\n'.join(blocks) + '\n\n' + marker, 1)
faq_marker = '        <div class="yt-faq-list">'
faqs = ''.join(f'<article><h3>{escape(faq["question"])}</h3><p>{escape(faq["answer"])}</p></article>'
               for faq in article['faqs'])
proposed = proposed.replace(faq_marker, faq_marker + '\n' + faqs, 1)
(FOLDER / 'template-proposal.patch').write_text(''.join(difflib.unified_diff(
    template.splitlines(keepends=True), proposed.splitlines(keepends=True),
    fromfile='a/templates/youtube-transcript-generator.html',
    tofile='b/templates/youtube-transcript-generator.html',
)), encoding='utf-8')

from app import app
from flask import render_template_string
with app.test_request_context('/youtube-transcript-generator'):
    app.preprocess_request()
    preview = render_template_string(proposed)
preview = preview.replace('<head>', '<head><base href="https://viddash.app/"><meta name="robots" content="noindex,nofollow">', 1)
preview = re.sub(r'(<body\b[^>]*>)', r'\1<aside role="note" style="padding:16px;background:#fff3cd;color:#222">Draft review preview — not published</aside>', preview, count=1)
preview = re.sub(r'<script\b[^>]*>.*?</script>', '', preview, flags=re.S | re.I)
preview = preview.replace('<form ', '<form inert ')
assert article['sections'][0]['heading'] in preview
assert 'Draft review preview' in preview
assert 'noindex,nofollow' in preview
(FOLDER / 'preview.html').write_text(preview, encoding='utf-8')

# Prepare the corresponding FAQ metadata proposal from HEAD, not local edits.
app_source = subprocess.check_output(['git', 'show', article['proposal']['base_commit'] + ':app.py'], cwd=ROOT).decode('utf-8')
app_proposed = app_source.replace('jump to the exact moment on YouTube', 'open the start of the relevant transcript block')
tree = ast.parse(app_proposed)
assignment = next(node for node in tree.body if isinstance(node, ast.Assign)
                  and any(isinstance(target, ast.Name) and target.id == 'SEO_PAGE_FAQS' for target in node.targets))
faq_node = next(value for key, value in zip(assignment.value.keys, assignment.value.values)
                if ast.literal_eval(key) == 'youtube-transcript-generator')
app_lines = app_proposed.splitlines(keepends=True)
additions = ''.join('        (' + json.dumps(faq['question']) + ', ' + json.dumps(faq['answer']) + '),\n'
                    for faq in article['faqs'])
app_lines.insert(faq_node.lineno, additions)
app_proposed = ''.join(app_lines)
updated_tree = ast.parse(app_proposed)
updated_assignment = next(node for node in updated_tree.body if isinstance(node, ast.Assign)
                         and any(isinstance(target, ast.Name) and target.id == 'SEO_PAGE_FAQS' for target in node.targets))
faq_values = ast.literal_eval(updated_assignment.value)['youtube-transcript-generator']
for question, answer in faq_values:
    assert escape(question) in preview and escape(answer) in preview, question
(FOLDER / 'schema-proposal.patch').write_text(''.join(difflib.unified_diff(
    app_source.splitlines(keepends=True), app_proposed.splitlines(keepends=True),
    fromfile='a/app.py', tofile='b/app.py',
)), encoding='utf-8')

lines = ['# ' + article['title'], '', 'Draft refresh proposal for /youtube-transcript-generator. Prepared 2026-12-03.',
         '', 'Question F3. No new public URL. Owner approval required.', '', article['answer'], '']
for section in article['sections']:
    lines += ['## ' + section['heading'], '']
    for paragraph in section['paragraphs']:
        lines += [paragraph, '']
    for index, step in enumerate(section.get('steps', []), 1):
        lines += [f'{index}. {step}']
    lines += ['']
lines += ['[Open YouTube Transcript Studio](https://viddash.app/youtube-transcript-generator)', '', '## Frequently asked questions', '']
for faq in article['faqs']:
    lines += ['### ' + faq['question'], '', faq['answer'], '']
lines += ['## Sources', '']
for source in article['sources']:
    lines += [f'- [{source["title"]}]({source["url"]})']
lines += ['', '---', '', 'Publishing notes', '',
          'Keep the existing canonical URL. This is a proposal only: no live template or public article record was changed.',
          'The template proposal updates the meta description and hero, inserts the walkthrough, and adds export-specific FAQs. The separate schema proposal synchronizes app.py SEO_PAGE_FAQS. Apply and review both together; neither patch has been applied to the working tree.',
          'Source excerpts, claim mappings, and actual check dates are in proposal.json. The baseline is from December 1; no new visibility measurement or demand estimate was produced.',
          'Before publication: owner approval and a signed-in generation/export smoke test using an authorized video. No processing quota was consumed by this drafting run.',
          'Independent review findings and validation results are recorded in review.md.']
(FOLDER / 'delivery.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print('Revision validated; all literal excerpts match; isolated preview, delivery, and template proposal generated.')
