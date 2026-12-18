"""Check the frozen files and recorded observations using Python 3.12 or 3.13.
This is a consistency check. Use the separate scripts to rerun the measurements.
© 2026 Brendon R. Coleman. All rights reserved.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAPER = 'Research-Release-Case-Study-v1.0.pdf'
ZIP = '468052036eea1168661f89ea25e35dd900058631decab5e7877be2ea34746f9c'
LATER = 'a4680b0520a38498e809fa85786814e9e1cf2b4a063879c5f38da9fb0f9fbbf8'
EXPECTED = {
    PAPER, 'CITATION.bib', 'RIGHTS.txt', 'README.md', 'verify.py',
    'pdf/README.md', 'pdf/compare_pdf.py', 'pdf/library-copy.pdf',
    'pdf/draft-comparison.json', 'pdf/release-comparison.json',
    'zip/README.md', 'zip/replay_study.py',
    'zip/result-3.12.16.json', 'zip/result-3.13.5.json',
    'zip/verify-3.12.16.txt', 'zip/verify-3.13.5.txt',
}


def check(ok, label):
    if not ok:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    return (ROOT / name).read_text(encoding='utf-8')


def manifest():
    names = set()
    for line in read('SHA256SUMS.txt').splitlines():
        digest, name = line.split('  ', 1)
        check(name in EXPECTED and name not in names, 'Unexpected or repeated path')
        path = ROOT / name
        check(path.resolve() == path and path.is_file(), 'Invalid path ' + name)
        check(digest == sha(path.read_bytes()), 'Checksum mismatch for ' + name)
        names.add(name)
    check(names == EXPECTED, 'Missing manifest items')
    print(f'{len(names)} listed files match SHA256SUMS.txt.')


def zip_reports():
    for ver, zlib in [('3.12.16', '1.4'), ('3.13.5', '1.3.1')]:
        data = json.loads(read('zip/result-' + ver + '.json'))
        check((data['python'], data['zlib'], data['reference_sha256']) == (ver, zlib, ZIP), ver)
        cases = ['baseline', 'mtime_plus_one_day', 'zip_date_plus_one_day']
        for label, row in zip(cases, data['conditions'], strict=True):
            later = label == cases[-1]
            check(row['condition'] == label and row['pair_identical'], label)
            check(row['sha256'] == [LATER if later else ZIP] * 2, label)
            check(row['matches_published'] == [not later] * 2, label)
            check(row['identical_members'] == [16, 16] and row['order_preserved'] == [True]*2, label)
            check(row['sizes'] == [66691, 66691], label)
            check(row['differing_byte_count_vs_baseline'] == (32 if later else 0), label)
            check(row['bytes_changed_outside_date_fields'] == 0, label)
        log = read('zip/verify-' + ver + '.txt')
        check('Ran 27 tests' in log and '\nOK\n' in log and ZIP in log and
              'Rebuild matches the supplied archive byte for byte.' in log, ver)
    print('Recorded ZIP results agree. 6 pairs, 8/12 exact matches, two 27-test logs.')


def pdf_reports():
    for label, pages, size, links in [('draft', 3, 153709, 25), ('release', 4, 177132, 30)]:
        data = json.loads(read('pdf/' + label + '-comparison.json'))
        a, b = data['original'], data['saved']
        check(not data['identical_bytes'] and data['original_is_prefix'], label)
        check(a['bytes'] == size and b['bytes'] == size + 25128 and data['appended_bytes'] == 25128, label)
        check(data['all_page_checks_equal'] and data['xmp_equal'] and data['poppler_text_equal'], label)
        check(len(a['pages']) == pages and a['pages'] == b['pages'], label)
        check(sum(p['link_count'] for p in a['pages']) == links, label)
        check(a['pdf_revisions'] == 1 and b['pdf_revisions'] == 2, label)
        check(not a['embedded_files'] and len(b['embedded_files']) == 1, label)
        check(b['embedded_files'][0]['bytes'] == 24294 and b['document_level_c2pa_reference'], label)
        for key in ('title_available_via_pymupdf', 'author_available_via_pymupdf', 'trailer_info_reference'):
            check(a[key] and not b[key], label)
        if label == 'release':
            first = (ROOT / PAPER).read_bytes()
            second = (ROOT / 'pdf/library-copy.pdf').read_bytes()
            check(len(first) == size and len(second) == size + 25128, label)
            check(sha(first) == a['sha256'] and sha(second) == b['sha256'], label)
            check(second.startswith(first) and sha(second[size:]) == data['append_sha256'], label)
    print('PDF reports agree. Public PDF pair verified, including the 25,128-byte append.')


if __name__ == '__main__':
    manifest()
    zip_reports()
    pdf_reports()
