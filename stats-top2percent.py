# /// script
# requires-python = ">=3.12"
# dependencies = ["pandas", "matplotlib"]
# ///
"""Distribution of the top 2% scientists by country, by Swedish institution, and at KTH.

Usage: stats-top2percent.py [TABLE_1_CSV]   (outputs go to the current directory)
"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DEFAULT = "Table_1_Authors_career_2025_pubs_since_1788_wopp_extracted_202608.csv.gz"
KTH = "The Royal Institute of Technology (KTH)"


def bar_plot(counts, title, xlabel, color, size, path, **ticks):
    plt.figure(figsize=size)
    counts.plot(kind="bar", color=color)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel("Count")
    plt.xticks(rotation=45, **ticks)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


# keep_default_na=False: a name or code such as "NA" is text, not a missing value.
df = pd.read_csv(
    sys.argv[1] if len(sys.argv) > 1 else DEFAULT, keep_default_na=False, low_memory=False
)

country_counts = df.loc[df["cntry"] != "", "cntry"].value_counts()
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
    "cornflowerblue", (14, 7), "top10_sweden_institutions.png", ha="right",
)

kth = df[df["inst_name"] == KTH]
kth["authfull"].to_csv("kth_authors.csv", index=False)
print(f"\nNumber of entries from KTH: {len(kth)}")
