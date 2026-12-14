import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="IT Help-Desk SLA Dashboard", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.2rem; padding-bottom: 1rem;}
div[data-testid="metric-container"] {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 5px solid #2563eb;
    padding: 12px 16px;
    border-radius: 6px;
}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    tickets = pd.read_csv("data/clean/tickets_clean.csv")
    emp = pd.read_csv("data/clean/employees_clean.csv")
    agents = pd.read_csv("data/clean/agents_clean.csv")
    df = tickets.merge(emp[["employee_id", "department", "region"]], on="employee_id", how="left")
    df = df.merge(agents[["agent_id", "shift"]], on="agent_id", how="left")
    df["month"] = pd.to_datetime(df["created_at"]).dt.to_period("M").astype(str)
    return df

df = load_data()

# Sidebar Slicers (Power BI Style Filters)
st.sidebar.header("Dashboard Slicers")
prio_sel = st.sidebar.multiselect("Priority", options=sorted(df["priority"].unique()), default=sorted(df["priority"].unique()))
cat_sel = st.sidebar.multiselect("Category", options=sorted(df["category"].unique()), default=sorted(df["category"].unique()))
dept_sel = st.sidebar.multiselect("Department", options=sorted(df["department"].unique()), default=sorted(df["department"].unique()))
shift_sel = st.sidebar.multiselect("Agent Shift", options=sorted(df["shift"].dropna().unique()), default=sorted(df["shift"].dropna().unique()))

filtered = df[
    (df["priority"].isin(prio_sel)) &
    (df["category"].isin(cat_sel)) &
    (df["department"].isin(dept_sel)) &
    (df["shift"].isin(shift_sel))
]
closed = filtered[filtered["resolution_hrs"].notna()].copy()
closed["fcr_flag"] = ((closed["escalated_flag"] == 0) & (closed["reopened_flag"] == 0)).astype(int)

st.title("IT Help-Desk Ticket Analysis & SLA Performance Dashboard")

# Top 5 KPI Cards
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Tickets", f"{len(filtered):,}")
c2.metric("SLA Breach Rate", f"{(closed['sla_breached_flag'].mean()*100 if len(closed) else 0):.2f}%")
c3.metric("Avg MTTR (Hrs)", f"{(closed['resolution_hrs'].mean() if len(closed) else 0):.2f}")
c4.metric("FCR Rate", f"{(closed['fcr_flag'].mean()*100 if len(closed) else 0):.2f}%")
c5.metric("Avg CSAT Score", f"{(filtered['csat_score'].dropna().mean() if len(filtered['csat_score'].dropna()) else 0):.2f} / 5")

st.markdown("---")

# Row 1: Monthly Trend & Category Breaches
col1, col2 = st.columns(2)

with col1:
    m = closed.groupby("month", as_index=False).agg(
        Total_Tickets=("ticket_id", "count"),
        Breach_Rate=("sla_breached_flag", lambda s: round(s.mean() * 100, 2))
    )
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(x=m["month"], y=m["Total_Tickets"], name="Total Tickets", marker_color="#3b82f6"))
    fig1.add_trace(go.Scatter(x=m["month"], y=m["Breach_Rate"], name="SLA Breach %", yaxis="y2", mode="lines+markers", line=dict(color="#ef4444", width=3)))
    fig1.update_layout(
        title="Monthly Ticket Volume & SLA Breach Rate %",
        yaxis=dict(title="Tickets"),
        yaxis2=dict(title="Breach %", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.12),
        height=370
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    cat_df = closed.groupby("category", as_index=False)["sla_breached_flag"].sum().sort_values("sla_breached_flag", ascending=True)
    fig2 = px.bar(cat_df, x="sla_breached_flag", y="category", orientation="h", title="SLA Breaches by Issue Category",
                  labels={"sla_breached_flag": "SLA Breaches", "category": "Category"}, color_discrete_sequence=["#ef4444"])
    fig2.update_layout(height=370)
    st.plotly_chart(fig2, use_container_width=True)

# Row 2: Escalation Impact & Departmental Demand
col3, col4 = st.columns(2)

with col3:
    closed["Escalation"] = closed["escalated_flag"].map({0: "Direct (No Escalation)", 1: "Escalated"})
    esc_df = closed.groupby(["tier_resolved", "Escalation"], as_index=False)["resolution_hrs"].mean()
    fig3 = px.bar(esc_df, x="tier_resolved", y="resolution_hrs", color="Escalation", barmode="group",
                  title="Avg MTTR (Hrs) by Support Tier & Escalation",
                  labels={"tier_resolved": "Support Tier", "resolution_hrs": "Avg Resolution Hrs"},
                  color_discrete_map={"Direct (No Escalation)": "#10b981", "Escalated": "#dc2626"})
    fig3.update_layout(height=370)
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    dept_df = filtered.groupby("department", as_index=False)["ticket_id"].count()
    fig4 = px.pie(dept_df, names="department", values="ticket_id", hole=0.45, title="Ticket Share by Department")
    fig4.update_layout(height=370)
    st.plotly_chart(fig4, use_container_width=True)

