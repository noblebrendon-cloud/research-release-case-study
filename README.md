# What Does It Mean to Reproduce a Research Release?

Brendon R. Coleman · Working paper v1.0 · December 18, 2026

[Read the paper](Research-Release-Case-Study-v1.0.pdf) · [Zenodo record](https://doi.org/10.5281/zenodo.25368544) · [GitHub release](https://github.com/noblebrendon-cloud/research-release-case-study/releases/tag/v1.0)

When two builds agree with each other, did either one reproduce the file a reader downloaded? A second question arose during writing. Can a PDF change while every page still looks the same?

## Findings

| Comparison | Agreed | Differed |
| --- | --- | --- |
| Twelve rebuilds of Research Release v1.0 | All six pairs agreed internally. Every build contained the same 16 files. | Only eight matched the published archive. Advancing the ZIP date by one day changed 32 bytes in each of the other four. |
| Three-page working draft saved and retrieved | Page images within each renderer, text, 25 links and XMP metadata | The retrieved PDF gained 25,128 bytes. PyMuPDF returned empty title and author fields. |
| Four-page publication, tested after export | Page images within each renderer, text, 30 links and XMP metadata | The same size increase and metadata behavior recurred. Both copies are included. |

Each retrieved PDF preserved its entire export as a byte prefix. The added revision contains a 24,294-byte Content Credentials file with a C2PA manifest relationship. The comparison did not validate a signature, identify the signer or determine which step added the update. It does not establish authorship. These observations concern two files on one storage and retrieval path.

The standalone PDF is the four-page export. Its SHA-256 is `7bef709ab8158babc86beacc23a22c2deddc2337ff9c7831a36bfdcc0129e3d0`. The retrieved copy in `pdf/library-copy.pdf` has SHA-256 `03541f9388d53544e5622794a0db111d762cd8960da22426555597935f6da4c7`. The paper reports the earlier draft in Table 2. The supplementary comparison of the public edition took place after the text was fixed. The two draft files remain private.

## Check the package

Use the named asset `Research-Release-Case-Study-v1.0.zip`. Verify its SHA-256 against the GitHub release notes, then extract it and enter its top-level directory. GitHub also generates source archives with different packaging. The repository includes CI configuration outside the named ZIP.

With Python 3.12 or 3.13, run the following offline check.

```sh
python3 -I -B verify.py
```

This checks the manifest, the PDF prefix and the consistency of the recorded results. It does not execute the experiments. The manifest excludes itself. Compare the archive digest to a trusted external record to check the entire package.

## Repeat the measurements

- **ZIP study.** See [the rebuild instructions](zip/README.md) for the separate [workflow input](https://doi.org/10.5281/zenodo.25366675), its expected digest and the recorded Python and zlib versions. The study uses two environments on one Linux host. Twelve technical repeats provide no population estimate. The two verifier logs each record 27 additional tests of the workflow.
- **PDF study.** See [the comparison instructions](pdf/README.md) for the exact commands and dependencies. The two JSON reports distinguish the private draft measurements from the repeat on the public edition.

## Citation and responsibility

Coleman, B. R. (2026). *What Does It Mean to Reproduce a Research Release?* (Version 1.0) [Working paper]. Zenodo. https://doi.org/10.5281/zenodo.25368544

[Download BibTeX](CITATION.bib). This paper has not undergone peer review. Brendon R. Coleman directed the research, chose the release terms and authorized publication. ChatGPT helped implement and test the workflow, drafted and revised the text, and assisted with publication. The evaluation was not independent of the implementation.

© 2026 Brendon R. Coleman. [All rights reserved](RIGHTS.txt).
