-- HR turnover analysis queries
-- used alongside the Python EDA


-- overall turnover rate (FTE only)
SELECT
    COUNT(*) AS total_fte,
    SUM(voluntary_turnover) AS churned,
    ROUND(100.0 * SUM(voluntary_turnover) / COUNT(*), 1) AS turnover_rate_pct
FROM employees
WHERE employment_type = 'FTE';


-- turnover by department
SELECT
    department,
    COUNT(*) AS headcount,
    SUM(voluntary_turnover) AS churned,
    ROUND(100.0 * SUM(voluntary_turnover) / COUNT(*), 1) AS turnover_rate_pct
FROM employees
WHERE employment_type = 'FTE'
GROUP BY department
ORDER BY turnover_rate_pct DESC;


-- turnover by tenure band
SELECT
    CASE
        WHEN tenure_months < 6    THEN '1_under_6mo'
        WHEN tenure_months < 12   THEN '2_6to12mo'
        WHEN tenure_months < 24   THEN '3_1to2yr'
        WHEN tenure_months < 48   THEN '4_2to4yr'
        ELSE                           '5_4yr_plus'
    END AS tenure_band,
    COUNT(*) AS headcount,
    SUM(voluntary_turnover) AS churned,
    ROUND(100.0 * SUM(voluntary_turnover) / COUNT(*), 1) AS turnover_rate_pct
FROM employees
WHERE employment_type = 'FTE'
GROUP BY 1
ORDER BY 1;


-- turnover by compensation quartile
WITH comp_ranked AS (
    SELECT
        employee_id,
        compensation,
        voluntary_turnover,
        NTILE(4) OVER (ORDER BY compensation) AS comp_quartile
    FROM employees
    WHERE employment_type = 'FTE'
)
SELECT
    CONCAT('Q', comp_quartile) AS comp_quartile,
    COUNT(*) AS headcount,
    SUM(voluntary_turnover) AS churned,
    ROUND(100.0 * SUM(voluntary_turnover) / COUNT(*), 1) AS turnover_rate_pct,
    ROUND(AVG(compensation), 0) AS avg_comp
FROM comp_ranked
GROUP BY comp_quartile
ORDER BY comp_quartile;


-- department + tenure cross-tab (for Tableau heatmap)
SELECT
    department,
    CASE
        WHEN tenure_months < 6    THEN '<6mo'
        WHEN tenure_months < 12   THEN '6-12mo'
        WHEN tenure_months < 24   THEN '1-2yr'
        WHEN tenure_months < 48   THEN '2-4yr'
        ELSE                           '4yr+'
    END AS tenure_band,
    COUNT(*) AS headcount,
    SUM(voluntary_turnover) AS churned,
    ROUND(100.0 * SUM(voluntary_turnover) / COUNT(*), 1) AS turnover_rate_pct
FROM employees
WHERE employment_type = 'FTE'
GROUP BY department, tenure_band
ORDER BY department, tenure_band;


-- at-risk employees: low comp + 1-2yr tenure band (highest predicted churn)
SELECT
    e.employee_id,
    e.department,
    e.job_title,
    e.tenure_months,
    e.compensation,
    e.last_performance_rating,
    e.manager_id
FROM employees e
JOIN (
    SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY compensation) AS median_comp
    FROM employees
    WHERE employment_type = 'FTE'
) m ON 1=1
WHERE e.employment_type = 'FTE'
  AND e.voluntary_turnover = 0  -- still active
  AND e.tenure_months BETWEEN 12 AND 24
  AND e.compensation < m.median_comp
ORDER BY e.compensation ASC;
