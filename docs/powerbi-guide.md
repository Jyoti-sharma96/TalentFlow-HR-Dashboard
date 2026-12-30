# Power BI Guide — TalentFlow (.pbix khud banana hoga)

**Saaf baat:** Power BI `.pbix` file Linux par nahi banti (Power BI Desktop sirf Windows par
chalta hai). Isliye is project mein HTML dashboard + screenshots diye hain, aur neeche poori
guide hai jisse tum Power BI Desktop mein 30-40 minute mein wahi 2-page report bana logi.
Data aur DAX measures ready hain — sirf visuals drag-drop karne hain.

## Steps
1. Power BI Desktop kholo → **Get Data → Text/CSV** → `data/processed/employees.csv` aur
   `data/processed/applications.csv` dono import karo.
2. **Model view** mein relationship banao: `employees[job_role]` ↔ `applications[job_role]`
   aur `employees[department]` ↔ `applications[department]` (many-to-many aaye to ek
   alag `dim_job_roles` table banao — SQL schema `sql/01_schema.sql` mein structure hai).
3. Neeche wale DAX measures ek-ek karke **New Measure** se add karo.
4. **View → Themes → Browse** se `dashboard/theme.json` import karo.
5. Page 1 aur Page 2 neeche diye layout se banao, screenshots se match karo.
6. File ko `dashboard/report.pbix` naam se save karo.

## DAX Measures (copy-paste ready)
```dax
Total Employees = COUNTROWS(employees)

Attrition Count =
CALCULATE(COUNTROWS(employees), employees[attrition] = "Yes")

Attrition Rate % =
DIVIDE([Attrition Count], [Total Employees])

-- Blueprint formula: har exit ki cost = annual salary ka 50%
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

## Page 1 — Executive Attrition & Cost Overview
- Cards: Total Employees, Attrition Count, Attrition Rate %, Attrition Cost
- Bar chart: Attrition Rate % by `department`
- Bar chart: Attrition Cost by `department`
- Bar chart: Attrition Rate % by `job_role`
- Bar chart: Attrition Rate % by `overtime`

## Page 2 — Recruitment Bottleneck & Compa-Ratio Matrix
- Cards: Total Applications, Hires, Hire Rate %, Median Time to Hire
- Funnel visual: Applied → Screening → Interview → Offer → Hired
  (har stage ke liye date column ka non-blank count)
- Matrix: compa-ratio band (0.80 se neeche / 0.80-0.90 / 0.90-1.00 / 1.00-1.10 / 1.10+)
  × Attrition Rate % — band ke liye ek calculated column banao:
```dax
Compa Band =
SWITCH(TRUE(),
    employees[compa_ratio] < 0.80, "Below 0.80",
    employees[compa_ratio] < 0.90, "0.80-0.90",
    employees[compa_ratio] < 1.00, "0.90-1.00",
    employees[compa_ratio] < 1.10, "1.00-1.10",
    "Above 1.10")
```
- Bar chart: Hire Rate % by `source`
