"""Processed CSVs ko SQLite star schema mein load karo, views banao, KPI verify karo."""
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "talentflow.db"

def main():
    emp = pd.read_csv(ROOT/"data"/"processed"/"employees.csv")
    app = pd.read_csv(ROOT/"data"/"processed"/"applications.csv")
    if DB.exists(): DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript((ROOT/"sql"/"01_schema.sql").read_text())
    emp.to_sql("dim_employees", con, if_exists="append", index=False)
    roles = (emp.groupby(["job_role", "department"], as_index=False)
                .agg(median_annual_salary=("annual_salary", "median")))
    roles.insert(0, "job_role_key", range(1, len(roles) + 1))
    roles["median_annual_salary"] = roles["median_annual_salary"].astype(int)
    roles.to_sql("dim_job_roles", con, if_exists="append", index=False)
    dates = pd.date_range("2024-01-01", "2026-12-31")
    pd.DataFrame(dict(date_key=dates.date, year=dates.year, month=dates.month,
                      month_name=dates.strftime("%b"), quarter=dates.quarter)
                 ).to_sql("dim_date", con, if_exists="append", index=False)
    emp[emp.attrition == "Yes"][["employee_id","department","job_role","annual_salary",
        "compa_ratio","years_at_company"]].to_sql("fact_attrition", con, if_exists="append", index=False)
    app.to_sql("fact_applications", con, if_exists="append", index=False)
    con.executescript((ROOT/"sql"/"02_views.sql").read_text())
    con.commit()
    print("=== KPI VERIFICATION (SQL views se) ===")
    for view in ["v_stage_conversion","v_median_stage_days","v_attrition_cost",
                 "v_compa_matrix","v_source_yield"]:
        print(f"\n-- {view} --")
        print(pd.read_sql(f"SELECT * FROM {view}", con).to_string(index=False))
    total = pd.read_sql("SELECT SUM(attrition_cost) c, COUNT(*) n FROM fact_attrition", con)
    print(f"\nAttrition: {int(total.n[0])} employees, total cost = {total.c[0]:,.0f} (salary units)")
    con.close()
    print(f"DB ready: {DB}")

if __name__ == "__main__":
    main()
