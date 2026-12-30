# TalentFlow — HR Dashboard

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![SQL](https://img.shields.io/badge/SQL%20Star%20Schema-4479A1?style=for-the-badge&logo=mysql&logoColor=white) ![Power BI](https://img.shields.io/badge/Power%20BI%20%2F%20DAX-F2C811?style=for-the-badge&logo=powerbi&logoColor=black) ![HR Analytics](https://img.shields.io/badge/HR%20Analytics-0E6E6E?style=for-the-badge)

</div>

**Interactive HR funnel and attrition analytics dashboard** built on the IBM HR
Analytics Employee Attrition dataset (1,470 employees) joined with a 5,000-record
applicant tracking (ATS) funnel. A dark-theme, formal corporate dashboard with
donut, pie, line, bar and funnel charts, cross-filtering and smart insights —
designed to answer two questions every HR leader asks: *why are people leaving,
and where is hiring getting stuck?*

**Author:** Jyoti Sharma, Talent Acquisition / HR Operations professional,
Surat, Gujarat
**LinkedIn:** [linkedin.com/in/jyoti-sharma-7aa499256](https://linkedin.com/in/jyoti-sharma-7aa499256)

---

## Overview

TalentFlow combines workforce attrition analysis with recruitment funnel
analytics in one view:

- **Attrition & cost** — who is leaving, from which department and role, and
  what each exit costs the business.
- **Hiring funnel** — how 5,000 applications convert through Screening,
  Interview and Offer stages into 749 hires, and which source delivers the
  best candidates.
- **Pay equity signal** — compa-ratio analysis showing how pay relative to the
  internal market median relates to attrition risk.

The headline: **237 exits cost an estimated $6.81M**, the Sales Representative
role loses people at 39.8%, employees working overtime leave at roughly
**3× the rate** of those who don't, and referral candidates convert
**6.7× better** than agency candidates. Pay-band correction, an overtime cap
and shifting agency spend into a referral programme would recover a large
share of that cost.

## Key Metrics

| Metric | Value |
|---|---|
| Employees analysed | 1,470 |
| Attrition rate | 16.1% (237 exits) |
| Estimated attrition cost | $6.81M ($6,807,246) |
| Applications tracked | 5,000 |
| Hires | 749 |
| Median time-to-hire | 37 days |

Attrition cost assumes each exit costs **50% of annual salary** (rehiring,
training and productivity loss — a standard industry rule of thumb).

## Key Findings

1. **Sales is the attrition hotspot.** The Sales department loses 20.6% of its
   people — the highest of any department. At role level, Sales Representative
   attrition is 39.8%, Laboratory Technician 23.9% and HR 23.1%, while
   Research Director sits at just 2.5%.
2. **Overtime triples attrition risk.** Employees working overtime leave at
   30.5%, versus 10.4% for those who don't.
3. **Leavers earn less.** Median monthly income of employees who left is
   $3,202, compared with $5,204 for those who stayed — a gap of about $2,000.
4. **Below-market pay predicts exits.** Employees with a compa-ratio below
   0.80 (paid more than 20% under the role median) leave at 21.9%; those in
   the 0.90–1.00 band leave at 14.6%.
5. **The Interview stage is the funnel bottleneck.** 5,000 applications →
   3,085 screened (61.7%) → 1,601 interviewed (51.9% conversion) → 914 offers
   (57.1%) → 749 hires (81.9% offer acceptance). Median time-to-hire is
   37 days.
6. **Source quality varies dramatically.** Referral hire rate is 31.1%,
   Company Website 18.8%, LinkedIn 14.7%, Naukri 8.4% and Agency just 4.6%.

### Recommendations

- **Review Sales Representative pay bands** — the highest-attrition role is
  also among the lowest paid.
- **Cap sustained overtime** in high-attrition teams; it is the single
  strongest attrition signal in the data.
- **Reallocate agency spend to a referral programme** — referrals convert
  6.7× better than agency candidates.

## Dashboard Features

- **Dark-theme, formal corporate design** — attractive enough for a portfolio,
  restrained enough for a boardroom.
- **Mixed chart types matched to the data** — donut and pie charts for
  composition, line charts for trends over time, bar charts for department
  and role comparisons, and a funnel visual for stage-by-stage conversion.
- **Cross-filtering** — click any chart slice, bar or data point and the whole
  dashboard (KPIs included) recalculates for that segment. Filter by
  department, role, overtime status or hiring source to drill from the
  company-wide view down to a single team.
- **Smart insight callouts** — the key takeaway is surfaced next to each
  visual, so the story reads without hunting through numbers.
- **Two-page layout:**
  - *Page 1 — Executive Attrition & Cost Overview:* KPI cards, attrition rate
    and cost by department, attrition by role and by overtime.
  - *Page 2 — Recruitment Bottleneck & Compa-Ratio Matrix:* funnel conversion,
    source yield, and the compa-ratio band × attrition matrix.

### How to Use the Filters

1. Open `dashboard/index.html` in any modern browser — no server needed.
2. Click a department, role, source or chart segment to filter every visual
   and KPI card to that segment.
3. Click the same segment again (or the reset control) to clear the filter
   and return to the full 1,470-employee / 5,000-application view.
4. Combine filters — for example, Sales department + overtime — to isolate
   the highest-risk pockets.

## Data Sources

| Dataset | Source | Rows |
|---|---|---|
| Employees | IBM HR Analytics Employee Attrition dataset (Kaggle: `pavansubhasht/ibm-hr-analytics-attrition-dataset`) | 1,470 |
| ATS applications | Synthetic, generated in Python with realistic constraints (see below) | 5,000 |

**A note on honesty:** the IBM dataset is fictional sample data created by IBM
data scientists (as stated on its Kaggle page) — these are not a real
company's employees. The file itself is used as published; no rows were
invented. Real ATS logs are not public, so the applications dataset is
synthetic: roles and departments are drawn from the IBM file so the join is
realistic, stage dates always run in order
(applied ≤ screening ≤ interview ≤ offer ≤ hire), hiring follows seasonal
spikes (Jan–Mar, Sep–Oct), and the Interview stage is deliberately the
bottleneck.

**Compa-ratio** = an employee's monthly income ÷ the median monthly income for
the same job role and level. The IBM file has no external market salary, so
this is an *internal* market proxy.

Invalid rows are never silently deleted — they are moved to
`data/quarantine/` with a reason, preserving an audit trail.

## Tech Stack

- **Python** (pandas, NumPy, Matplotlib) — data generation, QA validation,
  compa-ratio calculation and dashboard build.
- **SQL (SQLite)** — star schema (`dim_employees`, `dim_job_roles`,
  `dim_date`, `fact_attrition`, `fact_applications`) with KPI views using
  `LAG()` window functions for stage conversion, median time-to-hire,
  attrition cost, compa-ratio matrix, source yield and seasonality.
- **HTML / CSS / JavaScript** — the interactive dashboard itself.
- **Power BI** — ready-to-use DAX measures and theme (see below).

A star schema is used instead of one flat table so fact tables (attrition,
applications) stay separate from dimensions (employees, roles, dates):
filtering in a BI tool is faster and no employee is double-counted.

## Project Structure

```
talentflow/
├── data/
│   ├── raw/            # IBM file + synthetic ATS raw data
│   ├── processed/      # QA-passed clean tables (employees.csv, applications.csv)
│   └── quarantine/     # Rejected rows, with reasons
├── src/
│   ├── generate_data.py    # ATS log generator (seasonal spikes, stage rules)
│   ├── validate_qa.py      # QA checks + compa-ratio + quarantine split
│   ├── load_db.py          # SQLite star schema load + KPI verification
│   └── build_dashboard.py  # Builds the HTML dashboard from SQL views
├── sql/
│   ├── 01_schema.sql   # Star schema definition
│   └── 02_views.sql    # KPI views (conversion, cost, compa matrix, yield)
├── dashboard/
│   ├── index.html                  # Interactive dashboard entry point
│   ├── page1-attrition.html        # Executive Attrition & Cost Overview
│   ├── page2-funnel-compa.html     # Recruitment Bottleneck & Compa-Ratio
│   ├── screenshots/                # Dashboard screenshots
│   └── theme.json                  # Power BI theme
├── docs/
│   ├── powerbi-guide.md        # DAX measures + Power BI build guide
│   └── walkthrough-script.md   # 2-minute demo walkthrough script
└── requirements.txt
```

## Getting Started

```bash
pip install pandas numpy matplotlib
python src/generate_data.py    # generate the ATS application log
python src/validate_qa.py      # QA checks, compa-ratio, quarantine split
python src/load_db.py          # load star schema, verify KPIs
python src/build_dashboard.py  # build the dashboard HTML
```

Then open `dashboard/index.html` in your browser.

## Power BI / DAX Notes

Power BI Desktop runs only on Windows, so this project ships the interactive
HTML dashboard plus everything needed to rebuild the same two-page report in
Power BI in about 30–40 minutes: the processed CSVs, a matching theme
(`dashboard/theme.json`) and copy-paste-ready DAX measures in
`docs/powerbi-guide.md`.

To build the `.pbix`:

1. In Power BI Desktop, **Get Data → Text/CSV** and import
   `data/processed/employees.csv` and `data/processed/applications.csv`.
2. In Model view, relate the tables on `job_role` and `department` (if a
   many-to-many relationship appears, add a `dim_job_roles` table — the
   structure is in `sql/01_schema.sql`).
3. Add the DAX measures below via **New Measure**.
4. Import the theme via **View → Themes → Browse** → `dashboard/theme.json`.
5. Build Page 1 and Page 2 to match the dashboard screenshots, then save as
   `dashboard/report.pbix`.

Core DAX measures:

```dax
Total Employees = COUNTROWS(employees)

Attrition Count =
CALCULATE(COUNTROWS(employees), employees[attrition] = "Yes")

Attrition Rate % =
DIVIDE([Attrition Count], [Total Employees])

-- Each exit costs 50% of annual salary
Attrition Cost =
SUMX(
    FILTER(employees, employees[attrition] = "Yes"),
    employees[annual_salary] * 0.5
)

Avg Compa Ratio = AVERAGE(employees[compa_ratio])

Below Market Employees =
CALCULATE(COUNTROWS(employees), employees[compa_ratio] < 0.85)

Total Applications = COUNTROWS(applications)

Hires =
CALCULATE(COUNTROWS(applications), applications[outcome] = "Hired")

Hire Rate % = DIVIDE([Hires], [Total Applications])

Interview Conversion % =
DIVIDE(
    CALCULATE(COUNTROWS(applications), NOT ISBLANK(applications[interview_date])),
    CALCULATE(COUNTROWS(applications), NOT ISBLANK(applications[screening_date]))
)

Median Time to Hire (days) =
MEDIANX(
    FILTER(applications, applications[outcome] = "Hired"),
    DATEDIFF(applications[applied_date], applications[hire_date], DAY)
)
```

The compa-ratio band for the Page 2 matrix is a calculated column:

```dax
Compa Band =
SWITCH(TRUE(),
    employees[compa_ratio] < 0.80, "Below 0.80",
    employees[compa_ratio] < 0.90, "0.80-0.90",
    employees[compa_ratio] < 1.00, "0.90-1.00",
    employees[compa_ratio] < 1.10, "1.00-1.10",
    "Above 1.10")
```

---

## Author

**Jyoti Sharma** — Talent Acquisition / HR Operations professional based in
Surat, Gujarat, India, with experience across end-to-end hiring, HR operations
and HR analytics.

Connect on LinkedIn:
[linkedin.com/in/jyoti-sharma-7aa499256](https://linkedin.com/in/jyoti-sharma-7aa499256)
