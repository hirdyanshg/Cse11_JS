PRAGMA foreign_keys = ON;
DROP TABLE IF EXISTS fact_tickets;
DROP TABLE IF EXISTS dim_employees;
DROP TABLE IF EXISTS dim_agents;
DROP TABLE IF EXISTS dim_sla_policies;

CREATE TABLE dim_sla_policies (
    priority TEXT PRIMARY KEY CHECK (priority IN ('Critical', 'High', 'Medium', 'Low')),
    target_response_hrs REAL NOT NULL CHECK (target_response_hrs > 0),
    target_resolution_hrs REAL NOT NULL CHECK (target_resolution_hrs > target_response_hrs)
);

CREATE TABLE dim_employees (
    employee_id TEXT PRIMARY KEY,
    employee_name TEXT NOT NULL,
    department TEXT NOT NULL CHECK (department IN ('Engineering', 'Sales', 'Operations', 'Finance', 'HR', 'Marketing')),
    region TEXT NOT NULL CHECK (region IN ('North', 'South', 'East', 'West', 'Unknown')),
    role_level TEXT NOT NULL CHECK (role_level IN ('Junior', 'Mid', 'Senior', 'Lead', 'Manager'))
);

CREATE TABLE dim_agents (
    agent_id TEXT PRIMARY KEY,
    agent_name TEXT NOT NULL,
    support_tier TEXT NOT NULL CHECK (support_tier IN ('Tier 1', 'Tier 2', 'Tier 3')),
    shift TEXT NOT NULL CHECK (shift IN ('Morning', 'Evening', 'Night')),
    location TEXT NOT NULL CHECK (location IN ('North', 'South', 'East', 'West')),
    hire_date TEXT NOT NULL
);

CREATE TABLE fact_tickets (
    ticket_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    employee_id TEXT NOT NULL,
    agent_id TEXT NOT NULL,
    category TEXT NOT NULL,
    sub_category TEXT NOT NULL,
    priority TEXT NOT NULL,
    tier_resolved TEXT NOT NULL,
    escalated_flag INTEGER NOT NULL CHECK (escalated_flag IN (0, 1)),
    reopened_flag INTEGER NOT NULL CHECK (reopened_flag IN (0, 1)),
    status TEXT NOT NULL,
    csat_score REAL CHECK (csat_score IS NULL OR (csat_score >= 1.0 AND csat_score <= 5.0)),
    resolution_hrs REAL CHECK (resolution_hrs IS NULL OR resolution_hrs >= 0),
    sla_breached_flag INTEGER NOT NULL CHECK (sla_breached_flag IN (0, 1)),
    FOREIGN KEY (employee_id) REFERENCES dim_employees(employee_id),
    FOREIGN KEY (agent_id) REFERENCES dim_agents(agent_id),
    FOREIGN KEY (priority) REFERENCES dim_sla_policies(priority)
);

