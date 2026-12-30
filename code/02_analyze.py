"""Step 2: rank the gaps, measure the trend and draw the charts used in the README.

Input : data/clean/pay_gap_long.csv, data/clean/pay_gap_wide.csv
Output: images/*.png, data/clean/top_bottom_10.csv, data/clean/tableau_dashboard.csv, findings printed to the screen
"""
from pathlib import Path
import textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
long = pd.read_csv(ROOT / "data/clean/pay_gap_long.csv")
wide = pd.read_csv(ROOT / "data/clean/pay_gap_wide.csv")

BLUE, ORANGE, INK, MUTED, GRID = "#257de0", "#f47230", "#0b0b0b", "#52514e", "#e1e0d9"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
                     "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": INK, "figure.facecolor": "white"})
SOURCE = "Source: BLS Current Population Survey, Table 39. Full-time wage and salary workers. 2025 excludes October."

SHORT = {
    "Sales representatives of services, except advertising, insurance, financial services, and travel": "Sales reps, services",
    "First-line supervisors of production and operating workers": "Production supervisors",
    "Purchasing agents, except wholesale, retail, and farm products": "Purchasing agents",
    "Security guards and gambling surveillance officers": "Security guards",
    "Packaging and filling machine operators and tenders": "Packaging machine operators",
    "Driver/sales workers and truck drivers": "Truck & delivery drivers",
    "Credit counselors and loan officers": "Loan officers & credit counselors",
    "Packers and packagers, hand": "Hand packers",
}
short = lambda s: SHORT.get(s, s)

def clean_axes(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)

def finish(fig, title, sub, name):
    h = fig.get_figheight()
    fig.text(0.02, 1 - 0.22 / h, title, fontsize=16, fontweight="bold", va="top")
    fig.text(0.02, 1 - 0.62 / h, sub, fontsize=11, color=MUTED, va="top")
    fig.text(0.02, 0.12 / h, SOURCE, fontsize=8.5, color=MUTED)
    fig.savefig(ROOT / "images" / name, dpi=160)
    plt.close(fig)

# 1. Gap by occupation group
g = wide[wide.row_type == "Occupation group"].sort_values("gap_pct_2025")
allw = wide[wide.row_type == "All workers"].iloc[0]
fig, ax = plt.subplots(figsize=(10, 8.6))
ax.barh(g.occupation_group, g.gap_pct_2025, color=BLUE, height=0.68)
for i, v in enumerate(g.gap_pct_2025): ax.text(v - 0.4, i, f"{v:.1f}%", va="center", ha="right", fontsize=10, color="white", fontweight="bold")
ax.axvline(allw.gap_pct_2025, color=INK, lw=1.2, ls=(0, (4, 3)), zorder=0.5)
ax.text(allw.gap_pct_2025 + 0.5, -0.1, f"All workers: {allw.gap_pct_2025}%", fontsize=10, va="center")
ax.set_xlim(0, 45); ax.xaxis.grid(True, color=GRID); clean_axes(ax); ax.xaxis.set_major_formatter("{x:.0f}%")
ax.set_ylim(-0.8, len(g) - 0.3)
fig.subplots_adjust(left=0.29, right=0.97, top=0.88, bottom=0.08)
finish(fig, "Legal and sales have the widest pay gaps",
       "Percent by which women's median weekly pay falls below men's, 2025", "gap_by_group.png")

# 2. Ten largest and ten smallest gaps (occupations with a reliable sample)
occ = wide[(wide.row_type == "Occupation") & (wide.reliable_sample == "Yes")].copy()
occ["gap_exact"] = 100 - occ.median_women_2025 / occ.median_men_2025 * 100
occ = occ.sort_values("gap_exact", ascending=False)
top, bottom = occ.head(10), occ.tail(10).iloc[::-1]
pd.concat([top.assign(list="10 largest gaps"), bottom.assign(list="10 smallest gaps")]).drop(
    columns=["gap_exact", "bls_row"]).to_csv(ROOT / "data/clean/top_bottom_10.csv", index=False)
fig, axes = plt.subplots(2, 1, figsize=(10, 9.4), sharex=True)
for ax, d, t in ((axes[0], top, "10 largest gaps"), (axes[1], bottom, "10 smallest gaps (negative = women's median is higher)")):
    d = d.iloc[::-1]
    names = [short(x) for x in d.occupation]
    ax.barh(names, d.gap_pct_2025, color=BLUE, height=0.66)
    for i, v in enumerate(d.gap_pct_2025):
        ax.text(max(v, 0) + 0.5, i, f"{v:.1f}%", va="center", fontsize=10)
    ax.axvline(0, color=MUTED, lw=1); ax.xaxis.grid(True, color=GRID); clean_axes(ax)
    ax.set_title(t, loc="left", fontsize=12, fontweight="bold"); ax.set_xlim(-6, 42)
    ax.xaxis.set_major_formatter("{x:.0f}%")
fig.subplots_adjust(left=0.36, right=0.97, top=0.87, bottom=0.07, hspace=0.18)
finish(fig, "Loan officers have the widest gap; in purchasing, women's median is higher",
       f"Pay gap in 2025, {len(occ)} occupations with at least 100,000 men and 100,000 women each year",
       "top_bottom_10.png")

# 3. Trend: occupations that moved the same way in both years
picks = {"Narrowing": ["Software developers", "Personal care aides", "Couriers and messengers"],
         "Widening": ["Lawyers", "Accountants and auditors", "Registered nurses"]}
fig, axes = plt.subplots(2, 3, figsize=(10, 6.6), sharey=True)
for row, (lab, names) in enumerate(picks.items()):
    for ax, n in zip(axes[row], names):
        d = long[long.occupation == n]
        ax.plot(d.year, d.gap_pct, color=BLUE if lab == "Narrowing" else ORANGE, lw=2.2, marker="o", ms=8)
        for x, v in zip(d.year, d.gap_pct): ax.text(x, v + 1.9, f"{v:.1f}%", ha="center", fontsize=10)
        ax.set_title(f"{lab}: {n}", loc="left", fontsize=9.5, fontweight="bold")
        ax.set_xticks([2023, 2024, 2025]); ax.set_xlim(2022.6, 2025.4); ax.set_ylim(0, 26)
        ax.yaxis.grid(True, color=GRID); clean_axes(ax); ax.yaxis.set_major_formatter("{x:.0f}%")
        ax.tick_params(axis="y", colors=MUTED)
fig.subplots_adjust(left=0.07, right=0.98, top=0.82, bottom=0.11, hspace=0.38, wspace=0.12)
finish(fig, "Software narrowed its gap while law and accounting widened",
       "Pay gap by year; each occupation moved in the same direction in both years", "trend.png")

# Simple file for the Tableau dashboard: plain column names, chart lists already flagged
tab = long[["occupation", "occupation_group", "row_type", "year", "median_men", "median_women",
            "gap_pct", "reliable_sample"]].dropna(subset=["gap_pct"]).copy()
tab["Top Bottom List"] = tab.occupation.map(
    {**{o: "10 largest" for o in top.occupation}, **{o: "10 smallest" for o in bottom.occupation}}).fillna("Not listed")
tab["Trend List"] = tab.occupation.map({n: k for k, v in picks.items() for n in v}).fillna("Not listed")
tab.loc[tab.row_type == "Occupation", "occupation"] = tab.occupation.map(short)
tab.rename(columns={"occupation": "Occupation", "occupation_group": "Occupation Group", "row_type": "Row Type",
                    "year": "Year", "median_men": "Men Weekly Pay", "median_women": "Women Weekly Pay",
                    "gap_pct": "Pay Gap", "reliable_sample": "Reliable Sample"}).to_csv(
    ROOT / "data/clean/tableau_dashboard.csv", index=False)

# Findings
print("Overall gap:", allw.gap_pct_2023, allw.gap_pct_2024, allw.gap_pct_2025,
      "| $/week 2025:", allw.median_men_2025 - allw.median_women_2025)
print("Reliable occupations:", len(occ), "| narrowed:", (occ.gap_change_pts_2023_2025 < 0).sum(),
      "| widened:", (occ.gap_change_pts_2023_2025 > 0).sum())
p = long[(long.row_type == "Occupation") & (long.reliable_sample == "Yes")].assign(
    e=lambda d: 100 - d.median_women / d.median_men * 100).pivot(index="occupation", columns="year", values="e")
down, up = p[(p[2024] < p[2023]) & (p[2025] < p[2024])], p[(p[2024] > p[2023]) & (p[2025] > p[2024])]
print(f"\nNarrowed both years ({len(down)}):\n", down.round(1).to_string())
print(f"\nWidened both years ({len(up)}):\n", up.round(1).to_string())
print("\nTop/bottom 10:\n", pd.concat([top, bottom])[["occupation", "gap_pct_2025"]].to_string(index=False))
