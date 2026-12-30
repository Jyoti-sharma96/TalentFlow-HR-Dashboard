"""TalentFlow ATS log generator (blueprint: ~5,000-row ATS log via Python).
Employees synthetic NAHI hain — woh asli IBM HR Attrition file hai
(data/raw/ibm_hr_attrition.csv, Kaggle: pavansubhasht/ibm-hr-analytics-attrition-dataset).
ATS roles/departments IBM file se hi liye gaye hain taaki dono join ho sakein.
Rules: stage dates valid order mein, seasonal spikes (Jan-Mar, Sep-Oct),
Interview stage bottleneck. Seed fixed = reproducible.
"""
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(42)
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

FIRST = ["Aarav","Priya","Rahul","Sneha","Vikram","Ananya","Karan","Meera","Arjun","Divya",
         "Rohan","Kavita","Nikhil","Pooja","Sanjay","Ritu","Aditya","Neha","Manish","Shreya",
         "Varun","Isha","Deepak","Anjali","Rajesh","Simran","Amit","Nisha","Suraj","Komal"]
LAST = ["Sharma","Verma","Patel","Iyer","Reddy","Khan","Gupta","Nair","Singh","Mehta",
        "Rao","Joshi","Kulkarni","Das","Chopra","Malhotra","Pillai","Bose","Yadav","Mishra"]
SOURCES = ["LinkedIn", "Naukri", "Referral", "Company Website", "Agency", "Campus"]
SOURCE_W = [0.30, 0.28, 0.15, 0.12, 0.09, 0.06]

def ibm_roles():
    """IBM file se department/role aur unki median annual salary (MonthlyIncome*12)."""
    ibm = pd.read_csv(RAW / "ibm_hr_attrition.csv", encoding="utf-8-sig")
    g = (ibm.groupby(["Department", "JobRole"])
            .agg(median_annual=("MonthlyIncome", lambda s: int(s.median() * 12)),
                 headcount=("EmployeeNumber", "count"))
            .reset_index())
    return g

def seasonal_dates(n):
    months = np.arange(1, 13)
    w = np.array([1.6, 1.5, 1.7, 1.0, 0.8, 0.7, 0.8, 0.9, 1.5, 1.6, 1.0, 0.6]); w = w / w.sum()
    years = rng.choice([2024, 2025], size=n, p=[0.45, 0.55])
    m = rng.choice(months, size=n, p=w)
    d = rng.integers(1, 28, size=n)
    return pd.to_datetime(dict(year=years, month=m, day=d))

def make_applications(n=5000):
    roles = ibm_roles()
    weights = (roles.headcount / roles.headcount.sum()).values
    applied = seasonal_dates(n)
    src_quality = {"Referral": 1.35, "Company Website": 1.1, "LinkedIn": 1.0,
                   "Campus": 0.95, "Naukri": 0.85, "Agency": 0.75}
    rows = []
    for i in range(1, n + 1):
        r = roles.iloc[rng.choice(len(roles), p=weights)]
        source = rng.choice(SOURCES, p=SOURCE_W)
        q = src_quality[source]
        start, cur = applied[i - 1], applied[i - 1]
        stages, dates = ["Applied"], [start]
        outcome, final_stage = "In Process", "Applied"
        for stage, p, gap in [("Screening", min(0.92, 0.62 * q), (2, 7)),
                              ("Interview", min(0.85, 0.48 * q), (5, 16)),  # bottleneck
                              ("Offer", min(0.90, 0.55 * q), (4, 12)),
                              ("Hired", 0.82, (7, 25))]:
            cur = cur + pd.Timedelta(days=int(rng.integers(*gap)))
            if rng.random() < p:
                stages.append(stage); dates.append(cur); final_stage = stage
                if stage == "Hired":
                    outcome = "Hired"
            else:
                outcome = rng.choice(["Rejected", "Withdrawn"], p=[0.82, 0.18])
                final_stage = stage
                break
        sd = dict(zip(stages, dates))
        rows.append(dict(
            application_id=f"APP{i:05d}",
            candidate_name=f"{rng.choice(FIRST)} {rng.choice(LAST)}",
            department=r.Department, job_role=r.JobRole,
            source=source, recruiter_id=f"REC{rng.integers(1, 14):02d}",
            applied_date=start.date(),
            screening_date=sd.get("Screening", pd.NaT),
            interview_date=sd.get("Interview", pd.NaT),
            offer_date=sd.get("Offer", pd.NaT),
            hire_date=sd.get("Hired", pd.NaT),
            final_stage=final_stage, outcome=outcome,
            expected_salary=int(r.median_annual * rng.normal(1.05, 0.18) / 100) * 100,
            offered_salary=int(r.median_annual * rng.normal(1.0, 0.12) / 100) * 100 if "Offer" in stages else None,
        ))
    df = pd.DataFrame(rows)
    for c in ["screening_date", "interview_date", "offer_date", "hire_date"]:
        df[c] = pd.to_datetime(df[c]).dt.date
    return df

if __name__ == "__main__":
    app = make_applications()
    bad = app.head(8).copy()
    bad.loc[bad.index[:4], "screening_date"] = pd.Timestamp("2020-01-01").date()
    bad.loc[bad.index[4:], "source"] = None
    pd.concat([app, bad]).to_csv(RAW / "applications_raw.csv", index=False)
    print(f"applications_raw: {len(app)+len(bad)} rows (8 jaan-boojh kar kharab, QA demo ke liye)")
    print(f"hired: {(app.outcome=='Hired').sum()}")
