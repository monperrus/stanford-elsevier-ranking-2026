# Top 2% Scientists Analysis, 2026 ranking

This repository contains scripts and data for analyzing the "Top 2% Scientists" dataset from Stanford/Elsevier, [version 9, August 2026](https://elsevier.digitalcommonsdata.com/datasets/btchxktzyw/9). The analysis focuses on the distribution of top scientists by country and institution, with a particular focus on Sweden and KTH (Royal Institute of Technology).

It is the successor of [top2-2023](https://github.com/monperrus/top2-2023), with the same method.

Martin Monperrus, January 2027

## Dataset

`Table_1_Authors_career_2025_pubs_since_1788_wopp_extracted_202608.csv.gz` is the career-long table: 243,949 scientists, citations up to the end of 2025, Scopus snapshot of August 1, 2026. It is the "Data" sheet of the official Excel file, converted by `fetch-data.py`, and compressed because the plain CSV exceeds GitHub's 100 MB file limit. It contains:

- Author names
- Institutions
- Countries
- Publication metrics
- Rankings
- Research fields

## Results

- Sweden: 3,661 scientists (3,353 in the 2023 data), 1.5% of the list in both.
- KTH: 230 scientists (213 in the 2023 data), 4th Swedish institution.

![Top 10 Countries](top10_countries.png)

![Top 10 Swedish Institutions](top10_sweden_institutions.png)

**Do not read the institution counts as a trend since 2023.** The dataset gives one affiliation label per author, and more authors now carry the label of a faculty, a department or a hospital instead of the university. For example, Göteborgs Universitet goes from 295 to 161, while 131 authors are now listed under "Sahlgrenska Akademin", its medical faculty. The counts here use the labels as published, without merging them.

## Outputs

`stats-top2percent.py` generates:

1. `top10_countries.png` - the 10 countries with the most top scientists
2. `top10_sweden_institutions.png` - the 10 institutions in Sweden with the most top scientists
3. `sweden_data.csv` - subset of the data with only the scientists in Sweden
4. `kth_authors.csv` - list of scientists from KTH in the top 2%

## Usage

```bash
uv run stats-top2percent.py   # the analysis
uv run fetch-data.py          # only to rebuild the .csv.gz from the official file (100 MB download)
```

## Requirements

- Python 3.12 or later
- pandas and matplotlib (python-calamine for `fetch-data.py`), installed by `uv run`

## License

Scripts: CC-by-SA. Data: Ioannidis, John P.A. (2026), "August 2026 data-update for 'Updated science-wide author databases of standardized citation indicators'", Elsevier Data Repository, V9, [doi:10.17632/btchxktzyw.9](https://doi.org/10.17632/btchxktzyw.9), [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0).
