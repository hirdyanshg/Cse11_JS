-- ============================================================================
-- ORACLE SQL SCRIPTS: DDL, LOAD, VIEWS & QUERIES
-- Project No. 27: IT Help-Desk Ticket Analysis
-- ============================================================================

-- 1. DDL (Star Schema Tables)
CREATE TABLE dim_sla_policies (
    priority VARCHAR2(20) PRIMARY KEY,
    target_response_hrs NUMBER(6,2) NOT NULL,
    target_resolution_hrs NUMBER(6,2) NOT NULL
);

CREATE TABLE dim_employees (
    employee_id VARCHAR2(20) PRIMARY KEY,
    employee_name VARCHAR2(100) NOT NULL,
    department VARCHAR2(50) NOT NULL,
    region VARCHAR2(30) NOT NULL,
    role_level VARCHAR2(30) NOT NULL
);

CREATE TABLE dim_agents (
    agent_id VARCHAR2(20) PRIMARY KEY,
    agent_name VARCHAR2(100) NOT NULL,
    support_tier VARCHAR2(20) NOT NULL,
    shift VARCHAR2(20) NOT NULL,
    location VARCHAR2(50) NOT NULL,
    hire_date DATE
);

CREATE TABLE fact_tickets (
    ticket_id VARCHAR2(20) PRIMARY KEY,
    employee_id VARCHAR2(20) REFERENCES dim_employees(employee_id),
    agent_id VARCHAR2(20) REFERENCES dim_agents(agent_id),
    priority VARCHAR2(20) REFERENCES dim_sla_policies(priority),
    category VARCHAR2(50) NOT NULL,
    sub_category VARCHAR2(60),
    channel VARCHAR2(30),
    status VARCHAR2(20) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    first_response_at TIMESTAMP,
    resolved_at TIMESTAMP,
    resolution_hrs NUMBER(10,2),
    sla_breached_flag NUMBER(1) CHECK (sla_breached_flag IN (0,1)),
    escalated_flag NUMBER(1) CHECK (escalated_flag IN (0,1)),
    reopened_flag NUMBER(1) CHECK (reopened_flag IN (0,1)),
    tier_resolved VARCHAR2(20),
    csat_score NUMBER(3,1)
);

-- 2. DATA LOAD (SQL*Loader Control Reference)
-- LOAD DATA INFILE 'data/clean/tickets_clean.csv'
-- INTO TABLE fact_tickets
-- FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
-- TRAILING NULLCOLS (ticket_id, employee_id, agent_id, priority, category, sub_category, channel, status, created_at TIMESTAMP "YYYY-MM-DD HH24:MI:SS", first_response_at TIMESTAMP "YYYY-MM-DD HH24:MI:SS", resolved_at TIMESTAMP "YYYY-MM-DD HH24:MI:SS", resolution_hrs, sla_breached_flag, escalated_flag, reopened_flag, tier_resolved, csat_score)

-- 3. ANALYTICAL VIEWS
CREATE OR REPLACE VIEW vw_sla_performance_by_category AS
SELECT
    category,
    COUNT(*) AS total_tickets,
    ROUND(AVG(resolution_hrs), 2) AS avg_mttr_hrs,
    SUM(sla_breached_flag) AS breached_tickets,
    ROUND(100 * SUM(sla_breached_flag) / NULLIF(COUNT(resolution_hrs), 0), 2) AS sla_breach_pct
FROM fact_tickets
WHERE resolution_hrs IS NOT NULL
GROUP BY category;

CREATE OR REPLACE VIEW vw_priority_summary AS
SELECT
    t.priority,
    s.target_resolution_hrs,
    COUNT(*) AS ticket_count,
    ROUND(AVG(t.resolution_hrs), 2) AS avg_resolution_hrs,
    ROUND(100 * SUM(t.sla_breached_flag) / NULLIF(COUNT(t.resolution_hrs), 0), 2) AS breach_rate_pct
FROM fact_tickets t
JOIN dim_sla_policies s ON t.priority = s.priority
GROUP BY t.priority, s.target_resolution_hrs;

-- 4. CORE ORACLE ANALYTICAL QUERIES
SELECT * FROM vw_sla_performance_by_category ORDER BY sla_breach_pct DESC;

SELECT * FROM vw_priority_summary ORDER BY breach_rate_pct DESC;

SELECT
    a.agent_id,
    a.agent_name,
    a.support_tier,
    COUNT(t.ticket_id) AS closed_tickets,
    ROUND(AVG(t.resolution_hrs), 2) AS avg_mttr_hrs,
    ROUND(100 * SUM(t.sla_breached_flag) / COUNT(t.ticket_id), 2) AS breach_pct,
    DENSE_RANK() OVER (PARTITION BY a.support_tier ORDER BY AVG(t.resolution_hrs) ASC) AS tier_speed_rank
FROM fact_tickets t
JOIN dim_agents a ON t.agent_id = a.agent_id
WHERE t.resolution_hrs IS NOT NULL AND a.agent_id <> 'AGT-00'
GROUP BY a.agent_id, a.agent_name, a.support_tier;

