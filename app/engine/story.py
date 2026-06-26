"""
Storyboard generator. Turns a project's verified numbers into an ordered list
of narrated beats. The animation NEVER hand-codes a project: it renders these
beat objects. Change the data -> the story redraws itself.

Beat spine (same for every project):
  deal -> plan -> money_in -> work_spend -> budget_actual -> ar -> verdict
"""
from .compute import PROJ


def _say(n):
    """Speak a figure naturally for narration (no currency word)."""
    sign = "negative " if n < 0 else ""
    n = abs(n)
    if n >= 1_000_000:
        return f"{sign}{n/1_000_000:.2f} million"
    if n >= 1_000:
        return f"{sign}{round(n/1_000):,} thousand"
    return f"{sign}{n:,.0f}"


def _pct(x):
    return f"{x*100:.0f}%"


def storyboard(code):
    p = next((x for x in PROJ if x["code"] == code), None)
    if not p:
        return None
    name = p["name"]
    owner = p["owner"]
    trade = p["trade"]
    trade_l = trade.lower()

    beats = [
        {
            "type": "deal", "eyebrow": "The deal", "label": "Contract value",
            "value": p["contract"],
            "caption": f"{owner} region · {trade}",
            "narration": f"The {trade_l} store in {owner} carries an annual sales plan of {_say(p['contract'])}.",
        },
        {
            "type": "plan", "eyebrow": "The plan", "label": "Planned profit",
            "value": p["budget_profit"], "value2": p["budget_cost"],
            "pct": p["budget_margin_pct"],
            "caption": f"{_pct(p['budget_margin_pct'])} planned margin",
            "narration": f"To stock and run it for the year we budgeted {_say(p['budget_cost'])} in cost, "
                         f"leaving a planned profit of {_say(p['budget_profit'])} — "
                         f"a {_pct(p['budget_margin_pct'])} margin.",
        },
        {
            "type": "money_in", "eyebrow": "The money in", "label": "Collected so far",
            "value": p["cash_in"],
            "caption": "takings banked + settlements received",
            "narration": f"So far we've collected {_say(p['cash_in'])} in the {owner} region "
                         f"from takings and settlements.",
        },
        {
            "type": "work_spend", "eyebrow": "Work vs. spend", "label": "Sold YTD",
            "value": p["achievement"], "value2": p["cost_to_date"], "pct": p["pct_complete"],
            "caption": f"{_pct(p['pct_complete'])} of plan · sales vs cost",
            "narration": f"We've booked {_say(p['earned_revenue'])} in sales, "
                         f"{_pct(p['pct_complete'])} of the year's plan, and spent {_say(p['cost_to_date'])} "
                         f"in cost to get there.",
        },
        {
            "type": "ar", "eyebrow": "Settlements due", "label": "Settlements due",
            "value": p["ar"],
            "caption": "marketplace / supplier / loyalty settlements",
            "narration": (
                f"There's {_say(p['ar'])} in settlements still due — marketplace, supplier "
                f"and loyalty money earned but not yet banked."
                if p["ar"] > 0 else
                "Takings are banked as they sell, so there's effectively nothing outstanding in settlements."
            ),
        },
        {
            "type": "verdict", "eyebrow": "The verdict", "label": "Net cash",
            "value": p["net_cash"],
            "caption": "the real position, in full",
            # the large closing panel: multiple grounded figures shown together
            "panel": [
                {"k": "Earned revenue", "v": p["earned_revenue"], "tone": "neutral",
                 "note": "sales booked (ours)"},
                {"k": "Finance revenue", "v": p["finance_revenue"], "tone": "neutral",
                 "note": "finance book"},
                {"k": "Cost to date", "v": p["cost_to_date"], "tone": "neutral",
                 "note": "actually spent"},
                {"k": "Cost to complete", "v": p["cost_to_complete"], "tone": "muted",
                 "note": "budget left to spend"},
                {"k": "Estimated P&L", "v": p["current_pl"], "tone": "pl",
                 "note": "sales − cost"},
                {"k": "Finance P&L", "v": p["finance_pl"], "tone": "pl",
                 "note": "finance rev − cost"},
                {"k": "Target revenue", "v": p["target_revenue"], "tone": "muted",
                 "note": f"cost + {_pct(p['budget_margin_pct'])} margin"},
                {"k": "After receivables", "v": p["pl_after_ar_fin"], "tone": "pl",
                 "note": "P&L + AR", "lens": True,
                 "v_est": p["pl_after_ar_est"], "v_fin": p["pl_after_ar_fin"]},
                {"k": "Net cash", "v": p["net_cash"], "tone": "pl",
                 "note": "cash in − out"},
            ],
            "narration": _verdict_line(p, "finance"),
            "narration_fin": _verdict_line(p, "finance"),
            "narration_est": _verdict_line(p, "estimated"),
            "narration": _verdict_line(p),
        },
    ]
    return {"code": p["code"], "name": name, "owner": owner, "trade": trade,
            "manager": p["manager"], "beats": beats}


def _verdict_line(p, lens="finance"):
    parts = [f"Here's where it really stands. We've booked {_say(p['earned_revenue'])} "
             f"in sales against {_say(p['cost_to_date'])} spent, so our estimated profit to date is "
             f"{_say(p['estimated_pl'])}."]
    parts.append(f"Finance books it at {_say(p['finance_pl'])}.")
    if p["ar"] > 0:
        if lens == "estimated":
            parts.append(f"With {_say(p['ar'])} in settlements still due, the estimated position moves to "
                         f"{_say(p['pl_after_ar_est'])} once banked.")
        else:
            parts.append(f"With {_say(p['ar'])} in settlements still due, the finance position moves to "
                         f"{_say(p['pl_after_ar_fin'])} once banked.")
    if p["cost_to_complete"] > 0:
        parts.append(f"There's {_say(p['cost_to_complete'])} of budgeted cost left to run and stock it for the rest of the year.")
    if p["net_cash"] < 0:
        parts.append(f"Net cash is {_say(p['net_cash'])} — stock and setup spend is landing ahead of the sales ramp.")
    elif p["net_cash"] > 0:
        parts.append(f"Net cash is positive at {_say(p['net_cash'])} — the store generates more than it spends.")
    return " ".join(parts)


def all_storyboards():
    return {p["code"]: storyboard(p["code"]) for p in PROJ}
