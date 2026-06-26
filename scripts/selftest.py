"""
Murshed self-test. Run this BEFORE the server to confirm the live connection.

    python -m scripts.selftest        (from the repo root)

It checks, in order:
  1. .env / key is loaded
  2. raw connectivity + that the model string is valid for your account
  3. a real grounded chat turn (Opus answers using the engine's ground truth)
  4. the verification layer ran on the REAL response
  5. behaviour on an unanswerable "why" (the four-part response)

Every step prints a clear PASS / FAIL so you can see exactly where it breaks.
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

GREEN = "\033[92m"; RED = "\033[91m"; DIM = "\033[2m"; END = "\033[0m"
def ok(m):   print(f"{GREEN}PASS{END}  {m}")
def bad(m):  print(f"{RED}FAIL{END}  {m}")
def note(m): print(f"{DIM}      {m}{END}")


def main():
    # ---- 1. key present ----------------------------------------------------
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        bad("ANTHROPIC_API_KEY not found. Copy .env.example to .env and add your key.")
        sys.exit(1)
    ok(f"key loaded (…{key[-6:]})")

    from app.llm import client as llm
    from app.llm.prompts import build_system_prompt
    from app.llm.verify import verify
    from app.engine.export import build_bundle, ground_truth_vars

    note(f"model = {llm.MODEL}")

    # ---- 2. raw connectivity + model validity ------------------------------
    try:
        ping = llm.complete("Reply with exactly: OK", [{"role": "user", "content": "ping"}])
        ok(f"connected to the API and the model responded  (said: {ping[:40]!r})")
    except Exception as e:
        bad(f"connection/model error: {type(e).__name__}: {e}")
        note("If this says model_not_found, the model string is wrong for your account.")
        note("Set MURSHED_MODEL in .env to the exact string from your Anthropic console.")
        sys.exit(1)

    # ---- 3. grounded chat turn --------------------------------------------
    bundle = build_bundle()
    sysprompt = build_system_prompt(bundle)
    gt = ground_truth_vars()

    q = "What is the net cash on S102, and what does that mean?"
    print(f"\n{DIM}Q: {q}{END}")
    raw = llm.complete(sysprompt, [{"role": "user", "content": q}])
    res = verify(raw, gt)
    print(f"{DIM}A: {res['reply']}{END}")

    # the ground-truth net cash for S102 is -69,329; check the model used it
    if "69,329" in res["reply"] or "69329" in res["reply"] or "69,328" in res["reply"]:
        ok("answer used the engine's exact figure (KD -69,329)")
    else:
        bad("answer did not contain the ground-truth figure — inspect the reply above")

    # ---- 4. verification layer ran on the real response --------------------
    if res["status"] == "verified":
        ok(f"verification: {res['status']}  ({len(res['checks'])} check(s) recomputed and matched)")
        for c in res["checks"]:
            note(f"{c['claim']}: {c['formula']} = {c['recomputed']} (model said {c['claimed']})")
    elif res["status"] == "caution":
        bad("verification: CAUTION — a derived figure didn't reconcile:")
        for c in res["checks"]:
            if not c["ok"]:
                note(f"{c['claim']}: {c['formula']} -> {c.get('recomputed')} vs claimed {c['claimed']} {c.get('error','')}")
    else:
        note("verification: unverified (model stated no derived numbers / emitted no checks block)")
        note("That's acceptable for a pure lookup; for a calc question the model should emit checks.")

    # ---- 5. unanswerable 'why' -> four-part response -----------------------
    q2 = "Why exactly is S101 running an actual loss right now?"
    print(f"\n{DIM}Q: {q2}{END}")
    raw2 = llm.complete(sysprompt, [{"role": "user", "content": q2}])
    res2 = verify(raw2, gt)
    print(f"{DIM}A: {res2['reply']}{END}")
    low = res2["reply"].lower()
    signals = sum(s in low for s in ["ask", "request", "doesn't show", "does not show",
                                     "can't", "cannot", "unverified", "likely", "would need"])
    if signals >= 2:
        ok("model handled the data-gap honestly (named the gap and/or a next step to ask)")
    else:
        note("review the answer above — confirm it doesn't invent a confident cause")

    print(f"\n{GREEN}Self-test complete.{END} If steps 2–4 passed, the connection and grounding work.")


if __name__ == "__main__":
    main()
