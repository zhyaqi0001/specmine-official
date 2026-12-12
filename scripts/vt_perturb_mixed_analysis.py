"""Analyse the mixed-batch repeat and compare it with the single-condition-batch pilot.

Usage: python3 -I scripts/vt_perturb_mixed_analysis.py

Drops are counted against the same-run base score of the same seed, only where that
base score is 2 (rises where it is 1). Scores are normalised to strings.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIX = ROOT / "reports" / "vt_perturbation_mixed"
ITEMS = ["V1", "V2", "T1", "T2"]
CONDS = ["T1s", "T2", "C", "C2"]
TARGET = {"T1s": "T1", "T2": "T2"}

spec = importlib.util.spec_from_file_location("pa", ROOT / "scripts" / "vt_perturb_analysis.py")
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


def load_mixed():
    man = json.loads((MIX / "manifest.json").read_text(encoding="utf-8"))
    S, problems = {}, []
    for r in (0, 1):
        for b in range(5):
            d = json.loads((MIX / "claude" / f"run{r}_batch{b}.json").read_text(encoding="utf-8"))["documents"]
            want = set(man["layout"][f"run{r}_batch{b}"])
            if set(d) != want:
                problems.append(f"run{r}_batch{b}: missing {len(want - set(d))}, extra {len(set(d) - want)}")
            for i, rec in d.items():
                row = {}
                for k in ITEMS:
                    x = rec.get(k) or {}
                    s = str(x.get("score"))
                    if s not in ("0", "1", "2", "U", "NA") or not str(x.get("reason", "")).strip():
                        problems.append(f"run{r}_batch{b} {i} {k}: invalid")
                    row[k] = s
                m = man["ids"][i]
                S[(r, m["condition"], m["seed"])] = row
    return man, S, problems


def table(S, seeds, conds):
    out = {}
    for c in conds:
        out[c] = {k: pa.cell(S, seeds, c, k) for k in ITEMS}
    return out


def show(title, tb):
    print(f"\n{title}")
    print("cond | " + " | ".join(f"{k}: drop(b=2) rise(b=1)" for k in ITEMS))
    for c, res in tb.items():
        cells = []
        for k in ITEMS:
            r = res[k]
            mark = "*" if TARGET.get(c) == k else " "
            cells.append(f"{mark}{r['drop']:>2}/{r['n_base2']:<2}  {r['rise']}/{r['n_base1']:<2}")
        print(f"{c:<4} | " + " | ".join(cells))


def main():
    man, S, problems = load_mixed()
    seeds = man["seeds"]
    print("validation problems:", problems or "none", "| cells:", len(S))
    pm, PS, pprob, _ = pa.load()
    mixed = table(S, seeds, CONDS)
    pilot = table(PS, seeds, CONDS)
    show("MIXED batches (each batch holds all five conditions)", mixed)
    show("Single-condition batches (earlier pilot, same text)", pilot)
    # identical text, different batch composition
    chg = {k: sum(S[(r, "base", s)][k] != PS[(r, "base", s)][k] for r in (0, 1) for s in seeds) for k in ITEMS}
    base_runs = {k: sum(S[(0, "base", s)][k] != S[(1, "base", s)][k] for s in seeds) for k in ITEMS}
    print("\nIdentical base text, mixed vs single-condition batch: label changes (of 20 per item):", chg)
    print("Base run0 vs run1 within mixed layout (of 10 per item):", base_runs)
    for cond in ["base"] + CONDS:
        c = {k: sum(S[(r, cond, s)][k] != PS[(r, cond, s)][k] for r in (0, 1) for s in seeds) for k in ITEMS}
        print(f"  {cond:<4} same text, mixed vs pilot batch: label changes {c}")
    dist = {k: {v: sum(S[(r, "base", s)][k] == v for r in (0, 1) for s in seeds) for v in ("2", "1", "0", "U", "NA")} for k in ITEMS}
    print("mixed base score counts:", dist)
    (MIX / "summary.json").write_text(json.dumps(
        {"problems": problems, "mixed": mixed, "pilot_same_conditions": pilot,
         "base_label_changes_mixed_vs_pilot": chg, "base_run_to_run_mixed": base_runs}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
