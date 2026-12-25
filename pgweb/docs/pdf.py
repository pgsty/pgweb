"""Chinese PostgreSQL manuals published independently of the website."""
import json
from pathlib import Path


PDF_REPOSITORY_BASE = 'https://repo.pigsty.cc/doc/postgresql'
# Published sizes keep the original download labels without probing the CDN on each request.
PDF_SIZES = json.loads((Path(__file__).resolve().parents[2] / 'data/manual_pdfs.json').read_text(encoding='utf-8'))


def pdf_url(version, paper):
    return f'{PDF_REPOSITORY_BASE}/{version}/postgresql-{version}-{paper}-zh_CN.pdf'


def pdf_resources(version, *, us_label='US PDF'):
    """Use the published major, including the .0 in versions such as 9.0."""
    sizes = PDF_SIZES.get(str(version), {})
    return [
        {'label': label, 'bytes': sizes[paper], 'url': pdf_url(version, paper)}
        for paper, label in (('A4', 'A4 PDF'), ('US', us_label)) if sizes.get(paper)
    ]
