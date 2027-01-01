# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "matplotlib", "pycountry"]
# ///
"""Distribution of the top 2% scientists by country, by Swedish institution, and at KTH.

Usage: stats-top2percent.py [TABLE_1_CSV]

Outputs go to the current directory. Without argument, analyze the career-long and the
single-year tables (outputs of the latter end in _singleyr) and update the table of KTH
scientists in README.md. With an argument, analyze only that table.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import pycountry
from matplotlib.patches import Rectangle

CAREER = "Table_1_Authors_career_2025_pubs_since_1788_wopp_extracted_202608.csv.gz"
SINGLE_YEAR = "Table_1_Authors_singleyr_2025_pubs_since_1788_wopp_extracted_202608.csv.gz"
KTH = "The Royal Institute of Technology (KTH)"
TABLE_START, TABLE_END = "<!-- kth-table:start -->\n", "<!-- kth-table:end -->"


def country_name(code):
    country = pycountry.countries.get(alpha_3=code.upper())
    return getattr(country, "common_name", country.name) if country else code


def draw_swedish_flag(ax):
    """Draw the flag in the top right corner, with the official 16:10 proportions."""
    flag = ax.inset_axes([0.85, 0.72, 0.13, 0.24])
    flag.add_patch(Rectangle((0, 0), 16, 10, color="#006AA7", linewidth=0))
    flag.add_patch(Rectangle((5, 0), 2, 10, color="#FECC02", linewidth=0))
    flag.add_patch(Rectangle((0, 4), 16, 2, color="#FECC02", linewidth=0))
    flag.set(xlim=(0, 16), ylim=(0, 10), aspect="equal")
    flag.axis("off")


def kth_table(career, single_year):
    """One row per scientist, with the rank in each ranking, ordered by career rank."""
    # The tables have no author id. Within KTH, name and first publication year identify one.
    key, rank = ["authfull", "firstyr"], "rank (ns)"
    fields = ["sm-field", "sm-subfield-1"]
    both = career[key + fields + [rank]].merge(
        single_year[key + fields + [rank]],
        on=key + fields, how="outer", suffixes=("", " 2025"), validate="one_to_one",
    )
    if both.duplicated("authfull").any():
        raise SystemExit("a KTH name has different years or fields in the two tables")
    both = both.sort_values([rank, f"{rank} 2025"], na_position="last")
    lines = [
        "| # | Scientist | Research field | Subfield | Career rank | 2025 rank |",
        "|--:|---|---|---|--:|--:|",
    ]
    columns = ["authfull", *fields, rank, f"{rank} 2025"]
    for i, (name, field, subfield, *ranks) in enumerate(both[columns].itertuples(index=False), 1):
        cells = " | ".join("–" if pd.isna(r) else f"{int(r):,}" for r in ranks)
        lines.append(f"| {i} | {name} | {field} | {subfield} | {cells} |")
    return "\n".join(lines) + "\n"


def bar_plot(counts, title, xlabel, color, size, path, *, swedish=False):
    plt.figure(figsize=size)
    ax = counts.plot(kind="bar", color=color)
    if swedish:
        draw_swedish_flag(ax)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("Number of top 2% scientists")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def analyze(path, label="", suffix=""):
    """Print the distributions, write the graphs and CSV files, and return the KTH rows."""
    # keep_default_na=False: a name or code such as "NA" is text, not a missing value.
    df = pd.read_csv(path, keep_default_na=False, low_memory=False)

    country_counts = df.loc[df["cntry"] != "", "cntry"].value_counts().rename(index=country_name)
    print(f"Scientists: {len(df)}")
    print("\nCountry distribution:")
    print(country_counts.head(20).to_string())
    bar_plot(
        country_counts.head(10), f"Top 10 Countries{label}", "Country", "skyblue", (12, 6),
        f"top10_countries{suffix}.png",
    )

    sweden = df[df["cntry"] == "swe"]
    sweden.to_csv(f"sweden_data{suffix}.csv", index=False)
    institution_counts = sweden.loc[sweden["inst_name"] != "", "inst_name"].value_counts()
    print(f"\nNumber of entries from Sweden: {len(sweden)}")
    print("\nTop institutions in Sweden:")
    print(institution_counts.head(10).to_string())
    bar_plot(
        institution_counts.head(10), f"Top 10 Institutions in Sweden{label}", "Institution",
        "cornflowerblue", (14, 7), f"top10_sweden_institutions{suffix}.png", swedish=True,
    )

    kth = df[df["inst_name"] == KTH]
    kth["authfull"].to_csv(f"kth_authors{suffix}.csv", index=False)
    print(f"\nNumber of entries from KTH: {len(kth)}")
    return kth


def update_readme(table):
    readme = Path("README.md")
    text = readme.read_text(encoding="utf-8")
    before, rest = text.split(TABLE_START)
    after = rest.split(TABLE_END)[1]
    new = before + TABLE_START + table + TABLE_END + after
    if new != text:
        readme.write_text(new, encoding="utf-8")


if len(sys.argv) > 1:
    analyze(sys.argv[1])
else:
    print("=== Career-long ===")
    career = analyze(CAREER, ", career-long")
    print("\n=== Single year 2025 ===")
    single_year = analyze(SINGLE_YEAR, ", single year 2025", "_singleyr")
    update_readme(kth_table(career, single_year))
