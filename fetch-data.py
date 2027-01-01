# /// script
# requires-python = ">=3.12"
# dependencies = ["python-calamine"]
# ///
"""Download the official August 2026 career table (version 9) and convert it to a gzipped CSV."""

import csv
import gzip
import hashlib
import io
import urllib.request

from python_calamine import CalamineWorkbook

NAME = "Table_1_Authors_career_2025_pubs_since_1788_wopp_extracted_202608"
# data.mendeley.com serves a bot challenge for the same path; this host does not.
URL = (
    "https://elsevier.digitalcommonsdata.com/public-files/datasets/btchxktzyw/files/"
    "fb2e80e7-fa49-43e3-abe1-e31d15231314/file_downloaded"
)
SHA256 = "cf5fd523dcb369b066a41b901f861c703d696ca7d3be907a94ff6ec0f59e4ec1"


def cell(value):
    """Excel stores every number as a float: write whole numbers as integers."""
    return int(value) if isinstance(value, float) and value.is_integer() else value


# The host refuses the default Python-urllib user agent.
request = urllib.request.Request(URL, headers={"User-Agent": "top2-fetch/1.0"})
with urllib.request.urlopen(request) as response:
    xlsx = response.read()
if hashlib.sha256(xlsx).hexdigest() != SHA256:
    raise SystemExit("checksum mismatch: the file is not the published version 9 table")

workbook = CalamineWorkbook.from_filelike(io.BytesIO(xlsx))
sheet = workbook.get_sheet_by_name("Data", load_merged_cells=False)
# mtime=0 and no file name in the header: the same input gives the same bytes.
with open(f"{NAME}.csv.gz", "wb") as raw, gzip.GzipFile("", "wb", mtime=0, fileobj=raw) as zipped:
    with io.TextIOWrapper(zipped, encoding="utf-8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerows([cell(v) for v in row] for row in sheet.to_python())
