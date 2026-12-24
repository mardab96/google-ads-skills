#!/usr/bin/env python3
"""CPA spike decomposition for cpa-spike-diagnosis-google-ads.

Given a per-segment CSV with baseline and spike window columns, computes:
1. The CPC-vs-CVR decomposition of the blended CPA change.
2. The mix-shift test: spike-window CPA recomputed at baseline spend weights.
3. Per-segment contribution to the blended change, plus the unexplained residual.

Input CSV columns (one row per segment, e.g. campaign):
  segment, base_cost, base_clicks, base_conv, spike_cost, spike_clicks, spike_conv

Usage:
  python3 spike_decompose.py segments.csv

Exit codes: 0 ok, 2 could not read input.
"""
import argparse, csv, re, sys

TOTAL_LABELS = {"total", "totals", "grand total", "account total", "all campaigns"}

def is_total_row(row, name_col=None):
    """True for an export's own totals line, such as "Total: Campaigns".
    Counting it next to the rows it sums would double every figure."""
    for cell in (next(iter(row.values()), ""), row.get(name_col)):
        label = str(cell or "").strip().casefold()
        if label in TOTAL_LABELS or label.startswith(("total:", "total of ")):
            print(f"NOTE: totals row left out: {cell}", file=sys.stderr)
            return True
    return False

_NUMBER_MARKS = str.maketrans({"$": None, "%": None, "٬": None, "٫": ".", "٪": None})

def num(v, whole=False):
    """Parse a cell. Blank or unparseable returns None: missing is not zero.
    A decimal comma (1.234,56 or 12,50) is None too: dropping that comma would
    change the amount. So is 1.234 in a whole-number column: it means 1234."""
    v = str(v or "").translate(_NUMBER_MARKS).strip()
    if whole and re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", v):
        return None
    head, comma, tail = v.rpartition(",")
    if comma and ("." in head or len(tail.split(".")[0]) != 3):
        return None
    try:
        return float(v.replace(",", ""))
    except ValueError:
        return None

def pick(header, cands):
    for h in header:
        if any(c == h.strip().lower() or c in h.strip().lower() for c in cands):
            return h
    return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csvfile")
    a = ap.parse_args()

    try:
        with open(a.csvfile, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except OSError as e:
        print(f"READ FAILED (not the same as no spike): {e}", file=sys.stderr)
        sys.exit(2)
    if not rows:
        print("CSV read fine but has zero rows - a finding about the export, not the account.")
        return

    header = list(rows[0].keys())
    cols = {}
    for key in ("base_cost", "base_clicks", "base_conv", "spike_cost", "spike_clicks", "spike_conv"):
        col = pick(header, [key, key.replace("_", " ")])
        if not col:
            sys.exit(f"missing column {key}. Header: {header}")
        cols[key] = col
    c_name = pick(header, ["segment", "campaign", "name"]) or header[0]

    segs = []
    for r in rows:
        if is_total_row(r, c_name):
            continue
        s = {k: num(r.get(c), whole=k.endswith("clicks")) for k, c in cols.items()}
        s["name"] = r.get(c_name, "?")
        segs.append(s)

    # Cost and conversions must be known in both windows for every segment.
    # A blank is an unknown, never a zero.
    missing = [(s["name"], k) for s in segs
               for k in ("base_cost", "base_conv", "spike_cost", "spike_conv") if s[k] is None]
    if missing:
        print("Blank or non-numeric cost/conversion cells - not read as zero. Verdict: needs_data.")
        for name, k in missing:
            print(f"  - segment {name}: {k}")
        return
    clicks_known = all(s[k] is not None for s in segs for k in ("base_clicks", "spike_clicks"))

    B = {k: sum((s[k] or 0.0) for s in segs) for k in cols}
    if not B["base_conv"] or not B["spike_conv"]:
        print("Zero conversions in one window at the blended level - decomposition "
              "needs conversions in both windows. Verdict: needs_data.")
        return
    base_cpa = B["base_cost"] / B["base_conv"]
    spike_cpa = B["spike_cost"] / B["spike_conv"]
    print(f"Blended CPA: {base_cpa:,.2f} -> {spike_cpa:,.2f} "
          f"({(spike_cpa/base_cpa-1)*100:+.1f}%)" if base_cpa else
          f"Blended CPA: {base_cpa:,.2f} -> {spike_cpa:,.2f}")

    # CPA = CPC / CVR, so the log change splits exactly into a CPC part and a CVR part.
    # The log is only defined when every ratio is positive; otherwise say so.
    if not clicks_known or not B["base_clicks"] or not B["spike_clicks"]:
        print("CPC/CVR: click data missing or zero in a window - no CPC/CVR split. Verdict for this part: needs_data.")
    else:
        base_cpc = B["base_cost"] / B["base_clicks"]
        spike_cpc = B["spike_cost"] / B["spike_clicks"]
        base_cvr = B["base_conv"] / B["base_clicks"]
        spike_cvr = B["spike_conv"] / B["spike_clicks"]
        if min(base_cpc, spike_cpc, base_cvr, spike_cvr, base_cpa, spike_cpa) <= 0:
            print("CPC/CVR: a cost or conversion ratio is zero in one window - log split undefined. "
                  "Verdict for this part: needs_data.")
        else:
            import math
            print(f"CPC:  {base_cpc:,.2f} -> {spike_cpc:,.2f} ({(spike_cpc/base_cpc-1)*100:+.1f}%)")
            print(f"CVR:  {base_cvr*100:.2f}% -> {spike_cvr*100:.2f}% "
                  f"({(spike_cvr/base_cvr-1)*100:+.1f}%)")
            d_cpa = math.log(spike_cpa / base_cpa)
            d_cpc = math.log(spike_cpc / base_cpc)
            d_cvr = -math.log(spike_cvr / base_cvr)
            if d_cpa:
                print(f"Decomposition of the CPA change: CPC side {d_cpc/d_cpa*100:.0f}%, "
                      f"CVR side {d_cvr/d_cpa*100:.0f}% (log attribution)")

    # Mix-shift test. Counterfactual: each segment keeps its SPIKE-window CPA, but the
    # money is split as in the baseline. Conversions are what add up, not CPAs, so
    # expected conversions_i = base_cost_i * spike_conv_i / spike_cost_i and the blended
    # CPA is total baseline spend / sum of those conversions. A paid segment with zero
    # spike conversions contributes zero expected conversions; it is NOT dropped.
    exp_conv, unidentified = 0.0, []
    for s in segs:
        if s["base_cost"] <= 0:
            continue
        if s["spike_cost"] <= 0:
            unidentified.append(s["name"])  # spike CPA of this segment is unobserved
            continue
        exp_conv += s["base_cost"] * s["spike_conv"] / s["spike_cost"]
    print()
    if unidentified:
        print("Mix-shift test: needs_data. Segment(s) with baseline spend but no spike-window spend "
              f"have no observable spike CPA: {', '.join(map(str, unidentified))}.")
    elif exp_conv <= 0:
        print("Mix-shift test: at baseline spend weights the spike-window segment CPAs produce zero "
              "conversions, so the counterfactual CPA is undefined (not zero, not infinite). "
              "The segments themselves deteriorated.")
    else:
        mix_cpa = B["base_cost"] / exp_conv
        print(f"Mix-shift test: spike-window segment CPAs at baseline spend weights = {mix_cpa:,.2f}")
        print(f"  within-segment effect (base -> counterfactual): {mix_cpa - base_cpa:+,.2f}")
        print(f"  mix effect (counterfactual -> spike):           {spike_cpa - mix_cpa:+,.2f}")
        if abs(spike_cpa - base_cpa) <= 1e-9 * max(1.0, abs(base_cpa)):
            print("-> blended CPA did not move; nothing to attribute.")
        elif abs(mix_cpa - base_cpa) < abs(spike_cpa - base_cpa) * 0.3:
            print("-> counterfactual CPA is close to baseline: the spike is mostly MIX "
                  "(money moved to worse segments), not deterioration inside segments.")
        else:
            print("-> counterfactual CPA still differs from baseline: segments themselves changed; "
                  "mix explains only part of the move.")

    print("\n| Segment | Base CPA | Spike CPA | Spend share (base->spike) | Contribution |")
    print("|---|---:|---:|---|---|")
    for s in sorted(segs, key=lambda s: -s["spike_cost"]):
        bc = s["base_cost"] / s["base_conv"] if s["base_conv"] else None
        sc = s["spike_cost"] / s["spike_conv"] if s["spike_conv"] else None
        wsb = s["base_cost"] / B["base_cost"] * 100 if B["base_cost"] else 0
        wss = s["spike_cost"] / B["spike_cost"] * 100 if B["spike_cost"] else 0
        note = ""
        if s["spike_cost"] <= 0 and s["base_cost"] > 0:
            note = "no spend in spike window - spike CPA unobserved"
        elif sc is None:
            note = "zero spike conv - check window/tracking before judging"
        elif bc and sc > bc * 1.2 and wss > wsb + 5:
            note = "worse AND absorbing more spend - primary contributor"
        elif bc and sc > bc * 1.2:
            note = "deteriorated in place"
        elif wss > wsb + 5:
            note = "mix: spend share grew"
        bc_s = f"{bc:,.2f}" if bc is not None else "-"
        sc_s = f"{sc:,.2f}" if sc is not None else "-"
        print(f"| {s['name']} | {bc_s} | {sc_s} | {wsb:.0f}% -> {wss:.0f}% | {note} |")
    print("\nDo not force causes to sum to 100%: name the residual. Cause "
          "attribution beyond arithmetic stays with the skill.")

if __name__ == "__main__":
    main()
