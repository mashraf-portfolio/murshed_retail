"""
Deterministic engine — the single source of numerical truth.
Computes per-project metrics, portfolio totals, the three groupings
(manager / contractor / trade) and structured findings. Dashboard, video and
chat all consume this; the LLM verifies its numbers against it.
"""
from .data import PROJECTS, SNAPSHOT_LABEL, COMMISSION


def project_metrics(p):
    contract = p["contract"]
    budget_profit = contract - p["budget_cost"]
    budget_margin_pct = (budget_profit / contract) if contract else 0
    net_cash = p["cash_in"] - p["cash_out"]
    earned_revenue = p["achievement"]          # sales booked to date = revenue earned
    cost_to_date = p["cost_paid"]
    current_pl = earned_revenue - cost_to_date # our honest profit/loss to date
    cost_to_complete = p["budget_cost"] - cost_to_date   # remaining budgeted spend
    # finance's own figures, carried as-is from the sheet
    finance_revenue = p.get("revenue_may", 0)
    finance_pl = p.get("actual_profit", 0)     # = finance_revenue - cost (sheet AL)
    # commission sub-model
    com = COMMISSION.get(p["code"], {"co_share": 0, "commission_paid": 0})
    comm_after_share = budget_profit + com["co_share"]
    comm_gross = comm_after_share * 0.10
    comm_net = comm_gross - com["commission_paid"]
    return {
        **p,
        "budget_profit": round(budget_profit, 2),
        "budget_margin_pct": budget_margin_pct,
        "net_cash": round(net_cash, 2),
        "pct_complete": (earned_revenue / contract) if contract else 0,
        "billing_receivable": round(earned_revenue - p["cash_in"], 2),
        # --- revenue: ours (estimate) and finance's ---
        "earned_revenue": round(earned_revenue, 2),          # ours = sales booked
        "finance_revenue": round(finance_revenue, 2),        # finance sheet (hard-coded book figure)
        "cost_to_date": round(cost_to_date, 2),
        "cost_to_complete": round(cost_to_complete, 2),      # budget cost − spent
        # --- P&L: estimated (ours, sales-based) and finance's ---
        "estimated_pl": round(current_pl, 2),               # sales − cost (estimated lens)
        "current_pl": round(current_pl, 2),                 # alias kept for back-compat
        "finance_pl": round(finance_pl, 2),                 # finance revenue − cost (sheet)
        "target_revenue": round(cost_to_date * (1 + budget_margin_pct), 2),  # cost × (1+budget margin), per project
        # both after-AR versions; the front-end toggle picks the primary
        "pl_after_ar_est": round(current_pl + p["ar"], 2),  # estimated P&L + AR
        "pl_after_ar_fin": round(finance_pl + p["ar"], 2),  # finance P&L + AR
        "pl_after_ar": round(finance_pl + p["ar"], 2),      # default primary = finance (back-compat)
        # --- commission sub-model (drawer only) ---
        "comm_co_share": round(com["co_share"], 2),
        "comm_after_share": round(comm_after_share, 2),
        "comm_gross": round(comm_gross, 2),
        "comm_paid": round(com["commission_paid"], 2),
        "comm_net": round(comm_net, 2),
    }


PROJ = [project_metrics(p) for p in PROJECTS]

_SUM_FIELDS = ["contract", "budget_cost", "budget_profit", "cash_in", "cash_out",
               "net_cash", "ar", "achievement", "cost_paid",
               "earned_revenue", "finance_revenue", "cost_to_date", "cost_to_complete",
               "current_pl", "estimated_pl", "finance_pl", "target_revenue",
               "pl_after_ar", "pl_after_ar_est", "pl_after_ar_fin",
               "comm_net"]


def _aggregate(rows):
    agg = {k: round(sum(r[k] for r in rows), 2) for k in _SUM_FIELDS}
    agg["budget_margin_pct"] = (agg["budget_profit"] / agg["contract"]) if agg["contract"] else 0
    agg["pct_complete"] = (agg["achievement"] / agg["contract"]) if agg["contract"] else 0
    agg["current_margin_pct"] = (agg["current_pl"] / agg["earned_revenue"]) if agg["earned_revenue"] else 0
    agg["count"] = len(rows)
    return agg


def totals():
    return _aggregate(PROJ)


def grouping(dim):
    """dim in {'manager','owner','trade'}. Ordered list of groups, biggest first."""
    keys = []
    for p in PROJ:
        if p[dim] not in keys:
            keys.append(p[dim])
    groups = [{"key": k, "codes": [r["code"] for r in PROJ if r[dim] == k],
               "totals": _aggregate([r for r in PROJ if r[dim] == k])} for k in keys]
    groups.sort(key=lambda g: -g["totals"]["contract"])
    return groups


def _kd(n):
    return f"KD {n:,.0f}" if n >= 0 else f"\u2212KD {abs(n):,.0f}"


def findings():
    t = totals()
    f = []

    cats = []
    for p in PROJ:
        if p["trade"] not in cats:
            cats.append(p["trade"])
    cat_str = ", ".join(cats[:-1]) + " and " + cats[-1] if len(cats) > 1 else (cats[0] if cats else "")
    f.append({"id": "vitals", "severity": "info", "layer": "stand",
        "headline": "The portfolio at a glance",
        "detail": f"{len(PROJ)} live stores worth {_kd(t['contract'])} in annual plan across "
                  f"{cat_str}. {t['pct_complete']*100:.0f}% of plan sold so far, "
                  f"planned at a {t['budget_margin_pct']*100:.0f}% margin."})

    f.append({"id": "budget_vs_actual", "severity": "alert" if t["current_pl"] < 0 else "good",
        "layer": "stand",
        "headline": "Planned profit vs. where it actually sits",
        "detail": f"The portfolio is budgeted to make {_kd(t['budget_profit'])} "
                  f"({t['budget_margin_pct']*100:.0f}%), but actual profit to date "
                  f"(sales booked minus cost spent) is {_kd(t['current_pl'])} \u2014 "
                  f"cost is running ahead of booked sales while the big new stores ramp. "
                  f"With {_kd(t['ar'])} in receivables still owed, that recovers toward "
                  f"{_kd(t['pl_after_ar'])} once collected."})

    f.append({"id": "net_cash", "severity": "warn" if t["net_cash"] < 0 else "good",
        "layer": "stand",
        "headline": "The portfolio is consuming cash" if t["net_cash"] < 0 else "Cash positive",
        "detail": f"Net cash is {_kd(t['net_cash'])} with {_kd(t['ar'])} in AR outstanding. "
                  f"Cash out is running ahead of takings across the portfolio while new stores ramp."})

    big = sorted(PROJ, key=lambda x: -x["contract"])[:3]
    share = sum(b["contract"] for b in big) / t["contract"]
    f.append({"id": "concentration", "severity": "warn", "layer": "portion",
        "headline": "Three stores carry the portfolio",
        "detail": f"{big[0]['code']}, {big[1]['code']} and {big[2]['code']} are "
                  f"{share*100:.0f}% of annual plan and average "
                  f"{sum(b['pct_complete'] for b in big)/3*100:.0f}% complete \u2014 most of "
                  f"the portfolio's value hasn't ramped yet.",
        "projects": [b["code"] for b in big]})

    drains = sorted(PROJ, key=lambda x: x["net_cash"])[:3]
    f.append({"id": "cash_drains", "severity": "alert", "layer": "why",
        "headline": "Where the cash is going",
        "detail": "Deepest negative net cash: " +
                  ", ".join(f"{d['code']} ({_kd(d['net_cash'])})" for d in drains) +
                  ". These stores are consuming the most cash right now.",
        "projects": [d["code"] for d in drains]})

    eroding = [p for p in PROJ if p["pct_complete"] >= 0.35 and p["current_pl"] < 0]
    if eroding:
        e = min(eroding, key=lambda x: x["current_pl"])
        f.append({"id": f"erosion_{e['code']}", "severity": "warn", "layer": "why",
            "headline": f"{e['code']} \u2014 margin slipping, not just early spend",
            "detail": f"{e['code']} ({e['trade']}, {e['manager']}) is "
                      f"{e['pct_complete']*100:.0f}% done but actual profit is "
                      f"{_kd(e['current_pl'])} (sales minus cost) against a budgeted {_kd(e['budget_profit'])}. "
                      f"At this stage that's real margin erosion to investigate, not just new-store ramp.",
            "projects": [e["code"]]})

    clean = [p for p in PROJ if p["net_cash"] > 0 and p["current_pl"] > 0]
    if clean:
        c = max(clean, key=lambda x: x["net_cash"])
        f.append({"id": f"clean_{c['code']}", "severity": "good", "layer": "portion",
            "headline": f"{c['code']} is the model store",
            "detail": f"{c['code']} ({c['trade']}, {c['manager']}, {c['owner']}) self-funds: "
                      f"net cash {_kd(c['net_cash'])}, profit to date {_kd(c['current_pl'])}, "
                      f"{c['pct_complete']*100:.0f}% of plan sold. The pattern to copy.",
            "projects": [c["code"]]})

    tg = grouping("trade")
    wt = min(tg, key=lambda g: g["totals"]["net_cash"])
    f.append({"id": "trade_cash", "severity": "warn", "layer": "portion",
        "headline": f"{wt['key']} is the heaviest cash drain by trade",
        "detail": f"{wt['key']} ({wt['totals']['count']} stores) is at net cash "
                  f"{_kd(wt['totals']['net_cash'])} on {_kd(wt['totals']['contract'])} "
                  f"of annual plan."})

    return {"label": SNAPSHOT_LABEL, "findings": f}
