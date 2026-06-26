"""
Verification layer.

The model is allowed to compute freely, but any number it asserts must be
declared in a machine-readable ```checks block: a JSON array of
  {"claim": "...", "formula": "<arithmetic over ground-truth names>", "result": <number>}

This module:
  - extracts that block from the model output,
  - re-evaluates each formula DETERMINISTICALLY against the ground-truth
    namespace using a sandboxed AST evaluator (no eval, no names except the
    whitelisted ground-truth variables, no function calls),
  - compares the model's claimed result to the recomputed value,
  - returns an overall status the UI uses for its "reconciled" badge.

This is the concrete implementation of the rule we agreed on:
"the LLM may calculate anything, but no derived number reaches the owner
unverified."
"""
import ast
import json
import re
import operator

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}

# tolerance: KD figures are reported to the nearest whole unit; allow rounding
ABS_TOL = 1.0
REL_TOL = 0.005  # 0.5%


def safe_eval(expr: str, variables: dict) -> float:
    """Evaluate arithmetic over a fixed variable namespace. Raises on anything else."""
    node = ast.parse(expr, mode="eval").body

    def ev(n):
        if isinstance(n, ast.Constant):
            if isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
                return n.value
            raise ValueError("only numeric constants allowed")
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in _OPS:
            return _OPS[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Name):
            if n.id in variables:
                return variables[n.id]
            raise ValueError(f"unknown variable '{n.id}'")
        raise ValueError("unsupported expression")

    return ev(node)


_CHECKS_RE = re.compile(r"```checks\s*(.*?)```", re.S | re.I)


def extract_checks(text: str):
    """Return (clean_text_without_block, parsed_checks_list_or_None)."""
    m = _CHECKS_RE.search(text)
    if not m:
        return text.strip(), None
    clean = (text[:m.start()] + text[m.end():]).strip()
    try:
        checks = json.loads(m.group(1).strip())
        if not isinstance(checks, list):
            checks = None
    except Exception:
        checks = None
    return clean, checks


def _close(a, b):
    return abs(a - b) <= max(ABS_TOL, REL_TOL * max(abs(a), abs(b)))


def verify(text: str, variables: dict) -> dict:
    """
    Returns:
      {
        "reply": <text shown to user, checks block stripped>,
        "status": "verified" | "caution" | "unverified",
        "checks": [ {claim, formula, claimed, recomputed, ok} ... ],
      }
    status:
      verified   -> at least one check, all passed
      caution    -> at least one check failed (or a formula didn't evaluate)
      unverified -> model stated no derived numbers / emitted no block
    """
    reply, checks = extract_checks(text)
    if not checks:
        return {"reply": reply, "status": "unverified", "checks": []}

    results, all_ok, any_check = [], True, False
    for c in checks:
        claim = str(c.get("claim", ""))
        formula = str(c.get("formula", ""))
        claimed = c.get("result", None)
        rec = {"claim": claim, "formula": formula, "claimed": claimed,
               "recomputed": None, "ok": False}
        try:
            val = safe_eval(formula, variables)
            rec["recomputed"] = round(val, 2)
            rec["ok"] = isinstance(claimed, (int, float)) and _close(float(claimed), val)
            any_check = True
        except Exception as e:
            rec["error"] = str(e)
        if not rec["ok"]:
            all_ok = False
        results.append(rec)

    status = "verified" if (any_check and all_ok) else "caution"
    return {"reply": reply, "status": status, "checks": results}
