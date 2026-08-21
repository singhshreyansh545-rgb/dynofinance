import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="DynoFinance | Dynamic Resilience Engine",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Title Header
st.title("⚡ DynoFinance: Autonomous Health Engine")
st.caption("Mathematical cash-flow optimization with dynamic crisis self-healing.")
st.write("---")

# --- 2. SIDEBAR INPUTS & PRESETS ---
with st.sidebar:
    st.header("⚡ Control Console")
    scenario = st.radio(
        "Load Preset Demo Profile:",
        ("Custom", "Preset A: Fresh Grad with High Debt", "Preset B: Medical Crisis Shock", "Preset C: Tech Layoff Shock"),
        index=2
    )

    if scenario == "Preset A: Fresh Grad with High Debt":
        d_inc, d_exp, d_debt, d_ef, d_shock_en, d_sm, d_sa = 45000, 25000, 70000, 5000, False, 1, 0
    elif scenario == "Preset B: Medical Crisis Shock":
        d_inc, d_exp, d_debt, d_ef, d_shock_en, d_sm, d_sa = 75000, 30000, 40000, 25000, True, 4, 55000
    elif scenario == "Preset C: Tech Layoff Shock":
        d_inc, d_exp, d_debt, d_ef, d_shock_en, d_sm, d_sa = 90000, 40000, 30000, 50000, True, 5, 45000
    else:
        d_inc, d_exp, d_debt, d_ef, d_shock_en, d_sm, d_sa = 70000, 30000, 40000, 20000, True, 4, 45000

    st.subheader("👤 Financial Profile")
    income = st.slider("Monthly Take-Home (₹)", 20000, 200000, d_inc, 5000)
    expenses = st.slider("Fixed Living Essentials (₹)", 10000, 100000, d_exp, 2500)
    debt = st.slider("High-Interest Debt (₹)", 0, 200000, d_debt, 5000)
    ef = st.slider("Emergency Reserve (₹)", 0, 150000, d_ef, 5000)

    st.subheader("⚠️ Dynamic Shock Injector")
    enable_shock = st.toggle("Enable Crisis Shock", value=d_shock_en)
    shock_month = st.slider("Shock Month", 1, 12, d_sm) if enable_shock else 0
    shock_amount = st.slider("Shock Magnitude (₹)", 5000, 150000, d_sa, 5000) if enable_shock else 0

# --- 3. DYNAMIC SIMULATION LOGIC ---
months = 12
opt_ef, opt_debt, opt_inv = float(ef), float(debt), 0.0
naive_ef, naive_debt, naive_inv = float(ef), float(debt), 0.0
opt_history, naive_history, monthly_logs = [], [], []

for m in range(1, months + 1):
    m_income = income
    m_expense = expenses
    shock_event_txt = "Normal Operations"

    # 1. Shock Hit: Deduct from Emergency Reserve first
    if enable_shock and m == shock_month and shock_amount > 0:
        if opt_ef >= shock_amount:
            opt_ef -= shock_amount
            shock_event_txt = f"🚨 Shock ₹{shock_amount:,} paid 100% from Emergency Fund. Remaining EF: ₹{opt_ef:,.0f}"
        else:
            uncovered = shock_amount - opt_ef
            shock_event_txt = f"🚨 Shock ₹{shock_amount:,} drained EF (₹{opt_ef:,.0f})! Remaining ₹{uncovered:,.0f} added to debt."
            opt_ef = 0.0
            opt_debt += uncovered
        
        # Naive dumps entire shock onto high-interest debt
        naive_debt += shock_amount

    # 2. Optimized Cash-Flow Allocation
    surplus = max(0.0, m_income - m_expense)
    allocated_ef, allocated_debt, allocated_inv = 0.0, 0.0, 0.0

    # Step A: Restore emergency floor
    if opt_ef < m_expense and surplus > 0:
        needed = m_expense - opt_ef
        alloc = min(surplus, needed)
        opt_ef += alloc
        allocated_ef += alloc
        surplus -= alloc

    # Step B: Avalanche payoff on toxic debt
    if opt_debt > 0 and surplus > 0:
        pay = min(surplus, opt_debt)
        opt_debt -= pay
        allocated_debt += pay
        surplus -= pay

    # Step C: Long-term compounding investments
    if surplus > 0:
        opt_inv += surplus
        allocated_inv += surplus

    # Compounding growth & liability interest
    opt_inv *= 1.007
    if opt_debt > 0:
        opt_debt *= 1.015
    opt_net_worth = (opt_ef + opt_inv) - opt_debt
    opt_history.append(opt_net_worth)

    # 3. Naive Budget Strategy (Static 50% investing, ignores emergency cushion)
    naive_surplus = max(0.0, m_income - m_expense)
    naive_inv += naive_surplus * 0.5
    min_pay = min(naive_debt, naive_surplus * 0.3)
    naive_debt -= min_pay
    naive_inv *= 1.007
    if naive_debt > 0:
        naive_debt *= 1.015
    naive_net_worth = (naive_ef + naive_inv) - naive_debt
    naive_history.append(naive_net_worth)

    monthly_logs.append({
        "Month": f"Month {m}",
        "Salary": m_income,
        "Expenses": m_expense,
        "Emergency Fund": round(opt_ef, 0),
        "Debt Remaining": round(opt_debt, 0),
        "Investments": round(opt_inv, 0),
        "Allocated to EF": round(allocated_ef, 0),
        "Allocated to Debt": round(allocated_debt, 0),
        "Allocated to Invest": round(allocated_inv, 0),
        "Optimized Net Worth": round(opt_net_worth, 0),
        "Event": shock_event_txt
    })

# Metrics
ef_months = opt_ef / expenses if expenses > 0 else 0
dti_ratio = opt_debt / (income * 12) if income > 0 else 1.0
resilience_score = int(np.clip((min(40, (ef_months / 3.0) * 40)) + (max(0, 40 - (dti_ratio * 100))) + 20, 0, 100))
alpha_saved = opt_history[-1] - naive_history[-1]

# Metric Display Cards
c1, c2, c3, c4 = st.columns(4)
c1.metric("Resilience Score", f"{resilience_score} / 100")
c2.metric("Optimized Net Worth (M12)", f"₹{opt_history[-1]:,.0f}")
c3.metric("Naive Strategy (M12)", f"₹{naive_history[-1]:,.0f}")
c4.metric("Alpha Surplus Created", f"+₹{alpha_saved:,.0f}", delta=f"+₹{alpha_saved:,.0f}")

st.write("")

# --- 4. VISUAL TABS ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 12-Month Trajectory",
    "🌊 Cash Flow Sankey",
    "🎲 Monte Carlo Test (100 Runs)",
    "📄 Action Plan & Export"
])

months_axis = [f"Month {i}" for i in range(1, 13)]

with tab1:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=months_axis, y=opt_history, name="DynoFinance (Optimized)", line=dict(color="#06B6D4", width=3.5), mode='lines+markers'))
    fig.add_trace(go.Scatter(x=months_axis, y=naive_history, name="Standard Budget (Naive)", line=dict(color="#EF4444", width=2.5, dash='dash'), mode='lines+markers'))

    if enable_shock and shock_month <= 12 and shock_amount > 0:
        fig.add_vline(x=shock_month - 1, line_width=2, line_dash="dot", line_color="#F59E0B", annotation_text=f"Shock: -₹{shock_amount:,}", annotation_font_color="#F59E0B")

    fig.update_layout(
        title="<b>12-Month Trajectory: Dynamic Recovery vs. Deficit Bleed</b>",
        xaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.1)", tickprefix="₹"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=400,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    surplus_calc = max(0.0, income - expenses)
    sankey_fig = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15, thickness=20,
            line=dict(color="black", width=0.5),
            label=["Net Monthly Salary", "Fixed Essentials", "Discretionary Surplus", "Emergency Buffer Refill", "Debt Avalanche Payoff", "Compounding Investments"],
            color=["#0284C7", "#EF4444", "#06B6D4", "#F59E0B", "#DC2626", "#10B981"]
        ),
        link=dict(
            source=[0, 0, 2, 2, 2],
            target=[1, 2, 3, 4, 5],
            value=[expenses, surplus_calc, monthly_logs[0]["Allocated to EF"], monthly_logs[0]["Allocated to Debt"], monthly_logs[0]["Allocated to Invest"]]
        )
    )])
    sankey_fig.update_layout(title="<b>Month 1 Optimal Cash-Flow Allocation Flow</b>", height=380, margin=dict(l=20, r=20, t=40, b=20))
    st.plotly_chart(sankey_fig, use_container_width=True)

with tab3:
    np.random.seed(42)
    sim_runs = []
    for _ in range(100):
        run_history = []
        r_ef, r_debt, r_inv = float(ef), float(debt), 0.0
        for m in range(1, 13):
            rand_expense = expenses * np.random.uniform(0.95, 1.10)
            rand_return = np.random.normal(1.007, 0.015)
            s_surplus = income - rand_expense
            if r_ef < rand_expense:
                alloc = min(s_surplus, rand_expense - r_ef)
                r_ef += alloc
                s_surplus -= alloc
            if s_surplus > 0 and r_debt > 0:
                p = min(s_surplus, r_debt)
                r_debt -= p
                s_surplus -= p
            if s_surplus > 0:
                r_inv += s_surplus
            r_inv *= rand_return
            if r_debt > 0:
                r_debt *= 1.015
            run_history.append((r_ef + r_inv) - r_debt)
        sim_runs.append(run_history)

    sim_runs = np.array(sim_runs)
    p10 = np.percentile(sim_runs, 10, axis=0)
    p50 = np.percentile(sim_runs, 50, axis=0)
    p90 = np.percentile(sim_runs, 90, axis=0)

    mc_fig = go.Figure()
    mc_fig.add_trace(go.Scatter(x=months_axis, y=p90, line=dict(width=0), showlegend=False))
    mc_fig.add_trace(go.Scatter(x=months_axis, y=p10, line=dict(width=0), fill='tonexty', fillcolor='rgba(6, 182, 212, 0.2)', name='80% Confidence Band'))
    mc_fig.add_trace(go.Scatter(x=months_axis, y=p50, line=dict(color='#06B6D4', width=3), name='Median Expected Path'))
    mc_fig.update_layout(title="<b>100-Run Stochastic Macroeconomic Simulation</b>", height=380, margin=dict(l=20, r=20, t=40, b=20), yaxis=dict(tickprefix="₹"))
    st.plotly_chart(mc_fig, use_container_width=True)

with tab4:
    df_logs = pd.DataFrame(monthly_logs)
    st.dataframe(df_logs, use_container_width=True)
    csv = df_logs.to_csv(index=False).encode('utf-8')
    st.download_button("📥 Export 12-Month Action Blueprint (CSV)", data=csv, file_name="DynoFinance_Action_Plan.csv", mime="text/csv")

# Mathematical Formulation Footer
with st.expander("🧠 Mathematical Formulation & Optimization Rationale", expanded=True):
    st.markdown(r"""
    **Objective Optimization Function:**
    $$\max \sum_{t=1}^{12} \left[ \text{NetWorth}_t - \lambda \cdot \text{DefaultRisk}_t - \gamma \cdot \text{InterestBleed}_t \right]$$
    * **Direct Reserve Absorption:** Shocks are absorbed from liquid reserves first to eliminate high-interest compounding debt.
    * **Dynamic Self-Healing:** The engine freezes non-essential investments in following months to rebuild the emergency buffer.
    """)
