# Comparing the two editions of the PDF

The paper reports a three-page draft observation. After the revised four-page manuscript was fixed, the agent repeated the procedure. Each time it exported a PDF, saved it to ChatGPT Library and retrieved the saved file. Each JSON report compares one export with its own retrieved copy.

| Report | Export | Retrieved | Availability |
| --- | ---: | ---: | --- |
| draft-comparison.json | 153,709 bytes | 178,837 bytes | Measurements only. The drafts remain private. |
| release-comparison.json | 177,132 bytes | 202,260 bytes | Both files are in this package. |

## Reproduce the public comparison

Run from the top of the unpacked supplement in an environment with Python 3.12.16 and PyMuPDF 1.26.6 (MuPDF 1.26.11). The recorded command-line tools were pdftoppm 26.05.0 and pdftotext 25.03.0. All commands below run offline. Write the new report outside the package.

```sh
python3 -I -B pdf/compare_pdf.py Research-Release-Case-Study-v1.0.pdf pdf/library-copy.pdf > ../comparison.json
diff -u pdf/release-comparison.json ../comparison.json
```

Review differences by field. Versions, fonts, platform and library builds can affect output. The script renders at 144 dpi, hashes MuPDF RGB samples and Poppler PPM files separately, checks text with two extractors and compares PyMuPDF link records. Compare the two files within each tool. Renderers may differ from one another. The XMP digest covers the UTF-8 encoding returned by the reader. The title and author flags reflect only the PyMuPDF metadata interface.

The saved PDF contains an extra revision. Its final trailer lacks the direct Info reference observed in the original trailer. The script checks embedded file sizes, names and the C2PA relationship without executing the contents. It does not validate credentials. The two appended updates have equal lengths and distinct hashes. The reports let readers check that observation without access to the earlier draft text. An independent replay of the original storage operation would require the same service and is outside this offline comparison.
