import os
import numpy as np
import pandas as pd

os.makedirs("data/clean", exist_ok=True)
audit_log = []

def log_issue(issue_name, rule_desc, count):
    audit_log.append({"issue": issue_name, "rule_applied": rule_desc, "rows_affected": int(count)})

sla_df = pd.read_csv("data/raw/sla_policies_raw.csv")
sla_df["priority"] = sla_df["priority"].str.strip().str.title()
sla_df.to_csv("data/clean/sla_policies_clean.csv", index=False)

emp_df = pd.read_csv("data/raw/employees_raw.csv")
orig_dept = emp_df["department"].copy()
emp_df["department"] = (
    emp_df["department"].astype(str).str.strip().str.lower()
    .apply(lambda x: "HR" if x == "hr" else x.title())
)
log_issue("Inconsistent department casing/whitespace", "Standardized department names to Title Case", (orig_dept != emp_df["department"]).sum())

missing_reg_count = emp_df["region"].isna().sum()
emp_df["region"] = emp_df["region"].fillna("Unknown")
log_issue("Missing employee region", "Replaced NaN values in region with 'Unknown'", missing_reg_count)
emp_df.to_csv("data/clean/employees_clean.csv", index=False)

agents_df = pd.read_csv("data/raw/agents_raw.csv")
unassigned = pd.DataFrame([{"agent_id": "AGT-00", "agent_name": "Unassigned Queue", "support_tier": "Tier 1", "shift": "Morning", "location": "North", "hire_date": "2020-01-01"}])
agents_df = pd.concat([agents_df, unassigned], ignore_index=True)
agents_df.to_csv("data/clean/agents_clean.csv", index=False)

tickets_df = pd.read_csv("data/raw/tickets_raw.csv")
dup_count = tickets_df.duplicated(subset=["ticket_id"], keep="first").sum()
tickets_df = tickets_df.drop_duplicates(subset=["ticket_id"], keep="first").reset_index(drop=True)
log_issue("Duplicate ticket_id rows", "Removed exact duplicate ticket_id entries", dup_count)

cat_canon = {
    "access & password": "Access & Password", "network & vpn": "Network & VPN",
    "software & apps": "Software & Apps", "hardware": "Hardware",
    "email & collaboration": "Email & Collaboration"
}
valid_cat = tickets_df["category"].notna()
orig_cat = tickets_df.loc[valid_cat, "category"].copy()
tickets_df.loc[valid_cat, "category"] = orig_cat.str.strip().str.lower().map(cat_canon)
log_issue("Inconsistent category casing/whitespace", "Mapped category strings to canonical labels", (orig_cat != tickets_df.loc[valid_cat, "category"]).sum())

orig_prio = tickets_df["priority"].copy()
tickets_df["priority"] = tickets_df["priority"].astype(str).str.strip().str.title()
log_issue("Inconsistent priority casing/whitespace", "Standardized priority values to Title Case", (orig_prio != tickets_df["priority"]).sum())

subcat_to_cat = {
    "Password Reset": "Access & Password", "MFA Lockout": "Access & Password", "Role Permission": "Access & Password", "SSO Access": "Access & Password",
    "VPN Connection Drop": "Network & VPN", "Slow Wi-Fi": "Network & VPN", "Firewall Block": "Network & VPN", "LAN Port Issue": "Network & VPN",
    "ERP Crash": "Software & Apps", "License Activation": "Software & Apps", "IDE / Tool Install": "Software & Apps", "OS Update Failure": "Software & Apps",
    "Laptop Battery": "Hardware", "Monitor Flicker": "Hardware", "Docking Station": "Hardware", "Keyboard / Mouse": "Hardware",
    "Outlook Sync": "Email & Collaboration", "Teams Audio/Video": "Email & Collaboration", "Shared Mailbox": "Email & Collaboration", "Calendar Error": "Email & Collaboration"
}
miss_cat = tickets_df["category"].isna()
tickets_df.loc[miss_cat, "category"] = tickets_df.loc[miss_cat, "sub_category"].map(subcat_to_cat).fillna("Other")
log_issue("Missing ticket category", "Imputed missing category using sub_category lookup", miss_cat.sum())

miss_agt = tickets_df["agent_id"].isna().sum()
tickets_df["agent_id"] = tickets_df["agent_id"].fillna("AGT-00")
log_issue("Missing agent_id", "Assigned missing agent_id to sentinel 'AGT-00'", miss_agt)

c_dt, r_dt = pd.to_datetime(tickets_df["created_at"]), pd.to_datetime(tickets_df["resolved_at"])
neg_mask = r_dt.notna() & (r_dt < c_dt)
tickets_df.loc[neg_mask, ["created_at", "resolved_at"]] = tickets_df.loc[neg_mask, ["resolved_at", "created_at"]].values
log_issue("Negative resolution duration", "Swapped inverted created_at and resolved_at timestamps", neg_mask.sum())

closed_no_ts = tickets_df["status"].isin(["Closed", "Resolved"]) & tickets_df["resolved_at"].isna()
tickets_df.loc[closed_no_ts, "status"] = "In Progress"
log_issue("Closed tickets missing resolved_at", "Reclassified status to 'In Progress'", closed_no_ts.sum())

bad_csat = tickets_df["csat_score"].notna() & ((tickets_df["csat_score"] < 1.0) | (tickets_df["csat_score"] > 5.0))
tickets_df.loc[bad_csat, "csat_score"] = np.nan
log_issue("Out-of-range csat_score", "Set csat_score outside [1.0, 5.0] to NaN", bad_csat.sum())

c_clean, r_clean = pd.to_datetime(tickets_df["created_at"]), pd.to_datetime(tickets_df["resolved_at"])
tickets_df["resolution_hrs"] = np.round((r_clean - c_clean).dt.total_seconds() / 3600.0, 2)
sla_map = sla_df.set_index("priority")["target_resolution_hrs"].to_dict()
tickets_df["sla_breached_flag"] = np.where(tickets_df["resolution_hrs"].notna() & (tickets_df["resolution_hrs"] > tickets_df["priority"].map(sla_map)), 1, 0)

tickets_df.to_csv("data/clean/tickets_clean.csv", index=False)
pd.DataFrame(audit_log).to_csv("data/clean/data_quality_log.csv", index=False)
print("Data cleaning complete!")

