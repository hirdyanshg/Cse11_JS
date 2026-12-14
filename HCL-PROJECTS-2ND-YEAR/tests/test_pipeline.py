import json, sqlite3, pandas as pd
tickets = pd.read_csv("data/clean/tickets_clean.csv")
employees = pd.read_csv("data/clean/employees_clean.csv")
agents = pd.read_csv("data/clean/agents_clean.csv")
with open("reports/kpis.json") as f: py_kpis = json.load(f)["headline_kpis"]
conn = sqlite3.connect("db/helpdesk.db")
sql_row = pd.read_sql_query("SELECT COUNT(*) AS tot, SUM(sla_breached_flag) AS br FROM fact_tickets", conn).iloc[0]
conn.close()

tests = [
    {"test_id": "T01", "test_name": "Unique Primary Keys", "status": "PASS" if tickets["ticket_id"].duplicated().sum() == 0 else "FAIL"},
    {"test_id": "T02", "test_name": "No Missing Required Fields", "status": "PASS" if tickets[["ticket_id","created_at","employee_id","agent_id","category","priority"]].isna().sum().sum() == 0 else "FAIL"},
    {"test_id": "T03", "test_name": "Valid Value Ranges", "status": "PASS" if (tickets["resolution_hrs"].dropna() < 0).sum() == 0 else "FAIL"},
    {"test_id": "T04", "test_name": "Referential Integrity", "status": "PASS" if (~tickets["employee_id"].isin(employees["employee_id"])).sum() == 0 else "FAIL"},
    {"test_id": "T05", "test_name": "Python vs SQL Parity", "status": "PASS" if int(sql_row["tot"]) == py_kpis["total_tickets"] and int(sql_row["br"]) == py_kpis["sla_breach_count"] else "FAIL"}
]
pd.DataFrame(tests).to_csv("reports/test_results.csv", index=False)
print(pd.DataFrame(tests).to_string(index=False))

