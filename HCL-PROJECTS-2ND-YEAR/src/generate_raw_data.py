import os
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
os.makedirs("data/raw", exist_ok=True)

sla_df = pd.DataFrame({
    "priority": ["Critical", "High", "Medium", "Low"],
    "target_response_hrs": [0.5, 2.0, 4.0, 8.0],
    "target_resolution_hrs": [4.0, 12.0, 24.0, 48.0]
})
sla_df.to_csv("data/raw/sla_policies_raw.csv", index=False)

n_emp = 1200
first_names = ["Aarav", "Priya", "Rohan", "Ananya", "Vikram", "Neha", "Kabir", "Sneha", "Rahul", "Pooja",
               "Aditya", "Kavya", "Siddharth", "Meera", "Arjun", "Divya", "Karan", "Nisha", "Varun", "Riya"]
last_names = ["Sharma", "Verma", "Gupta", "Patel", "Singh", "Kumar", "Nair", "Reddy", "Joshi", "Mehta",
              "Malhotra", "Bhatia", "Iyer", "Chopra", "Das", "Kapoor", "Saxena", "Tiwari", "Rao", "Agarwal"]

departments = ["Engineering", "Sales", "Operations", "Finance", "HR", "Marketing"]
dept_probs = [0.32, 0.22, 0.18, 0.11, 0.08, 0.09]
regions = ["North", "South", "East", "West"]
roles = ["Junior", "Mid", "Senior", "Lead", "Manager"]

employees_df = pd.DataFrame({
    "employee_id": [f"EMP-{1001 + i}" for i in range(n_emp)],
    "employee_name": [f"{rng.choice(first_names)} {rng.choice(last_names)}" for _ in range(n_emp)],
    "department": rng.choice(departments, size=n_emp, p=dept_probs),
    "region": rng.choice(regions, size=n_emp, p=[0.30, 0.28, 0.20, 0.22]),
    "role_level": rng.choice(roles, size=n_emp, p=[0.30, 0.35, 0.20, 0.10, 0.05])
})
dirty_dept_idx = rng.choice(n_emp, size=40, replace=False)
employees_df.loc[dirty_dept_idx[:20], "department"] = "engineering "
employees_df.loc[dirty_dept_idx[20:], "department"] = "SALES"
employees_df.loc[rng.choice(n_emp, size=25, replace=False), "region"] = np.nan
employees_df.to_csv("data/raw/employees_raw.csv", index=False)

n_agents = 45
hire_offsets = rng.integers(90, 1800, size=n_agents)
agents_df = pd.DataFrame({
    "agent_id": [f"AGT-{i+1:02d}" for i in range(n_agents)],
    "agent_name": [f"{rng.choice(first_names)} {rng.choice(last_names)}" for _ in range(n_agents)],
    "support_tier": ["Tier 1"] * 24 + ["Tier 2"] * 14 + ["Tier 3"] * 7,
    "shift": rng.choice(["Morning", "Evening", "Night"], size=n_agents, p=[0.45, 0.35, 0.20]),
    "location": rng.choice(regions, size=n_agents),
    "hire_date": [(pd.Timestamp("2025-01-01") - pd.Timedelta(days=int(d))).strftime("%Y-%m-%d") for d in hire_offsets]
})
agents_df.to_csv("data/raw/agents_raw.csv", index=False)

n_tickets = 15000
start_ts = pd.Timestamp("2025-01-01 00:00:00")
random_days = rng.integers(0, 365, size=n_tickets)
hour_weights = np.array([0.01,0.01,0.01,0.01,0.01,0.02,0.03,0.05,0.09,0.11,0.11,0.09,0.07,0.09,0.10,0.08,0.05,0.03,0.01,0.01,0.005,0.005,0.005,0.005])
hour_weights /= hour_weights.sum()
created_dt = sorted([
    start_ts + pd.Timedelta(days=int(d), hours=int(h), minutes=int(m), seconds=int(s))
    for d, h, m, s in zip(random_days, rng.choice(np.arange(24), size=n_tickets, p=hour_weights), rng.integers(0, 60, size=n_tickets), rng.integers(0, 60, size=n_tickets))
])

categories_map = {
    "Access & Password": ["Password Reset", "MFA Lockout", "Role Permission", "SSO Access"],
    "Network & VPN": ["VPN Connection Drop", "Slow Wi-Fi", "Firewall Block", "LAN Port Issue"],
    "Software & Apps": ["ERP Crash", "License Activation", "IDE / Tool Install", "OS Update Failure"],
    "Hardware": ["Laptop Battery", "Monitor Flicker", "Docking Station", "Keyboard / Mouse"],
    "Email & Collaboration": ["Outlook Sync", "Teams Audio/Video", "Shared Mailbox", "Calendar Error"]
}
chosen_cats = rng.choice(list(categories_map.keys()), size=n_tickets, p=[0.28, 0.24, 0.22, 0.15, 0.11])
chosen_subcats = [rng.choice(categories_map[c]) for c in chosen_cats]
chosen_priorities = rng.choice(["Critical", "High", "Medium", "Low"], size=n_tickets, p=[0.08, 0.22, 0.45, 0.25])
chosen_emps = rng.choice(employees_df["employee_id"], size=n_tickets)

sla_lookup = {"Critical": 4.0, "High": 12.0, "Medium": 24.0, "Low": 48.0}
escalated, tier_resolved, resolution_hrs = [], [], []
for cat, prio in zip(chosen_cats, chosen_priorities):
    is_esc = 1 if rng.random() < (0.35 if cat in ["Network & VPN", "Hardware"] else 0.15) else 0
    escalated.append(is_esc)
    tier_resolved.append("Tier 1" if is_esc == 0 else ("Tier 3" if (prio == "Critical" or rng.random() < 0.3) else "Tier 2"))
    mult = rng.gamma(shape=2.0, scale=0.38) * (1.35 if cat == "Network & VPN" else 1.0) * (1.40 if is_esc == 1 else 1.0)
    resolution_hrs.append(max(0.25, round(sla_lookup[prio] * mult, 2)))

reopened = rng.choice([0, 1], size=n_tickets, p=[0.91, 0.09])
resolution_hrs = [round(h + (rng.uniform(4, 18) if r == 1 else 0), 2) for h, r in zip(resolution_hrs, reopened)]
tier_to_agents = {t: agents_df.loc[agents_df["support_tier"] == t, "agent_id"].tolist() for t in ["Tier 1", "Tier 2", "Tier 3"]}
chosen_agents = [rng.choice(tier_to_agents[t]) for t in tier_resolved]
statuses = rng.choice(["Closed", "Resolved", "Open", "In Progress"], size=n_tickets, p=[0.78, 0.18, 0.02, 0.02])

resolved_dt, csat_scores = [], []
for c_dt, res_h, st, prio in zip(created_dt, resolution_hrs, statuses, chosen_priorities):
    if st in ["Closed", "Resolved"]:
        resolved_dt.append((c_dt + pd.Timedelta(hours=res_h)).strftime("%Y-%m-%d %H:%M:%S"))
        if rng.random() < 0.65:
            breached = res_h > sla_lookup[prio]
            csat_scores.append(float(rng.choice([1,2,3,4,5], p=[0.25,0.30,0.25,0.15,0.05] if breached else [0.02,0.05,0.13,0.35,0.45])))
        else:
            csat_scores.append(np.nan)
    else:
        resolved_dt.append(np.nan)
        csat_scores.append(np.nan)

tickets_df = pd.DataFrame({
    "ticket_id": [f"TKT-{100001 + i}" for i in range(n_tickets)],
    "created_at": [dt.strftime("%Y-%m-%d %H:%M:%S") for dt in created_dt],
    "resolved_at": resolved_dt,
    "employee_id": chosen_emps,
    "agent_id": chosen_agents,
    "category": chosen_cats,
    "sub_category": chosen_subcats,
    "priority": chosen_priorities,
    "tier_resolved": tier_resolved,
    "escalated_flag": escalated,
    "reopened_flag": reopened,
    "status": statuses,
    "csat_score": csat_scores
})

messy_cat_idx = rng.choice(n_tickets, size=250, replace=False)
tickets_df.loc[messy_cat_idx[:125], "category"] = tickets_df.loc[messy_cat_idx[:125], "category"].str.lower()
tickets_df.loc[messy_cat_idx[125:], "category"] = "  " + tickets_df.loc[messy_cat_idx[125:], "category"] + " "
messy_prio_idx = rng.choice(n_tickets, size=160, replace=False)
tickets_df.loc[messy_prio_idx[:80], "priority"] = tickets_df.loc[messy_prio_idx[:80], "priority"].str.upper()
tickets_df.loc[messy_prio_idx[80:], "priority"] = " " + tickets_df.loc[messy_prio_idx[80:], "priority"].str.lower()
tickets_df.loc[rng.choice(n_tickets, size=60, replace=False), "agent_id"] = np.nan
tickets_df.loc[rng.choice(n_tickets, size=45, replace=False), "category"] = np.nan

closed_indices = tickets_df.index[tickets_df["status"].isin(["Closed", "Resolved"])].to_numpy()
neg_dur_idx = rng.choice(closed_indices, size=35, replace=False)
for idx in neg_dur_idx:
    tickets_df.loc[idx, "resolved_at"] = (pd.Timestamp(tickets_df.loc[idx, "created_at"]) - pd.Timedelta(hours=int(rng.integers(1, 10)))).strftime("%Y-%m-%d %H:%M:%S")

valid_csat_idx = tickets_df.index[tickets_df["csat_score"].notna()].to_numpy()
tickets_df.loc[rng.choice(valid_csat_idx, size=40, replace=False), "csat_score"] = rng.choice([0.0, -1.0, 99.0], size=40)
remaining_closed = np.setdiff1d(closed_indices, neg_dur_idx)
tickets_df.loc[rng.choice(remaining_closed, size=30, replace=False), "resolved_at"] = np.nan
tickets_df = pd.concat([tickets_df, tickets_df.iloc[rng.choice(n_tickets, size=120, replace=False)]], ignore_index=True)
tickets_df.to_csv("data/raw/tickets_raw.csv", index=False)
print("Generated data/raw/ CSV files successfully.")

