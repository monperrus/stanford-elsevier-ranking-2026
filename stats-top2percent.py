# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "matplotlib", "pycountry"]
# ///
"""Distribution of the top 2% scientists by country, by Swedish institution, and at KTH.

Usage: stats-top2percent.py [TABLE_1_CSV]

Outputs go to the current directory. If it has a README.md, its table of KTH scientists is updated.
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import pycountry
from matplotlib.patches import Rectangle

DEFAULT = "Table_1_Authors_career_2025_pubs_since_1788_wopp_extracted_202608.csv.gz"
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


def kth_table(kth):
    lines = ["| # | Scientist | Research field | Subfield | World rank |", "|--:|---|---|---|--:|"]
    columns = ["authfull", "sm-field", "sm-subfield-1", "rank (ns)"]
    for i, (name, field, subfield, rank) in enumerate(kth[columns].itertuples(index=False), 1):
        lines.append(f"| {i} | {name} | {field} | {subfield} | {int(rank):,} |")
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


# keep_default_na=False: a name or code such as "NA" is text, not a missing value.
df = pd.read_csv(
    sys.argv[1] if len(sys.argv) > 1 else DEFAULT, keep_default_na=False, low_memory=False
)

country_counts = df.loc[df["cntry"] != "", "cntry"].value_counts().rename(index=country_name)
print(f"Scientists: {len(df)}")
print("\nCountry distribution:")
print(country_counts.head(20).to_string())
bar_plot(
    country_counts.head(10), "Top 10 Countries", "Country", "skyblue", (12, 6),
    "top10_countries.png",
)

sweden = df[df["cntry"] == "swe"]
sweden.to_csv("sweden_data.csv", index=False)
institution_counts = sweden.loc[sweden["inst_name"] != "", "inst_name"].value_counts()
print(f"\nNumber of entries from Sweden: {len(sweden)}")
print("\nTop institutions in Sweden:")
print(institution_counts.head(10).to_string())
bar_plot(
    institution_counts.head(10), "Top 10 Institutions in Sweden", "Institution",
    "cornflowerblue", (14, 7), "top10_sweden_institutions.png", swedish=True,
)

kth = df[df["inst_name"] == KTH]
kth["authfull"].to_csv("kth_authors.csv", index=False)
print(f"\nNumber of entries from KTH: {len(kth)}")

readme = Path("README.md")
if readme.exists():
    text = readme.read_text(encoding="utf-8")
    before, rest = text.split(TABLE_START)
    after = rest.split(TABLE_END)[1]
    new = before + TABLE_START + kth_table(kth) + TABLE_END + after
    if new != text:
        readme.write_text(new, encoding="utf-8")
