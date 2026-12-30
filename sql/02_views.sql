-- TalentFlow KPI views: funnel yield, median days per stage, attrition cost, compa-ratio matrix

DROP VIEW IF EXISTS v_funnel_yield;
CREATE VIEW v_funnel_yield AS
SELECT 'Applied'   AS stage, 1 AS stage_order, COUNT(*) AS candidates FROM fact_applications
UNION ALL SELECT 'Screening', 2, COUNT(screening_date) FROM fact_applications
UNION ALL SELECT 'Interview', 3, COUNT(interview_date) FROM fact_applications
UNION ALL SELECT 'Offer',     4, COUNT(offer_date)     FROM fact_applications
UNION ALL SELECT 'Hired',     5, COUNT(hire_date)      FROM fact_applications;

-- Stage-to-stage conversion (LAG window function, blueprint requirement)
DROP VIEW IF EXISTS v_stage_conversion;
CREATE VIEW v_stage_conversion AS
SELECT stage, stage_order, candidates,
       LAG(candidates) OVER (ORDER BY stage_order) AS prev_candidates,
       ROUND(100.0 * candidates / LAG(candidates) OVER (ORDER BY stage_order), 1) AS conversion_pct
FROM v_funnel_yield;

-- Median days per stage (SQLite mein median = ranked middle value)
DROP VIEW IF EXISTS v_median_stage_days;
CREATE VIEW v_median_stage_days AS
WITH gaps AS (
    SELECT 'Applied -> Screening' AS stage_gap,
           CAST(julianday(screening_date) - julianday(applied_date) AS REAL) AS days
    FROM fact_applications WHERE screening_date IS NOT NULL
    UNION ALL
    SELECT 'Screening -> Interview',
           CAST(julianday(interview_date) - julianday(screening_date) AS REAL)
    FROM fact_applications WHERE interview_date IS NOT NULL
    UNION ALL
    SELECT 'Interview -> Offer',
           CAST(julianday(offer_date) - julianday(interview_date) AS REAL)
    FROM fact_applications WHERE offer_date IS NOT NULL
    UNION ALL
    SELECT 'Offer -> Hired',
           CAST(julianday(hire_date) - julianday(offer_date) AS REAL)
    FROM fact_applications WHERE hire_date IS NOT NULL
    UNION ALL
    SELECT 'Applied -> Hired (total)',
           CAST(julianday(hire_date) - julianday(applied_date) AS REAL)
    FROM fact_applications WHERE hire_date IS NOT NULL
),
ranked AS (
    SELECT stage_gap, days,
           ROW_NUMBER() OVER (PARTITION BY stage_gap ORDER BY days) AS rn,
           COUNT(*) OVER (PARTITION BY stage_gap) AS n
    FROM gaps
)
SELECT stage_gap, n AS candidates,
       ROUND(AVG(days), 1) AS median_days
FROM ranked WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY stage_gap, n;

-- Attrition cost by department (blueprint: SUM(Attrition_Count) * Annual_Salary * 0.5)
DROP VIEW IF EXISTS v_attrition_cost;
CREATE VIEW v_attrition_cost AS
SELECT e.department,
       COUNT(*) AS headcount,
       SUM(CASE WHEN e.attrition = 'Yes' THEN 1 ELSE 0 END) AS attrition_count,
       ROUND(100.0 * AVG(CASE WHEN e.attrition = 'Yes' THEN 1.0 ELSE 0 END), 1) AS attrition_rate_pct,
       COALESCE((SELECT SUM(f.attrition_cost) FROM fact_attrition f
                 WHERE f.department = e.department), 0) AS attrition_cost
FROM dim_employees e
GROUP BY e.department;

-- Compa-ratio matrix: pay band vs attrition (sabse important insight)
DROP VIEW IF EXISTS v_compa_matrix;
CREATE VIEW v_compa_matrix AS
SELECT CASE WHEN compa_ratio < 0.80 THEN 'Below 0.80 (well below market)'
            WHEN compa_ratio < 0.90 THEN '0.80-0.90 (below market)'
            WHEN compa_ratio < 1.00 THEN '0.90-1.00 (near market)'
            WHEN compa_ratio < 1.10 THEN '1.00-1.10 (at/above market)'
            ELSE 'Above 1.10 (above market)' END AS compa_band,
       COUNT(*) AS employees,
       SUM(CASE WHEN attrition = 'Yes' THEN 1 ELSE 0 END) AS attrition_count,
       ROUND(100.0 * AVG(CASE WHEN attrition = 'Yes' THEN 1.0 ELSE 0 END), 1) AS attrition_rate_pct,
       ROUND(AVG(annual_salary)) AS avg_salary
FROM dim_employees
GROUP BY compa_band;

-- Source quality: kahan se best candidates aate hain
DROP VIEW IF EXISTS v_source_yield;
CREATE VIEW v_source_yield AS
SELECT source,
       COUNT(*) AS applications,
       COUNT(interview_date) AS interviews,
       COUNT(offer_date) AS offers,
       COUNT(hire_date) AS hires,
       ROUND(100.0 * COUNT(hire_date) / COUNT(*), 1) AS hire_rate_pct
FROM fact_applications
GROUP BY source;

-- Monthly hiring seasonality
DROP VIEW IF EXISTS v_monthly_applications;
CREATE VIEW v_monthly_applications AS
SELECT CAST(strftime('%Y', applied_date) AS INTEGER) AS year,
       CAST(strftime('%m', applied_date) AS INTEGER) AS month,
       COUNT(*) AS applications,
       COUNT(hire_date) AS hires
FROM fact_applications
GROUP BY year, month;
