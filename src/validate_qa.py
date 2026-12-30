"""QA + cleaning.
Employees: asli IBM HR Attrition file (1,470 rows, 35 cols) -> processed employees.csv
  - constant columns drop (EmployeeCount, Over18, StandardHours)
  - annual_salary = MonthlyIncome * 12
  - compa_ratio = MonthlyIncome / median MonthlyIncome of same JobRole+JobLevel
    (internal market proxy — IBM file mein external market data nahi hai, README mein saaf likha hai)
Applications: synthetic ATS log -> stage order, mandatory fields, duplicates check.
Kharab rows data/quarantine/ mein jaati hain, reason ke saath.
"""
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC, QUAR = ROOT/"data"/"raw", ROOT/"data"/"processed", ROOT/"data"/"quarantine"

def split(df, mask_bad, reason):
    bad = df[mask_bad].copy(); bad["quarantine_reason"] = reason
    return df[~mask_bad], bad

def validate_employees():
    df = pd.read_csv(RAW/"ibm_hr_attrition.csv", encoding="utf-8-sig")
    quarantined = []
    df, bad = split(df, df.duplicated("EmployeeNumber", keep="first"), "duplicate EmployeeNumber"); quarantined.append(bad)
    df, bad = split(df, df.MonthlyIncome.isna() | (df.MonthlyIncome <= 0), "invalid MonthlyIncome"); quarantined.append(bad)
    df, bad = split(df, ~df.Attrition.isin(["Yes", "No"]), "invalid Attrition value"); quarantined.append(bad)
    df, bad = split(df, df.YearsAtCompany > df.TotalWorkingYears, "YearsAtCompany > TotalWorkingYears"); quarantined.append(bad)

    med = df.groupby(["JobRole", "JobLevel"]).MonthlyIncome.transform("median")
    out = pd.DataFrame(dict(
        employee_id=df.EmployeeNumber,
        age=df.Age, gender=df.Gender, marital_status=df.MaritalStatus,
        department=df.Department, job_role=df.JobRole, job_level=df.JobLevel,
        education=df.Education, education_field=df.EducationField,
        distance_from_home=df.DistanceFromHome, business_travel=df.BusinessTravel,
        monthly_income=df.MonthlyIncome,
        annual_salary=df.MonthlyIncome * 12,
        role_median_monthly_income=med.astype(int),
        compa_ratio=(df.MonthlyIncome / med).round(3),
        overtime=df.OverTime,
        job_satisfaction=df.JobSatisfaction,
        environment_satisfaction=df.EnvironmentSatisfaction,
        work_life_balance=df.WorkLifeBalance,
        performance_rating=df.PerformanceRating,
        percent_salary_hike=df.PercentSalaryHike,
        stock_option_level=df.StockOptionLevel,
        total_working_years=df.TotalWorkingYears,
        years_at_company=df.YearsAtCompany,
        years_in_current_role=df.YearsInCurrentRole,
        years_since_last_promotion=df.YearsSinceLastPromotion,
        training_times_last_year=df.TrainingTimesLastYear,
        attrition=df.Attrition,
    ))
    q = pd.concat(quarantined) if quarantined else pd.DataFrame()
    out.to_csv(PROC/"employees.csv", index=False)
    q.to_csv(QUAR/"employees_quarantine.csv", index=False)
    return len(out), len(q)

def validate_applications():
    df = pd.read_csv(RAW/"applications_raw.csv",
                     parse_dates=["applied_date","screening_date","interview_date","offer_date","hire_date"])
    quarantined = []
    df, bad = split(df, df.duplicated("application_id", keep="first"), "duplicate application_id"); quarantined.append(bad)
    df, bad = split(df, df.source.isna() | df.department.isna(), "missing mandatory field"); quarantined.append(bad)
    order_bad = pd.Series(False, index=df.index)
    cols = ["applied_date","screening_date","interview_date","offer_date","hire_date"]
    for a, b in zip(cols, cols[1:]):
        order_bad |= df[b].notna() & df[a].notna() & (df[b] < df[a])
    df, bad = split(df, order_bad, "stage date out of order"); quarantined.append(bad)
    q = pd.concat(quarantined)
    df.to_csv(PROC/"applications.csv", index=False)
    q.to_csv(QUAR/"applications_quarantine.csv", index=False)
    return len(df), len(q)

if __name__ == "__main__":
    for d in (PROC, QUAR): d.mkdir(parents=True, exist_ok=True)
    e_ok, e_bad = validate_employees()
    a_ok, a_bad = validate_applications()
    print(f"employees (IBM asli): {e_ok} processed, {e_bad} quarantined")
    print(f"applications (ATS synthetic): {a_ok} processed, {a_bad} quarantined")
    assert e_ok == 1470 and a_ok == 5000
    print("QA PASS")
