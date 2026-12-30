# Workforce Pay Gap Snapshot (2023–2025)

**Where are pay gaps between women and men largest, which occupations are closing them, and what could employers do?**

An analysis of official U.S. Bureau of Labor Statistics data on full-time workers, built with Python (pandas) and Tableau Public.

<!-- DASHBOARD: after publishing, replace this whole line with:  **[View the interactive Tableau dashboard](PASTE-YOUR-LINK)**  -->

## Key findings

1. **The overall gap widened two years in a row.** Women's median weekly pay was 16.4% below men's in 2023, 17.3% in 2024 and 17.9% in 2025: $1,089 against $1,326, or $237 a week.
2. **Gaps vary widely by occupation.** Legal (40.8%) and sales (28.0%) have the widest gaps of the 22 occupation groups; healthcare support has the narrowest (6.5%). Among individual occupations, credit counselors and loan officers have the largest gap (36.7%), while women's median is 4.3% *higher* than men's among purchasing agents.
3. **More occupations are widening than closing.** Of 74 occupations with a reliable sample, 34 narrowed their gap from 2023 to 2025 and 40 widened it. Software developers cut theirs from 12.0% to 5.5%, while lawyers went from 7.0% to 19.7% and accountants from 8.5% to 18.8%.

![Pay gap by occupation group](images/gap_by_group.png)
![Ten largest and ten smallest gaps](images/top_bottom_10.png)
![Occupations narrowing and widening](images/trend.png)

## Recommendations for employers

1. **Run a pay audit every year, comparing like with like** (same job, level and location). Start with roles where the national gap is widest: lending, financial advice, retail sales and production supervision.
2. **Publish pay bands and the rules for commission and bonuses.** Several of the widest gaps are in jobs where variable pay is common, such as financial advisors, insurance agents and retail sales.
3. **Track who holds the higher-paid roles, not only pay within a role.** In legal occupations, 78% of men are lawyers compared with 46% of women. That is a large part of why the group gap (40.8%) is double the gap among lawyers (19.7%).

The one-page version is in [WRITEUP.md](WRITEUP.md).

## Data

U.S. Bureau of Labor Statistics, Current Population Survey, Table 39, *Median weekly earnings of full-time wage and salary workers by detailed occupation and sex*: [2025](https://www.bls.gov/cps/cpsaat39.htm), [2024](https://www.bls.gov/cps/data/aa2024/cpsaat39.htm), [2023](https://www.bls.gov/cps/data/aa2023/cpsaat39.htm).

| File | What it is |
|---|---|
| `data/raw/bls_cps_table39_2023_2025.psv` | The 176 BLS rows (of 595) that publish both a men's and a women's median in at least one year |
| `data/clean/pay_gap_long.csv` | One row per occupation per year |
| `data/clean/pay_gap_wide.csv` | One row per occupation, with the 2023–2025 change |
| `data/clean/tableau_dashboard.csv` | Trimmed version that feeds the Tableau dashboard |
| `data/clean/top_bottom_10.csv` | The ten largest and ten smallest gaps in 2025 |

## Method

- **Pay gap** = 100% − (women's median weekly earnings ÷ men's median weekly earnings). A negative gap means women's median is higher.
- **Reliable sample:** rankings and trend counts use only the 74 occupations with at least 100,000 men *and* 100,000 women in all three years. Smaller occupations swing sharply from year to year.
- **Narrowing or widening** compares the 2025 gap with the 2023 gap, in percentage points.

## Limits

- This is an **unadjusted** gap. It does not control for hours, experience, education, seniority or location, so it does not by itself measure unequal pay for equal work.
- These are survey estimates and the published table has no margins of error, so small changes may be noise.
- BLS's 2025 figures average 11 months, because October was not collected during the federal government shutdown. BLS says 2025 is not strictly comparable with other years.

## Run it yourself

```bash
pip install -r requirements.txt
python code/01_clean.py
python code/02_analyze.py
```

Python code was written with AI assistance (Claude).

**Akansha** · MS Business Analytics & AI, UT Dallas · [github.com/akansha040903](https://github.com/akansha040903)
