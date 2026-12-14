import os, json, pandas as pd, matplotlib.pyplot as plt
os.makedirs("reports/charts", exist_ok=True)
tickets = pd.read_csv("data/clean/tickets_clean.csv")
employees = pd.read_csv("data/clean/employees_clean.csv")
sla = pd.read_csv("data/clean/sla_policies_clean.csv")
df = tickets.merge(employees[["employee_id","department","region"]], on="employee_id", how="left").merge(sla[["priority","target_resolution_hrs"]], on="priority", how="left")
df["month"] = pd.to_datetime(df["created_at"]).dt.to_period("M").astype(str)
closed = df[df["resolution_hrs"].notna()].copy()
closed["fcr_flag"] = ((closed["escalated_flag"] == 0) & (closed["reopened_flag"] == 0)).astype(int)

kpis = {
    "headline_kpis": {
        "total_tickets": int(len(df)),
        "closed_or_resolved_tickets": int(len(closed)),
        "sla_breach_count": int(closed["sla_breached_flag"].sum()),
        "sla_breach_rate_pct": round(100.0 * closed["sla_breached_flag"].mean(), 2),
        "avg_mttr_hrs": round(float(closed["resolution_hrs"].mean()), 2),
        "fcr_rate_pct": round(100.0 * closed["fcr_flag"].mean(), 2),
        "avg_csat_score": round(float(df["csat_score"].dropna().mean()), 2)
    }
}
with open("reports/kpis.json", "w", encoding="utf-8") as f: json.dump(kpis, f, indent=2)

# Chart 1: Monthly Trend
m = closed.groupby("month", as_index=False).agg(vol=("ticket_id","count"), br=("sla_breached_flag", lambda s: 100*s.mean()))
fig, ax = plt.subplots(figsize=(9,4))
ax.bar(m["month"], m["vol"], color="#3B82F6")
ax.set_title("Monthly Ticket Volume (2025)")
ax.set_xlabel("Month"); ax.set_ylabel("Tickets"); plt.xticks(rotation=45); plt.tight_layout()
plt.savefig("reports/charts/01_monthly_ticket_trend.png", dpi=140); plt.close()

# Chart 2: By Region
r = closed[closed["region"]!="Unknown"].groupby("region", as_index=False)["ticket_id"].count()
fig, ax = plt.subplots(figsize=(7,4))
ax.bar(r["region"], r["ticket_id"], color="#2563EB")
ax.set_title("Tickets by Region"); ax.set_xlabel("Region"); ax.set_ylabel("Tickets"); plt.tight_layout()
plt.savefig("reports/charts/02_tickets_by_region.png", dpi=140); plt.close()

# Chart 3: By Category
c = closed.groupby("category", as_index=False)["sla_breached_flag"].sum().sort_values("sla_breached_flag")
fig, ax = plt.subplots(figsize=(8,4))
ax.barh(c["category"], c["sla_breached_flag"], color="#EF4444")
ax.set_title("SLA Breaches by Category"); ax.set_xlabel("Breaches"); plt.tight_layout()
plt.savefig("reports/charts/03_performance_by_category.png", dpi=140); plt.close()

# Chart 4: Escalation/Reopen Bottleneck
closed["path"] = closed.apply(lambda x: "Direct FCR" if x["escalated_flag"]==0 and x["reopened_flag"]==0 else "Escalated / Reopened", axis=1)
p = closed.groupby("path", as_index=False)["resolution_hrs"].mean()
fig, ax = plt.subplots(figsize=(7,4))
ax.bar(p["path"], p["resolution_hrs"], color=["#10B981","#DC2626"])
ax.set_title("Avg Resolution Time: FCR vs Escalated/Reopened"); ax.set_ylabel("Hours"); plt.tight_layout()
plt.savefig("reports/charts/04_escalation_reopen_bottleneck.png", dpi=140); plt.close()
print("KPIs & 4 PNG charts saved to reports/!")

