-- TalentFlow star schema (SQLite / DuckDB compatible)
-- dim_employees = asli IBM HR Attrition data; fact_applications = synthetic ATS log

DROP TABLE IF EXISTS fact_applications;
DROP TABLE IF EXISTS fact_attrition;
DROP TABLE IF EXISTS dim_employees;
DROP TABLE IF EXISTS dim_job_roles;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_job_roles (
    job_role_key INTEGER PRIMARY KEY,
    job_role     TEXT NOT NULL,
    department   TEXT NOT NULL,
    median_annual_salary INTEGER
);

CREATE TABLE dim_employees (
    employee_id INTEGER PRIMARY KEY,
    age INTEGER, gender TEXT, marital_status TEXT,
    department TEXT, job_role TEXT, job_level INTEGER,
    education INTEGER, education_field TEXT,
    distance_from_home INTEGER, business_travel TEXT,
    monthly_income INTEGER, annual_salary INTEGER,
    role_median_monthly_income INTEGER, compa_ratio REAL,
    overtime TEXT, job_satisfaction INTEGER,
    environment_satisfaction INTEGER, work_life_balance INTEGER,
    performance_rating INTEGER, percent_salary_hike INTEGER,
    stock_option_level INTEGER, total_working_years INTEGER,
    years_at_company INTEGER, years_in_current_role INTEGER,
    years_since_last_promotion INTEGER, training_times_last_year INTEGER,
    attrition TEXT
);

CREATE TABLE dim_date (
    date_key DATE PRIMARY KEY, year INTEGER, month INTEGER,
    month_name TEXT, quarter INTEGER
);

CREATE TABLE fact_attrition (
    employee_id INTEGER REFERENCES dim_employees(employee_id),
    department TEXT, job_role TEXT,
    annual_salary INTEGER, compa_ratio REAL, years_at_company INTEGER,
    -- Blueprint formula: attrition cost = annual salary ka 50%
    attrition_cost REAL GENERATED ALWAYS AS (annual_salary * 0.5) VIRTUAL
);

CREATE TABLE fact_applications (
    application_id TEXT PRIMARY KEY,
    candidate_name TEXT, department TEXT, job_role TEXT,
    source TEXT, recruiter_id TEXT,
    applied_date DATE, screening_date DATE, interview_date DATE,
    offer_date DATE, hire_date DATE,
    final_stage TEXT, outcome TEXT,
    expected_salary INTEGER, offered_salary INTEGER
);
