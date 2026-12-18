"""Compare two PDF revisions offline. Use the versions listed in README.md.

A structural finding is not a cryptographic signature validation. The report
contains digests of the extracted material and does not print document text.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import fitz


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(args):
    return subprocess.run(args, capture_output=True, check=True, timeout=120)


def page_item(page):
    image = page.get_pixmap(dpi=144, colorspace=fitz.csRGB, alpha=False, annots=True)
    links = page.get_links()
    return {
        'page': page.number + 1,
        'rgb_size': [image.width, image.height],
        'rgb_sha256': sha(image.samples),
        'text_sha256': sha(page.get_text('text').encode('utf-8')),
        'links_sha256': sha(json.dumps(links, sort_keys=True, default=str).encode('utf-8')),
        'link_count': len(links),
        'uri_count': sum(bool(link.get('uri')) for link in links),
    }


def measure(path, tmp):
    path = path.resolve(strict=True)
    raw = path.read_bytes()
    with fitz.open(path) as doc:
        cat = doc.pdf_catalog()
        af = doc.xref_get_key(cat, 'AF')[1]
        refs = re.findall(r'(\d+)\s+\d+\s+R', af)
        rels = [doc.xref_get_key(int(x), 'AFRelationship')[1] for x in refs]
        attachments = [
            {'bytes': len(doc.embfile_get(i)), 'sha256': sha(doc.embfile_get(i))}
            for i in range(doc.embfile_count())]
        pages = [page_item(page) for page in doc]
        result = {
            'bytes': len(raw), 'sha256': sha(raw), 'pdf_revisions': doc.version_count,
            'trailer_info_reference': doc.xref_get_key(-1, 'Info')[0] == 'xref',
            'title_available_via_pymupdf': bool(doc.metadata.get('title')),
            'author_available_via_pymupdf': bool(doc.metadata.get('author')),
            'document_level_c2pa_reference': '/C2PA_Manifest' in rels,
            'content_credentials_named': 'Content Credentials' in doc.embfile_names(),
            'embedded_files': attachments, 'pages': pages,
            'xmp_utf8_sha256': sha(doc.get_xml_metadata().encode('utf-8')),
            'poppler_text_sha256': sha(run(['pdftotext', '-enc', 'UTF-8', str(path), '-']).stdout),
        }
    run(['pdftoppm', '-r', '144', str(path), str(tmp / 'p')])
    rasters = sorted(tmp.glob('p-*.ppm'), key=lambda x: int(x.stem.split('-')[-1]))
    if len(rasters) != len(pages):
        raise ValueError('Page count mismatch between renderers')
    for page, raster in zip(pages, rasters):
        page['poppler_ppm_sha256'] = sha(raster.read_bytes())
    return result


def compare(before, after):
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        x, y = root / 'before', root / 'after'
        x.mkdir()
        y.mkdir()
        a, b = measure(before, x), measure(after, y)
    p, q = before.read_bytes(), after.read_bytes()
    delta = q[len(p):] if q.startswith(p) else None
    return {
        'versions': {'pymupdf': fitz.VersionBind, 'mupdf': fitz.VersionFitz,
                     **{c: run([c, '-v']).stderr.decode().splitlines()[0]
                        for c in ('pdftoppm', 'pdftotext')}},
        'original': a, 'saved': b, 'identical_bytes': p == q,
        'original_is_prefix': delta is not None,
        'appended_bytes': len(delta) if delta is not None else None,
        'append_sha256': sha(delta) if delta is not None else None,
        'all_page_checks_equal': a['pages'] == b['pages'],
        'poppler_text_equal': a['poppler_text_sha256'] == b['poppler_text_sha256'],
        'xmp_equal': a['xmp_utf8_sha256'] == b['xmp_utf8_sha256'],
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('saved', type=Path)
    files = parser.parse_args()
    print(json.dumps(compare(files.original, files.saved), indent=2))
