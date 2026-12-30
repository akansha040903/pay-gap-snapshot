"""Step 1: turn the BLS Table 39 extract into tidy, analysis-ready CSVs.

Input : data/raw/bls_cps_table39_2023_2025.psv  (pipe-separated, no header, "-" = not published)
Output: data/clean/pay_gap_long.csv   one row per occupation per year (use this one in Tableau)
        data/clean/pay_gap_wide.csv   one row per occupation, years side by side
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
YEARS = [2023, 2024, 2025]
MIN_WORKERS = 100  # thousands of men AND of women, in every year, for the "reliable" flag

measures = ["workers_total_k", "median_total", "workers_men_k", "median_men",
            "workers_women_k", "median_women"]
cols = ["bls_row", "bls_level", "occupation"] + [f"{m}_{y}" for y in YEARS for m in measures]
raw = pd.read_csv(ROOT / "data/raw/bls_cps_table39_2023_2025.psv", sep="|", names=cols, na_values="-")

# BLS lists 22 major occupation groups; each detailed occupation sits below its group header.
GROUPS = {
    3: "Management", 37: "Business & financial", 68: "Computer & math",
    87: "Architecture & engineering", 112: "Life, physical & social science",
    140: "Community & social service", 157: "Legal", 164: "Education & library",
    177: "Arts, design, media & sports", 209: "Healthcare practitioners",
    257: "Healthcare support", 272: "Protective service", 293: "Food preparation & serving",
    306: "Building & grounds cleaning", 315: "Personal care & service", 337: "Sales",
    356: "Office & admin support", 412: "Farming, fishing & forestry",
    421: "Construction & extraction", 459: "Installation, maintenance & repair",
    497: "Production", 561: "Transportation & material moving",
}
BROADER = {1, 2, 67, 256, 336, 411, 496}  # umbrella rows that contain several groups

def row_type(r):
    if r == 0: return "All workers"
    if r in GROUPS: return "Occupation group"
    if r in BROADER: return "Umbrella"
    return "Occupation"

raw["row_type"] = raw.bls_row.map(row_type)
raw["occupation_group"] = raw.bls_row.map(GROUPS).ffill()
raw.loc[raw.row_type.isin(["All workers", "Umbrella"]), "occupation_group"] = "All"
raw = raw[raw.row_type != "Umbrella"].copy()

long = pd.concat([
    raw[["bls_row", "occupation", "occupation_group", "row_type"]].assign(
        year=y, **{m: raw[f"{m}_{y}"] for m in measures})
    for y in YEARS])
long["women_to_men_pct"] = (long.median_women / long.median_men * 100).round(1)
long["gap_pct"] = (100 - long.median_women / long.median_men * 100).round(1)
long["gap_dollars_week"] = long.median_men - long.median_women

big = (long.workers_men_k >= MIN_WORKERS) & (long.workers_women_k >= MIN_WORKERS) & long.gap_pct.notna()
long["reliable_sample"] = big.groupby(long.bls_row).transform("all").map({True: "Yes", False: "No"})
long = long.sort_values(["bls_row", "year"])
long.to_csv(ROOT / "data/clean/pay_gap_long.csv", index=False)

wide = long.pivot(index=["bls_row", "occupation", "occupation_group", "row_type", "reliable_sample"],
                  columns="year", values=["median_men", "median_women", "gap_pct"])
wide.columns = [f"{a}_{b}" for a, b in wide.columns]
# Change is calculated from unrounded gaps. Negative = gap narrowed.
r = raw.set_index("bls_row")
exact = lambda y: 100 - r[f"median_women_{y}"] / r[f"median_men_{y}"] * 100
wide = wide.reset_index()
wide["gap_change_pts_2023_2025"] = wide.bls_row.map((exact(2025) - exact(2023)).round(1))
wide.to_csv(ROOT / "data/clean/pay_gap_wide.csv", index=False)
print(f"long: {len(long)} rows | wide: {len(wide)} rows | reliable occupations: "
      f"{((wide.reliable_sample=='Yes') & (wide.row_type=='Occupation')).sum()}")
