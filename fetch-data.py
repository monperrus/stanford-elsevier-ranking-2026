# /// script
# requires-python = ">=3.12"
# dependencies = ["python-calamine"]
# ///
"""Download the official August 2026 tables (version 9) and convert them to gzipped CSV.

Usage: fetch-data.py [career|singleyr]   (default: both)
"""

import csv
import gzip
import hashlib
import io
import sys
import urllib.request

from python_calamine import CalamineWorkbook

# data.mendeley.com serves a bot challenge for the same path; this host does not.
BASE = "https://elsevier.digitalcommonsdata.com/public-files/datasets/btchxktzyw/files"
# table: (file id, SHA-256 of the Excel file)
TABLES = {
    "career": (
        "fb2e80e7-fa49-43e3-abe1-e31d15231314",
        "cf5fd523dcb369b066a41b901f861c703d696ca7d3be907a94ff6ec0f59e4ec1",
    ),
    "singleyr": (
        "a517a94c-3fb0-4cee-b97f-f2d476df66f0",
        "8bd46b5cbdc4de05ea09afc662623ca3059b4d705d4582045c5244edf94b02f5",
    ),
}


def cell(value):
    """Excel stores every number as a float: write whole numbers as integers."""
    return int(value) if isinstance(value, float) and value.is_integer() else value


def fetch(table):
    file_id, sha256 = TABLES[table]
    # The host refuses the default Python-urllib user agent.
    request = urllib.request.Request(
        f"{BASE}/{file_id}/file_downloaded", headers={"User-Agent": "top2-fetch/1.0"}
    )
    with urllib.request.urlopen(request) as response:
        xlsx = response.read()
    if hashlib.sha256(xlsx).hexdigest() != sha256:
        raise SystemExit(f"checksum mismatch: not the published version 9 {table} table")

    workbook = CalamineWorkbook.from_filelike(io.BytesIO(xlsx))
    sheet = workbook.get_sheet_by_name("Data", load_merged_cells=False)
    path = f"Table_1_Authors_{table}_2025_pubs_since_1788_wopp_extracted_202608.csv.gz"
    # mtime=0 and no file name in the header: the same input gives the same bytes.
    with open(path, "wb") as raw, gzip.GzipFile("", "wb", mtime=0, fileobj=raw) as zipped:
        with io.TextIOWrapper(zipped, encoding="utf-8", newline="") as out:
            writer = csv.writer(out, lineterminator="\n")
            writer.writerows([cell(v) for v in row] for row in sheet.to_python())


for name in sys.argv[1:] or TABLES:
    if name not in TABLES:
        raise SystemExit(f"unknown table {name!r}: choose from {', '.join(TABLES)}")
    fetch(name)
