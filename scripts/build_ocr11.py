#!/usr/bin/env python3
"""Build the ocr_11 tree (The London Gazette, 1665-1960) from the Chandra 2 output on spark.

usage (on spark):  python3 -I build_ocr11.py OUT_DIR

Reads  /mnt/data/gazette/chandra2/<stem>/<stem>.md and <stem>_metadata.json   (final OCR, fix passes merged)
       /mnt/data/gazette/chandra2_fix{,2,3}/                                    (to record which pass each issue's text comes from)
       /mnt/data/gazette/metadata.csv                                          (issue number, date, last printed page, PDF name)
Writes OUT_DIR/text/<decade>/<stem>/<stem>.md.gz and <stem>_metadata.json, OUT_DIR/manifest/issues.tsv.
Nothing in the source tree is changed.
"""
import csv, filecmp, gzip, json, os, re, shutil, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

G = Path("/mnt/data/gazette")
OCR = G / "chandra2"
FIXES = [("3", G / "chandra2_fix3"), ("2", G / "chandra2_fix2"), ("1", G / "chandra2_fix")]
OUT = Path(sys.argv[1])
if (OUT / "text").exists():
    sys.exit(f"{OUT}/text exists; build into a new folder")

CONFIG = ("chandra (Python API, prompt ocr_layout, include_headers_footers=True), merged output without page markers"
          " | vllm, datalab-to/chandra-ocr-2 (Plato: --max-model-len 18000)")
CONFIG_FIX = "; re-read after hitting the output cap (repetition_penalty 1.1, fix pass {p})"

# Dates The Gazette lists wrongly, checked against the date printed on the issue's first page (2026-12-17).
DATE_FIX = {
    "gazette_001486": "12 February 1679",   # printed "February 16. 1679"; listed 12 February 1683
    "gazette_001539": "16 August 1680",     # printed "August 16. to Thursday August 19. 1680"; listed 1682
    "gazette_001829": "28 May 1683",        # printed "May 28. to Thursday May 31. 1683"; listed 1686
    "gazette_019748": "5 July 1839",        # printed "FRIDAY, JULY 5, 1839"; listed 1849
    "gazette_020684": "18 December 1846",   # printed "FRIDAY, DECEMBER 18, 1846"; listed 1864
    "gazette_025639": "2 November 1886",    # printed "TUESDAY, NOVEMBER 2, 1886"; listed 1889
    "gazette_027065": "24 March 1899",      # printed "FRIDAY, MARCH 24, 1899"; listed 1890
    "gazette_040511": "14 June 1955",       # printed "TUESDAY, 14 JUNE, 1955"; listed 1995
}

meta = {}
for d in csv.DictReader(open(G / "metadata.csv")):
    meta[Path(d["filename"]).stem] = d


def one(stem):
    src = OCR / stem
    md, mj = src / f"{stem}.md", src / f"{stem}_metadata.json"
    m = meta[stem]
    date, note = m["date"], ""
    if stem in DATE_FIX:
        date, note = DATE_FIX[stem], f"date as printed on the issue; The Gazette lists {m['date']}"
    year = re.findall(r"\b(1[6-9]\d\d)\b", date)[-1]
    dec = f"{year[:3]}0s"
    dest = OUT / "text" / dec / stem
    dest.mkdir(parents=True, exist_ok=True)
    with open(md, "rb") as fi, open(dest / f"{stem}.md.gz", "wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as fo:
            shutil.copyfileobj(fi, fo)
    shutil.copyfile(mj, dest / f"{stem}_metadata.json")
    j = json.load(open(mj))
    fix = ""
    for p, d in FIXES:
        f = d / stem / f"{stem}.md"
        if f.exists() and filecmp.cmp(f, md, shallow=False):
            fix = p
            break
    n = int(m["issue"])
    title = f"The {'Oxford' if n <= 23 else 'London'} Gazette, no. {n}"
    return [stem, n, title, date, note, year, j.get("num_pages", ""), m["pages"], md.stat().st_size,
            sum(1 for pg in j.get("pages", []) if (pg.get("token_count") or 0) < 20), fix,
            "Chandra 2 (datalab-to/chandra-ocr-2)", CONFIG + (CONFIG_FIX.format(p=fix) if fix else ""),
            time.strftime("%Y-%m-%d", time.gmtime(md.stat().st_mtime)), "OGL-UK-3.0",
            f"https://www.thegazette.co.uk/London/issue/{n}", f"text/{dec}/{stem}/{stem}.md.gz"]


if __name__ == "__main__":
    stems = sorted(p.name for p in OCR.iterdir() if p.is_dir())
    assert set(stems) == set(meta), (len(stems), len(meta))
    with ProcessPoolExecutor(8) as ex:
        rows = list(ex.map(one, stems, chunksize=64))
    rows.sort(key=lambda r: r[1])
    (OUT / "manifest").mkdir(parents=True, exist_ok=True)
    with open(OUT / "manifest" / "issues.tsv", "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["volume_id", "issue", "title", "date", "date_note", "year", "scan_pages", "last_printed_page", "md_bytes",
                    "near_empty_pages", "fix_pass", "ocr_engine", "ocr_config", "ocr_date", "licence", "source_url",
                    "text_path"])
        w.writerows(rows)
    print(len(rows), "issues;", sum(int(r[6] or 0) for r in rows), "scan pages")
