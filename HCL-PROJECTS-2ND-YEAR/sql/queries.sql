-- QUERY_NAME: q1_monthly_volume_and_mom_growth
WITH monthly_stats AS (
    SELECT SUBSTR(created_at, 1, 7) AS ticket_month, COUNT(*) AS total_tickets,
           SUM(sla_breached_flag) AS sla_breaches,
           ROUND(100.0 * SUM(sla_breached_flag) / COUNT(*), 2) AS breach_rate_pct,
           ROUND(AVG(resolution_hrs), 2) AS avg_mttr_hrs
    FROM fact_tickets GROUP BY SUBSTR(created_at, 1, 7)
)
SELECT ticket_month, total_tickets,
       LAG(total_tickets) OVER (ORDER BY ticket_month) AS prev_month_tickets,
       sla_breaches, breach_rate_pct, avg_mttr_hrs
FROM monthly_stats ORDER BY ticket_month;

-- QUERY_NAME: q2_category_priority_bottlenecks
SELECT t.category, t.priority, s.target_resolution_hrs, COUNT(*) AS total_tickets,
       ROUND(AVG(t.resolution_hrs), 2) AS avg_resolution_hrs,
       SUM(t.sla_breached_flag) AS breach_count,
       ROUND(100.0 * SUM(t.sla_breached_flag) / COUNT(*), 2) AS breach_rate_pct
FROM fact_tickets t JOIN dim_sla_policies s ON t.priority = s.priority
GROUP BY t.category, t.priority, s.target_resolution_hrs ORDER BY breach_count DESC;

-- QUERY_NAME: q3_agent_performance_ranking
SELECT a.agent_id, a.agent_name, a.support_tier, a.shift, COUNT(t.ticket_id) AS tickets_handled,
       ROUND(AVG(t.resolution_hrs), 2) AS avg_mttr_hrs,
       ROUND(100.0 * SUM(t.sla_breached_flag) / COUNT(t.ticket_id), 2) AS breach_rate_pct,
       ROUND(AVG(t.csat_score), 2) AS avg_csat
FROM dim_agents a JOIN fact_tickets t ON a.agent_id = t.agent_id
WHERE a.agent_id <> 'AGT-00' GROUP BY a.agent_id, a.agent_name, a.support_tier, a.shift
ORDER BY tickets_handled DESC;

-- QUERY_NAME: q4_escalation_and_reopen_impact
SELECT CASE WHEN escalated_flag = 0 AND reopened_flag = 0 THEN 'Direct FCR'
            WHEN escalated_flag = 1 AND reopened_flag = 0 THEN 'Escalated Only'
            WHEN escalated_flag = 0 AND reopened_flag = 1 THEN 'Reopened Only'
            ELSE 'Both Escalated & Reopened' END AS handling_path,
       COUNT(*) AS ticket_count, ROUND(AVG(resolution_hrs), 2) AS avg_resolution_hrs,
       ROUND(100.0 * SUM(sla_breached_flag) / COUNT(*), 2) AS breach_rate_pct
FROM fact_tickets GROUP BY handling_path ORDER BY avg_resolution_hrs DESC;

-- QUERY_NAME: q5_departmental_demand
SELECT e.department, COUNT(DISTINCT e.employee_id) AS total_employees, COUNT(t.ticket_id) AS total_tickets,
       ROUND(1.0 * COUNT(t.ticket_id) / COUNT(DISTINCT e.employee_id), 2) AS tickets_per_employee,
       ROUND(AVG(t.resolution_hrs), 2) AS avg_mttr_hrs
FROM dim_employees e LEFT JOIN fact_tickets t ON e.employee_id = t.employee_id
GROUP BY e.department ORDER BY tickets_per_employee DESC;

-- QUERY_NAME: q6_peak_hour_hotspots
SELECT CAST(SUBSTR(created_at, 12, 2) AS INTEGER) AS hour_of_day,
       COUNT(*) AS ticket_volume, SUM(sla_breached_flag) AS sla_breaches,
       ROUND(100.0 * SUM(sla_breached_flag) / COUNT(*), 2) AS breach_rate_pct
FROM fact_tickets GROUP BY hour_of_day ORDER BY hour_of_day;

-- QUERY_NAME: q7_regional_fcr_summary
SELECT e.region, COUNT(*) AS total_tickets,
       ROUND(100.0 * SUM(CASE WHEN t.escalated_flag = 0 AND t.reopened_flag = 0 AND t.status IN ('Closed', 'Resolved') THEN 1 ELSE 0 END) / COUNT(*), 2) AS fcr_rate_pct,
       ROUND(AVG(t.csat_score), 2) AS avg_csat
FROM fact_tickets t JOIN dim_employees e ON t.employee_id = e.employee_id
GROUP BY e.region ORDER BY total_tickets DESC;

