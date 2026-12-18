# Rebuilding Research Release v1.0

Working paper v1.0 supplement, December 18, 2026
Brendon R. Coleman. All rights reserved.

This folder contains the follow-up experiment for “What Does It Mean to Reproduce a Research Release?” ChatGPT prepared the script and ran the checks. The original workflow and its published ZIP remain unchanged. The paper and supplement have a separate DOI, https://doi.org/10.5281/zenodo.25368544.

## Input

Download the named asset Research-Release-v1.0.zip from the version record at https://doi.org/10.5281/zenodo.25366675 or the GitHub release at https://github.com/noblebrendon-cloud/research-release/releases/tag/v1.0. GitHub’s automatic source bundles differ from the named ZIP. The ZIP is excluded from this supplement.

The expected SHA-256 is 468052036eea1168661f89ea25e35dd900058631decab5e7877be2ea34746f9c. Check this against the public record and review the code before execution. The script will only unpack the matching archive. It invokes the helper inside the ZIP in temporary directories, so no credentials, account or network connection are needed for the run itself.

## Reproduce the follow-up experiment

Place the ZIP beside replay_study.py. From that directory run the following command in the desired Python environment.

```sh
python3 -I -B replay_study.py Research-Release-v1.0.zip
```

The script writes a single JSON object to standard output. The two result files are the captured outputs for CPython 3.12.16 with zlib 1.4 and CPython 3.13.5 with zlib 1.3.1 on the same x86-64 Linux host. The input was the archived Zenodo copy. Each run packs the 16 files twice in each of three conditions. Timestamps 1704067200 and 1704153600 are midnight UTC on January 1 and 2, 2024. The ZIP date is 2026-12-17 except in the last condition, which uses 2026-12-18. The second date is an experimental input.

For each condition, sizes, SHA-256 digests, identical file counts, order flags and comparisons to the reference are reported separately for both runs. Byte difference counts compare the first run in that condition with the first baseline in its runtime. When lengths differ, the offset comparison is undefined. The parser inspects only the small, conventional ZIP headers generated in this study. See PKWARE, APPNOTE.TXT, sections 4.3.7 and 4.3.12, https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT.

All six pairs matched internally. Eight of the 12 builds matched the published ZIP. All four builds using the later ZIP date instead yielded a4680b0520a38498e809fa85786814e9e1cf2b4a063879c5f38da9fb0f9fbbf8. Each difference fell in a date field. This is one case with technical repeats. The proportions do not estimate a general success rate.

## Separate checks of the published verifier

The two verify logs are separate from the 12 builds. They capture fresh runs of the original verifier extracted from the Zenodo download and compared with the named GitHub asset. To repeat, extract a verified Zenodo copy into a clean directory. Place the GitHub ZIP beside the extracted top-level folder and run the following inside that folder.

```sh
python3 -I -B verify_release.py --archive ../Research-Release-v1.0.zip
```

Each recorded invocation passed 27 tests. Durations may vary. The package manifest covers both logs, both JSON results, the script and this note.
