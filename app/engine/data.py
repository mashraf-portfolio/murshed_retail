"""
Canonical retail portfolio — single snapshot (as of May 2026).
This is the ONLY file you repopulate when a new monthly report arrives.

Grain: one row per STORE. Dimensions on the spine: store, category,
manager, region. All money in KD. The business is a multi-region retailer;
each store rolls up to a REGION and trades primarily in one CATEGORY.

FIELD DEFINITIONS (retail lens):
  contract      : annual sales plan for the store (target revenue for the year)
  budget_cost   : planned cost to run + stock the store for the year (COGS + opex)
  cash_in       : cash collected to date (takings banked + settlements received)
  cash_out      : cash spent to date (stock purchases, rent, payroll, opex)
  ar            : receivables outstanding (marketplace/loyalty/supplier settlements
                  owed to the store), per finance subledger — given, not derived
  achievement   : sales booked to date (revenue earned year-to-date)
  cost_paid     : actual cost incurred to date
  revenue_may   : revenue recognized as of May 2026 (per finance; see note)
  actual_profit : actual profit/loss to date = revenue_may - cost_paid (given)
NOTE: revenue_may is a finance-recognized figure; confirm derivation with finance
  before leaning on it hard.
"""

SNAPSHOT_LABEL = "May 2026"

# Stores. owner = REGION (North / South / Capital / Coast / Online),
# trade = CATEGORY, manager = store/regional manager.
# Tuned so the NORTH region reads as the margin-trouble region (slide-36 scenario).
PROJECTS = [
    # --- NORTH region: the margin-drop story lives here (two eroding stores) ---
    {'code': 'S101', 'name': 'North Mall — Electronics', 'trade': 'Electronics', 'owner': 'North', 'manager': 'Layla', 'expiry': '2026-12-31', 'contract': 1650000, 'work_orders': 0, 'budget_cost': 1416632.73, 'cash_in': 503108.82, 'cash_out': 612187.49, 'ar': 98835.85, 'achievement': 561714.44, 'cost_paid': 636058.83, 'revenue_may': 561447.29, 'actual_profit': -74611.54},
    {'code': 'S102', 'name': 'North Mall — Apparel', 'trade': 'Apparel', 'owner': 'North', 'manager': 'Layla', 'expiry': '2026-12-31', 'contract': 970000, 'work_orders': 0, 'budget_cost': 820383.34, 'cash_in': 520401.29, 'cash_out': 589730.02, 'ar': 47288.17, 'achievement': 530183.24, 'cost_paid': 663980.18, 'revenue_may': 637459.95, 'actual_profit': -26520.22},
    {'code': 'S103', 'name': 'North City — Grocery', 'trade': 'Grocery', 'owner': 'North', 'manager': 'Khalid', 'expiry': '2026-12-31', 'contract': 1490000, 'work_orders': 0, 'budget_cost': 1305094.33, 'cash_in': 636343.76, 'cash_out': 731922.75, 'ar': 110289.68, 'achievement': 673936.73, 'cost_paid': 703413.43, 'revenue_may': 701850.61, 'actual_profit': -1562.82},

    # --- CAPITAL region: the strong, self-funding region ---
    {'code': 'S201', 'name': 'Capital Avenues — Beauty', 'trade': 'Beauty', 'owner': 'Capital', 'manager': 'Mariam', 'expiry': '2026-12-31', 'contract': 1020000, 'work_orders': 0, 'budget_cost': 721108.34, 'cash_in': 549717.0, 'cash_out': 321245.64, 'ar': 0, 'achievement': 481170, 'cost_paid': 329944.47, 'revenue_may': 482688, 'actual_profit': 152743.53},
    {'code': 'S202', 'name': 'Capital Avenues — Electronics', 'trade': 'Electronics', 'owner': 'Capital', 'manager': 'Mariam', 'expiry': '2026-12-31', 'contract': 810000, 'work_orders': 10000, 'budget_cost': 604211.54, 'cash_in': 403313.49, 'cash_out': 238790.39, 'ar': 6595.34, 'achievement': 369458.6, 'cost_paid': 260221.29, 'revenue_may': 382458.78, 'actual_profit': 122237.49},
    {'code': 'S203', 'name': 'Capital Souq — Apparel', 'trade': 'Apparel', 'owner': 'Capital', 'manager': 'Yousef', 'expiry': '2026-12-31', 'contract': 950000, 'work_orders': 0, 'budget_cost': 802500, 'cash_in': 446027.2, 'cash_out': 357687.2, 'ar': 115763.39, 'achievement': 468073.08, 'cost_paid': 327687.2, 'revenue_may': 403943.24, 'actual_profit': 76256.05},

    # --- COAST region: mixed, early-year ramp ---
    {'code': 'S301', 'name': 'Coast Mall — Home', 'trade': 'Home', 'owner': 'Coast', 'manager': 'Sara', 'expiry': '2026-12-31', 'contract': 660000, 'work_orders': 0, 'budget_cost': 506238.35, 'cash_in': 214177.9, 'cash_out': 198196.1, 'ar': 0, 'achievement': 197593.27, 'cost_paid': 163711.42, 'revenue_may': 175743.13, 'actual_profit': 12031.71},
    {'code': 'S302', 'name': 'Coast Mall — Grocery', 'trade': 'Grocery', 'owner': 'Coast', 'manager': 'Sara', 'expiry': '2026-12-31', 'contract': 600000, 'work_orders': 0, 'budget_cost': 498988.35, 'cash_in': 282303.77, 'cash_out': 346483.81, 'ar': 57483.1, 'achievement': 343355.84, 'cost_paid': 357639.06, 'revenue_may': 368405.46, 'actual_profit': 10766.40},
    {'code': 'S303', 'name': 'Coast Plaza — Beauty', 'trade': 'Beauty', 'owner': 'Coast', 'manager': 'Hessa', 'expiry': '2026-12-31', 'contract': 157501, 'work_orders': 0, 'budget_cost': 117698.62, 'cash_in': 41000, 'cash_out': 38190.55, 'ar': 0, 'achievement': 39000, 'cost_paid': 28190.55, 'revenue_may': 36000, 'actual_profit': 7809.45},

    # --- SOUTH region: big new flagships, barely started (the ramp story) ---
    {'code': 'S401', 'name': 'South Gate — Grocery (new)', 'trade': 'Grocery', 'owner': 'South', 'manager': 'Fahad', 'expiry': '2026-12-31', 'contract': 4559550, 'work_orders': 0, 'budget_cost': 4017450, 'cash_in': 120000, 'cash_out': 226329.54, 'ar': 0, 'achievement': 160896.37, 'cost_paid': 171302.94, 'revenue_may': 142492.25, 'actual_profit': -28810.69},
    {'code': 'S402', 'name': 'South Gate — Electronics (new)', 'trade': 'Electronics', 'owner': 'South', 'manager': 'Fahad', 'expiry': '2026-12-31', 'contract': 3785800, 'work_orders': 235000, 'budget_cost': 3017030.74, 'cash_in': 259828.19, 'cash_out': 314384.13, 'ar': 63533.99, 'achievement': 317682.62, 'cost_paid': 278792.64, 'revenue_may': 265099.04, 'actual_profit': -13693.6},
    {'code': 'S403', 'name': 'South Gate — Apparel (new)', 'trade': 'Apparel', 'owner': 'South', 'manager': 'Amani', 'expiry': '2026-12-31', 'contract': 1635000, 'work_orders': -235000, 'budget_cost': 1340000, 'cash_in': 60000, 'cash_out': 131153.96, 'ar': 0, 'achievement': 90000, 'cost_paid': 131153.96, 'revenue_may': 78000, 'actual_profit': -53153.96},

    # --- ONLINE: e-commerce, scaling ---
    {'code': 'S501', 'name': 'Online — Marketplace (Electronics)', 'trade': 'Electronics', 'owner': 'Online', 'manager': 'Dana', 'expiry': '2026-12-31', 'contract': 2600000, 'work_orders': 0, 'budget_cost': 2200000, 'cash_in': 480000, 'cash_out': 470000, 'ar': 120000, 'achievement': 520000, 'cost_paid': 455000, 'revenue_may': 498000, 'actual_profit': 43000},
    {'code': 'S502', 'name': 'Online — Marketplace (Apparel)', 'trade': 'Apparel', 'owner': 'Online', 'manager': 'Dana', 'expiry': '2026-12-31', 'contract': 4671600, 'work_orders': 0, 'budget_cost': 4022825, 'cash_in': 705061, 'cash_out': 705061, 'ar': 0, 'achievement': 760000, 'cost_paid': 705061, 'revenue_may': 742000, 'actual_profit': 36939},
    {'code': 'S503', 'name': 'Online — Beauty & Loyalty', 'trade': 'Beauty', 'owner': 'Online', 'manager': 'Noura', 'expiry': '2026-12-31', 'contract': 1500000, 'work_orders': 0, 'budget_cost': 1201255, 'cash_in': 340000, 'cash_out': 304152.42, 'ar': 22000, 'achievement': 360000, 'cost_paid': 304177.17, 'revenue_may': 358000, 'actual_profit': 53822.83},
]


# Trade-marketing / co-op sub-model (retail analogue of the commission model):
# net = (budget_profit + co_op_support) * 0.10 - rebate_paid
# co_op_support = supplier marketing money committed against the store (shown negative
# as a contra to gross margin in the drawer); rebate_paid = volume rebate already paid out.
COMMISSION = {
    'S101': {'co_share': -82500, 'commission_paid': 1625},
    'S102': {'co_share': -48500, 'commission_paid': 1625},
    'S103': {'co_share': -74500, 'commission_paid': 0},
    'S201': {'co_share': -51000, 'commission_paid': 1625},
    'S202': {'co_share': -40500, 'commission_paid': 1700},
    'S203': {'co_share': -47500, 'commission_paid': 0},
    'S301': {'co_share': -33000, 'commission_paid': 1700},
    'S302': {'co_share': -30000, 'commission_paid': 1700},
    'S303': {'co_share': -7875.05, 'commission_paid': 800},
    'S401': {'co_share': -227977.5, 'commission_paid': 20400},
    'S402': {'co_share': -189290, 'commission_paid': 21125},
    'S403': {'co_share': -81750, 'commission_paid': 0},
    'S501': {'co_share': -130000, 'commission_paid': 0},
    'S502': {'co_share': -233580, 'commission_paid': 0},
    'S503': {'co_share': -75000, 'commission_paid': 0},
}
