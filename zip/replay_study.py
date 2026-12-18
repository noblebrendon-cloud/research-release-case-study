#!/usr/bin/env python3
"""Offline supplement to 'What Does It Mean to Reproduce a Research Release?'

Run with Python 3.12 or 3.13 on Linux after reviewing this script and
Research Release v1.0 (https://doi.org/10.5281/zenodo.25366675).
Usage: python3 -I -B replay_study.py Research-Release-v1.0.zip
Prints a JSON report. The input file is never modified. Only the exact
published package is accepted. The script runs its reviewed helper in
temporary directories. No internet access or third-party modules required.
A difference from the reference ZIP is a measurement, not a script error.

© 2026 Brendon R. Coleman. All rights reserved.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib

NAME = 'Research-Release-v1.0.zip'
REFERENCE = '468052036eea1168661f89ea25e35dd900058631decab5e7877be2ea34746f9c'
TOOL = 'research-release/scripts/release_zip.py'
EPOCH = 1704067200  # 2024-01-01 00:00 UTC
CONDITIONS = [('baseline', 0, '2026-12-17'),
              ('mtime_plus_one_day', 86400, '2026-12-17'),
              ('zip_date_plus_one_day', 0, '2026-12-18')]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def members(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if len(names) != 16 or len(set(names)) != 16 or z.testzip() is not None:
            raise ValueError('Unexpected archive membership or CRC failure')
        return {n: z.read(n) for n in names}


def pack(staging, folder, inv, day):
    folder.mkdir()
    output = folder / NAME
    command = [sys.executable, '-I', '-B', staging / TOOL,
               'pack', staging, output, '--date', day, '--inventory', inv]
    reported = json.loads(subprocess.check_output(command, cwd=folder, timeout=30))
    if reported['sha256'] != sha(output.read_bytes()):
        raise ValueError('Pack report and file differ')
    return output


def changed_positions(a, b):
    if len(a) != len(b):
        return None
    return [i for i, (u, v) in enumerate(zip(a, b)) if u != v]


def date_field_positions(path):
    # This small, fixed-format ZIP has standard local and central headers.
    # APPNOTE.TXT sections 4.3.7 and 4.3.12. Count both bytes of each date.
    b = path.read_bytes()
    with zipfile.ZipFile(path) as z:
        records = z.infolist()
    end = b.rindex(b'PK\x05\x06')
    pos = struct.unpack_from('<I', b, end + 16)[0]
    fields = set()
    for rec in records:
        local = rec.header_offset
        if b[local:local+4] != b'PK\x03\x04' or b[pos:pos+4] != b'PK\x01\x02':
            raise ValueError('Unexpected ZIP header')
        fields.update([local + 12, local + 13, pos + 14, pos + 15])
        pos += 46 + sum(struct.unpack_from('<HHH', b, pos + 28))
    return fields


def run(source, work):
    original = source.read_bytes()
    if sha(original) != REFERENCE:
        raise ValueError('Input does not match the published v1.0 checksum. Stopping before extraction.')
    # The original bytes are used for extraction to avoid reopening a changed file.
    frozen = work / NAME
    frozen.write_bytes(original)
    expected = members(frozen)
    with zipfile.ZipFile(frozen) as z:
        z.extractall(work / 'input')
    root = work / 'input' / Path(NAME).stem
    files = [f for f in root.rglob('*') if f.is_file()]
    if len(files) != 16:
        raise ValueError('Unexpected number of inputs')
    inventory = work / 'reviewed.json'
    inventory.write_bytes(subprocess.check_output(
        [sys.executable, '-I', '-B', root / TOOL, 'inventory', root], cwd=work, timeout=30))
    result = dict(python=platform.python_version(), interpreter=platform.python_implementation(),
                  zlib=zlib.ZLIB_RUNTIME_VERSION, system=platform.system(),
                  architecture=platform.machine(), reference_sha256=REFERENCE,
                  reference_bytes=len(original), conditions=[])
    for label, seconds, day in CONDITIONS:
        stamp = EPOCH + seconds
        for f in files:
            os.utime(f, (EPOCH, stamp))
        if any(p.stat().st_mtime != stamp for p in files):
            raise ValueError('File modification time did not take effect')
        pair = [pack(root, work / (label + str(i)), inventory, day) for i in range(2)]
        copies = [p.read_bytes() for p in pair]
        outputs = [members(p) for p in pair]
        a, b = copies
        if label == 'baseline':
            baseline = a
            fields = date_field_positions(pair[0])
        changed = changed_positions(baseline, a)
        result['conditions'].append(dict(
            condition=label, source_mtime=stamp, zip_date=day, sizes=list(map(len, copies)),
            sha256=list(map(sha, copies)), pair_identical=a == b,
            matches_published=[c == original for c in copies],
            identical_members=[sum(d.get(k) == expected[k] for k in expected) for d in outputs],
            order_preserved=[list(d) == list(expected) for d in outputs],
            differing_byte_count_vs_baseline=None if changed is None else len(changed),
            bytes_changed_outside_date_fields=None if changed is None else len(set(changed) - fields)))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    arg = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(run(arg.archive, Path(tmp)), indent=2))


if __name__ == '__main__':
    main()
