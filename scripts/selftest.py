#!/usr/bin/env python3
"""Regression tests for anomaly_scan.py and spike_decompose.py.

Runs both scripts as the user would (command line, CSV in, text out) on small
deterministic CSVs and checks the numbers and the refusals:

  anomaly_scan.py      constant baseline is not "normal variance" when the day
                       changes; a blank conversions cell is not zero; columns the
                       export does not have are not scanned.
  spike_decompose.py   a pure mix shift reproduces the baseline CPA at the
                       baseline spend mix; a paid segment with zero conversions
                       is kept; an unobserved spike CPA is needs_data.

Usage: python3 selftest.py        Exit 0 when every check passes, 1 otherwise.
"""
import os
import subprocess
import sys
import tempfile
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []


def run(script, path):
    proc = subprocess.run([sys.executable, os.path.join(HERE, script), path],
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout


def check(name, condition, detail=""):
    print(("  ok   " if condition else "  FAIL ") + name + ("" if condition else "  " + detail))
    if not condition:
        FAILURES.append(name)


def write(path, text):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)


def daily_csv(path, header, rows):
    start = date(2026, 9, 1)
    lines = [header]
    for i, row in enumerate(rows):
        lines.append(f"{start + timedelta(days=i)},A,{row}")
    write(path, "\n".join(lines) + "\n")


def test_anomaly(tmp):
    print("anomaly_scan.py")
    p = os.path.join(tmp, "const_changed.csv")
    daily_csv(p, "Date,Campaign,Cost", ["100"] * 28 + ["1000"])
    rc, out = run("anomaly_scan.py", p)
    check("constant baseline then 1000 is flagged, not 'normal variance'",
          rc == 0 and "undefined (SD 0)" in out and "within normal variance" not in out, out)
    check("no finite Z is printed for the zero-SD change", "+0.0" not in out and "inf" not in out.lower(), out)
    check("clicks and conversions are not scanned when the columns are absent",
          "| clicks |" not in out and "| conversions |" not in out and "| CPA |" not in out, out)

    p = os.path.join(tmp, "const_same.csv")
    daily_csv(p, "Date,Campaign,Cost", ["100"] * 29)
    rc, out = run("anomaly_scan.py", p)
    check("constant baseline and an unchanged day stays unremarkable",
          "unchanged from a constant baseline" in out, out)

    p = os.path.join(tmp, "blank_conv.csv")
    rows = [f"{100 + (i % 5) * 3},{50 + i % 4},{6 + i % 3}" for i in range(28)] + ["102,52,"]
    daily_csv(p, "Date,Campaign,Cost,Clicks,Conversions", rows)
    rc, out = run("anomaly_scan.py", p)
    check("blank conversions on the anomaly day is reported as missing",
          "missing in the anomaly window" in out, out)
    check("blank conversions are not turned into a significant drop",
          "| significant |" not in out, out)

    p = os.path.join(tmp, "zero_conv.csv")
    rows = [f"{100 + (i % 5) * 3},{50 + i % 4},{6 + i % 3}" for i in range(28)] + ["102,52,0"]
    daily_csv(p, "Date,Campaign,Cost,Clicks,Conversions", rows)
    rc, out = run("anomaly_scan.py", p)
    check("an explicit 0 conversions is still read as zero and flagged",
          "| conversions |" in out and "| significant |" in out, out)


def test_spike(tmp):
    print("spike_decompose.py")
    head = "segment,base_cost,base_clicks,base_conv,spike_cost,spike_clicks,spike_conv\n"

    p = os.path.join(tmp, "mix.csv")
    write(p, head + "A,100,1000,10,20,200,2\nB,100,500,2,180,900,3.6\n")
    rc, out = run("spike_decompose.py", p)
    check("pure mix shift: baseline blended CPA 16.67", "Blended CPA: 16.67 -> 35.71" in out, out)
    check("pure mix shift: counterfactual at baseline mix is 16.67, not a mean of CPAs (30.00)",
          "= 16.67" in out and "30.00" not in out, out)
    check("pure mix shift is labelled MIX", "mostly MIX" in out, out)

    p = os.path.join(tmp, "zero_conv_segment.csv")
    write(p, head + "A,100,1000,10,100,1000,10\nB,100,500,5,100,500,0\n")
    rc, out = run("spike_decompose.py", p)
    check("paid segment with zero spike conversions is kept: counterfactual 20.00",
          "= 20.00" in out, out)
    check("zero-conversion segment is not read as mix", "mostly MIX" not in out, out)

    p = os.path.join(tmp, "undefined.csv")
    write(p, head + "A,100,1000,10,100,1000,10\nB,100,500,5,0,0,0\n")
    rc, out = run("spike_decompose.py", p)
    check("baseline spend with no spike spend: mix test is needs_data",
          "Mix-shift test: needs_data" in out and "= " not in out.split("Mix-shift test")[1].split("\n")[0], out)

    p = os.path.join(tmp, "blank.csv")
    write(p, head + "A,100,1000,10,100,1000,10\nB,100,500,,100,500,5\n")
    rc, out = run("spike_decompose.py", p)
    check("blank conversion cell is needs_data, not zero", "needs_data" in out and "base_conv" in out, out)

    p = os.path.join(tmp, "no_clicks.csv")
    write(p, head + "A,100,,10,20,,2\nB,100,,2,180,,3.6\n")
    rc, out = run("spike_decompose.py", p)
    check("missing clicks drop the CPC/CVR split but keep the mix test",
          "no CPC/CVR split" in out and "= 16.67" in out, out)

    # Google Ads ends a download with "Total: Campaigns"; it is not a segment.
    rows = "A,100,1000,10,100,1000,10\nB,100,500,5,100,500,5\n"
    write(p, head + rows)
    without = run("spike_decompose.py", p)
    write(p, head + rows + "Total: Campaigns,200,1500,15,200,1500,15\n")
    check("a totals row changes nothing in the output", run("spike_decompose.py", p) == without, out)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        test_anomaly(tmp)
        test_spike(tmp)
    if FAILURES:
        print(f"\n{len(FAILURES)} check(s) failed: {', '.join(FAILURES)}")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
