#!/usr/bin/env python3
"""Anomaly scanner for anomaly-detection-google-ads.

Reads a daily per-campaign (or account-level) CSV, computes trailing and
same-weekday baselines, z-scores per metric, and the severity tiers from the
skill's Decision rules: within normal variance / investigate / significant.
Enforces the volume guards (no daily z-score for ratio metrics below ~5
conversions/day; no z-score at all without enough baseline points).

Usage:
  python3 anomaly_scan.py daily.csv --anomaly-days 1
  python3 anomaly_scan.py daily.csv --anomaly-days 3 --baseline-days 28 --no-weekday

Exit codes: 0 ok, 2 could not read input.
"""
import argparse, csv, math, re, sys
from datetime import datetime
from collections import defaultdict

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

def parse_date(s):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(str(s).strip()[:10], fmt)
        except ValueError:
            continue
    return None

def pick(header, cands):
    for h in header:
        if any(c in h.strip().lower() for c in cands):
            return h
    return None

def stats(vals):
    n = len(vals)
    if n < 2:
        return None, None
    m = sum(vals) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in vals) / (n - 1))
    return m, sd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csvfile")
    ap.add_argument("--anomaly-days", type=int, default=1)
    ap.add_argument("--baseline-days", type=int, default=28)
    ap.add_argument("--no-weekday", action="store_true")
    ap.add_argument("--min-baseline-points", type=int, default=3)
    a = ap.parse_args()

    try:
        with open(a.csvfile, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    except OSError as e:
        print(f"READ FAILED (not the same as a quiet account): {e}", file=sys.stderr)
        sys.exit(2)
    if not rows:
        print("CSV read fine but has zero rows - a finding about the export, not the account.")
        return

    header = list(rows[0].keys())
    c_date = pick(header, ["date", "day"])
    c_camp = pick(header, ["campaign"])
    c_cost = pick(header, ["cost", "spend"])
    c_clicks = pick(header, ["clicks"])
    c_conv = pick(header, ["conversions", "conv"])
    if not c_date or not c_cost:
        sys.exit(f"no date/cost columns found. Header: {header}")

    daily = defaultdict(lambda: defaultdict(dict))  # campaign -> date -> metrics
    for r in rows:
        if is_total_row(r, c_camp):
            continue
        d = parse_date(r[c_date])
        if not d:
            continue
        camp = r.get(c_camp, "ACCOUNT") if c_camp else "ACCOUNT"
        day = daily[camp].setdefault(d.date(), {})
        for key, col in (("cost", c_cost), ("clicks", c_clicks), ("conversions", c_conv)):
            if col:
                v = num(r.get(col), whole=key == "clicks")
                prev = day.get(key, 0.0)
                # any blank/unparseable row makes that day's metric unknown
                day[key] = None if (v is None or prev is None) else prev + v

    for camp, days_map in sorted(daily.items(), key=lambda kv: -sum(d.get("cost") or 0 for d in kv[1].values())):
        days = sorted(days_map)
        if len(days) < a.anomaly_days + 7:
            print(f"\n== {camp}: only {len(days)} days - needs_data")
            continue
        anom = days[-a.anomaly_days:]
        base = [d for d in days[:-a.anomaly_days]
                if (days[-1] - d).days <= a.baseline_days + a.anomaly_days]
        label = f"all days ({len(base)})"
        if not a.no_weekday and a.anomaly_days == 1:
            wd = [d for d in base if d.weekday() == anom[0].weekday()]
            if len(wd) >= a.min_baseline_points:
                base, label = wd, f"same-weekday ({len(wd)})"
        anom_conv = sum(v for v in (days_map[d].get("conversions") for d in anom) if v is not None)
        print(f"\n== {camp} | baseline: {label} | anomaly: {anom[0]}..{anom[-1]}")
        print("| Metric | Base mean | SD | Anomaly | Z | Verdict |")
        print("|---|---:|---:|---:|---:|---|")
        # Only metrics whose columns exist in the export are scanned.
        metrics = ["cost"]
        if c_clicks:
            metrics.append("clicks")
        if c_conv:
            metrics += ["conversions", "CPA"]
        for m in metrics:
            def val(d):
                day = days_map[d]
                if m == "CPA":
                    cost, conv = day.get("cost"), day.get("conversions")
                    return cost / conv if (cost is not None and conv) else None
                return day.get(m)
            need = ("cost", "conversions") if m == "CPA" else (m,)
            if any(days_map[d].get(k) is None for d in anom for k in need):
                print(f"| {m} | - | - | - | - | missing in the anomaly window - not read as zero; fix the export |")
                continue
            if m == "CPA" and anom_conv < 5 * a.anomaly_days:
                print("| CPA | - | - | - | - | daily unreadable below ~5 conv/day; judge weekly [heuristic] |")
                continue
            bvals = [v for v in (val(d) for d in base) if v is not None]
            avals = [v for v in (val(d) for d in anom) if v is not None]
            mean, sd = stats(bvals)
            if mean is None or not avals or len(bvals) < a.min_baseline_points:
                print(f"| {m} | - | - | - | - | insufficient baseline |")
                continue
            av = sum(avals) / len(avals)
            tol = 1e-9 * max(1.0, abs(mean))
            if sd <= tol:
                # Constant baseline: Z is undefined (division by zero), not 0.
                if abs(av - mean) <= tol:
                    print(f"| {m} | {mean:,.2f} | {sd:,.2f} | {av:,.2f} | 0.0 | unchanged from a constant baseline - monitor |")
                else:
                    delta = f"{(av / mean - 1) * 100:+,.0f}%" if mean else "baseline was 0"
                    print(f"| {m} | {mean:,.2f} | {sd:,.2f} | {av:,.2f} | undefined (SD 0) | "
                          f"changed from a constant baseline ({delta}) - at least investigate; "
                          f"judge by size of change and the change log, not by Z |")
                continue
            z = (av - mean) / sd
            if abs(z) < 2:
                verdict = "within normal variance - monitor"
            elif abs(z) < 3:
                verdict = "investigate"
            else:
                verdict = "significant"
            print(f"| {m} | {mean:,.2f} | {sd:,.2f} | {av:,.2f} | {z:+.1f} | {verdict} |")
    print("\nA logged tracking/site/upgrade change in the window is 'significant' "
          "regardless of Z. The change-log check and attribution stay with the skill.")

if __name__ == "__main__":
    main()
