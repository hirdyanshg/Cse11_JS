import os, sqlite3, pandas as pd
os.makedirs("db", exist_ok=True)
os.makedirs("reports/sql_outputs", exist_ok=True)
if os.path.exists("db/helpdesk.db"): os.remove("db/helpdesk.db")
conn = sqlite3.connect("db/helpdesk.db")
conn.execute("PRAGMA foreign_keys = ON;")
with open("sql/schema.sql", "r", encoding="utf-8") as f: conn.executescript(f.read())
for csv_p, tbl in [("data/clean/sla_policies_clean.csv","dim_sla_policies"),("data/clean/employees_clean.csv","dim_employees"),("data/clean/agents_clean.csv","dim_agents"),("data/clean/tickets_clean.csv","fact_tickets")]:
    pd.read_csv(csv_p).to_sql(tbl, conn, if_exists="append", index=False)
with open("sql/queries.sql", "r", encoding="utf-8") as f: raw_sql = f.read()
for block in [b.strip() for b in raw_sql.split("-- QUERY_NAME:") if b.strip()]:
    lines = block.splitlines()
    q_name, sql_stmt = lines[0].strip(), "\n".join(lines[1:]).strip().rstrip(";")
    pd.read_sql_query(sql_stmt, conn).to_csv(f"reports/sql_outputs/{q_name}.csv", index=False)
conn.close()
print("SQLite database & 7 SQL outputs generated!")

