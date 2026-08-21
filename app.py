# Fixed Dynamic Simulation: Salary stays constant, shock drains emergency cash first
months = 12
opt_ef, opt_debt, opt_inv = float(ef), float(debt), 0.0
naive_ef, naive_debt, naive_inv = float(ef), float(debt), 0.0
opt_history, naive_history, monthly_logs = [], [], []

for m in range(1, months + 1):
    # Salary stays strictly constant
    m_income = income
    m_expense = expenses
    shock_event_txt = "Normal Operations"
    
    # 1. SHOCK HIT: Directly drain Emergency Fund first
    if enable_shock and m == shock_month and shock_amount > 0:
        if opt_ef >= shock_amount:
            # Emergency fund completely covers the shock
            opt_ef -= shock_amount
            shock_event_txt = f"🚨 Shock ₹{shock_amount:,} hit: Paid 100% from Emergency Fund. Remaining EF: ₹{opt_ef:,.0f}"
        else:
            # Emergency fund depleted, remainder becomes toxic debt
            uncovered = shock_amount - opt_ef
            shock_event_txt = f"🚨 Shock ₹{shock_amount:,} hit: Drained entire EF (₹{opt_ef:,.0f}), balance ₹{uncovered:,.0f} added to debt."
            opt_ef = 0.0
            opt_debt += uncovered
        
        # Naive Strategy ignores EF and dumps the entire shock onto high-interest credit card
        naive_debt += shock_amount

    # 2. MONTHLY CASH FLOW ALLOCATION (Surplus = Income - Expense)
    surplus = max(0.0, m_income - m_expense)
    allocated_ef, allocated_debt, allocated_inv = 0.0, 0.0, 0.0

    # Step A: Refill Emergency Buffer back to 1 month of living expenses
    if opt_ef < m_expense and surplus > 0:
        needed = m_expense - opt_ef
        alloc = min(surplus, needed)
        opt_ef += alloc
        allocated_ef += alloc
        surplus -= alloc

    # Step B: Pay down high-interest debt aggressively
    if opt_debt > 0 and surplus > 0:
        pay = min(surplus, opt_debt)
        opt_debt -= pay
        allocated_debt += pay
        surplus -= pay

    # Step C: Invest whatever is left over
    if surplus > 0:
        opt_inv += surplus
        allocated_inv += surplus

    # Apply standard interest/growth
    opt_inv *= 1.007   # ~8.4% annual returns
    if opt_debt > 0:
        opt_debt *= 1.015  # 18% APR debt interest
    
    opt_net_worth = (opt_ef + opt_inv) - opt_debt
    opt_history.append(opt_net_worth)

    # 3. NAIVE STRATEGY (Static: blindly invests 50% surplus, ignores emergency cushion)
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
        "Salary (Fixed)": m_income,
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
