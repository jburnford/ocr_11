# ocr_11: The London Gazette, 1665–1960

Machine-read text (Chandra 2) of every issue of the *London Gazette* from no. 1 (7 November 1665) to no. 42230
(27 December 1960): 32,279 issues, 954,781 scan pages. Nos. 1–23 were printed as *The Oxford Gazette*.

The page images were downloaded from [The Gazette](https://www.thegazette.co.uk/), the official public record, and
every issue in the manifest links to its page there. Code, notice segmentation and structured records built from
this text (colonial appointments linked to the Imperial Careers graph) are in
[jburnford/The_London_Gazette](https://github.com/jburnford/The_London_Gazette). The landing page for all the OCR
repositories is [jimclifford.ca/ocr](https://jimclifford.ca/ocr/).

This is raw OCR, uncorrected, as the model produced it.

## Layout

| Path | What |
|---|---|
| `manifest/issues.tsv` | One row per issue: issue number, title, date, scan pages, last printed page number, OCR settings and date, which fix pass (if any) the text comes from, licence, the issue's page on thegazette.co.uk (`source_url`), and the path of its text |
| `text/<decade>/<stem>/<stem>.md.gz` | The issue's text as gzipped Markdown. Tables are HTML `<table>` elements |
| `text/<decade>/<stem>/<stem>_metadata.json` | Chandra's metadata: scan pages, and for each page its size and token count |
| `scripts/build_ocr11.py` | Builds this tree from the OCR output |

`<stem>` is the PDF name, `gazette_` and the issue number padded to six digits. Issues are grouped in folders by
the decade of their date.

**No page breaks.** The text of each issue is one continuous file: this run did not mark where each page begins.
Cite a passage by issue and printed page, and use `source_url` to see the page. (`last_printed_page` is the
issue's last printed page number; the Gazette numbers its pages continuously through each year.)

**Dates** are as listed by The Gazette. Before 1752 most follow the Old Style year, which began on 25 March: no. 15
is dated 1 January 1665, after no. 14 of 28 December 1665. A few give the new year (no. 16, 4 January 1666).
Eight issues are listed with the wrong year (no. 40511 as 1995, for 1955); for these the date printed on the
issue is used, and `date_note` gives The Gazette's listing.

## OCR

Chandra 2 (`datalab-to/chandra-ocr-2`) served by vLLM, with running headers and footers kept, October–November
2026, on an NVIDIA GB10 workstation and A100 GPUs on the University of Saskatchewan's Plato cluster. Pages that hit
the output limit were read again, up to three times, with a repetition penalty and a higher limit; `fix_pass` says
which pass an issue's text comes from. The scripts are in
[The_London_Gazette/ocr](https://github.com/jburnford/The_London_Gazette/tree/main/ocr).

Known limits:
- 25 pages in 21 issues still end at the output limit, mostly dense numeric tables of the 1820s.
- Some pages are blank or nearly so. `near_empty_pages` counts the pages where the model wrote fewer than 20
  tokens (86 pages in all).
- Rows of large tables can slip; images are described in alt text, not included.
- Checked against the PDFs' own text layers, Chandra's text agrees at a median word overlap of 0.88–0.93.

## Licence

The Gazette publishes its content under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), and
this text is released under the same licence.

**Credit:** Contains public sector information from The Gazette (thegazette.co.uk), licensed under the Open
Government Licence v3.0.

The OGL does not cover the re-use of personal data. Issues from the twentieth century name people who may still be
living, in notices such as bankruptcies, naturalisations and honours: take care before re-using names from them.

## Citing

Cite the notice in the form The Gazette suggests, for example "Recorded in The Gazette (London Gazette), issue
42230, 27 December 1960", and this repository by its DOI (on Zenodo).

## Contact

Jim Clifford, HGIS Lab, University of Saskatchewan.
