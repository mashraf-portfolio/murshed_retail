"""
Builds the single payload the frontend, video and chat consume, plus the flat
ground-truth variable namespace the verification layer uses.
"""
from .data import SNAPSHOT_LABEL
from .compute import PROJ, totals, grouping, findings
from .story import all_storyboards


def build_bundle():
    return {
        "meta": {"label": SNAPSHOT_LABEL, "currency": "KD",
                 "role": "We are a multi-region retailer; the 'owner' field is the region a store rolls up to."},
        "projects": PROJ,
        "totals": totals(),
        "groupings": {"manager": grouping("manager"),
                      "owner": grouping("owner"),
                      "trade": grouping("trade")},
        "findings": findings(),
        "storyboards": all_storyboards(),
    }


def ground_truth_vars():
    """{name: value} namespace allowed inside verification formulas.
    Names: <CODE>_<field> per project, total_<field> for the portfolio."""
    fields = ["contract", "budget_cost", "budget_profit", "cash_in", "cash_out",
              "net_cash", "ar", "achievement", "cost_paid",
              "earned_revenue", "finance_revenue", "cost_to_date", "cost_to_complete",
              "current_pl", "estimated_pl", "finance_pl", "target_revenue",
              "pl_after_ar", "pl_after_ar_est", "pl_after_ar_fin", "comm_net"]
    out = {}
    for p in PROJ:
        for fld in fields:
            out[f"{p['code']}_{fld}"] = round(p[fld], 2)
    t = totals()
    for fld in fields:
        out[f"total_{fld}"] = round(t[fld], 2)
    return out
