"""Validate and analyse both mixed-batch perturbation sets (10 + 10 seeds).

Usage: python3 -I scripts/vt_perturb_combined_analysis.py

Reads reports/vt_perturbation_mixed and reports/vt_perturbation_mixed2, reports per-set and
pooled drops (same-run base == 2) and rises (base == 1), and writes
reports/vt_perturbation_mixed2/summary.json.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = {"set1": ROOT / "reports" / "vt_perturbation_mixed", "set2": ROOT / "reports" / "vt_perturbation_mixed2"}
ITEMS = ["V1", "V2", "T1", "T2"]
CONDS = ["T1s", "T2", "C", "C2"]
TARGET = {"T1s": "T1", "T2": "T2"}

spec = importlib.util.spec_from_file_location("pa", ROOT / "scripts" / "vt_perturb_analysis.py")
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


def load(dirpath):
    man = json.loads((dirpath / "manifest.json").read_text(encoding="utf-8"))
    S, problems, missing = {}, [], []
    for r in (0, 1):
        for b in range(5):
            d = json.loads((dirpath / "claude" / f"run{r}_batch{b}.json").read_text(encoding="utf-8"))["documents"]
            want = man["layout"][f"run{r}_batch{b}"]
            for i in want:
                if i not in d:
                    missing.append((r, b, man["ids"][i]["seed"][:6], man["ids"][i]["condition"]))
            for i, rec in d.items():
                if i not in man["ids"]:
                    problems.append(f"run{r}_batch{b}: unknown id")
                    continue
                row = {}
                for k in ITEMS:
                    x = rec.get(k) or {}
                    s = str(x.get("score"))
                    if s not in ("0", "1", "2", "U", "NA") or not str(x.get("reason", "")).strip():
                        problems.append(f"run{r}_batch{b} {i} {k}: invalid")
                    row[k] = s
                S[(r, man["ids"][i]["condition"], man["ids"][i]["seed"])] = row
    return man, S, problems, missing


def show(title, S, seeds):
    print(f"\n{title}  (seeds={len(seeds)})")
    print("cond | " + " | ".join(f"{k}: drop(b=2) rise(b=1)" for k in ITEMS))
    out = {}
    for c in CONDS:
        res = {k: pa.cell(S, seeds, c, k) for k in ITEMS}
        out[c] = res
        cells = []
        for k in ITEMS:
            r = res[k]
            mark = "*" if TARGET.get(c) == k else " "
            cells.append(f"{mark}{r['drop']:>2}/{r['n_base2']:<2}  {r['rise']}/{r['n_base1']:<2}")
        print(f"{c:<4} | " + " | ".join(cells))
    return out


def main():
    allS, allSeeds, summary = {}, [], {}
    for name, d in SETS.items():
        man, S, problems, missing = load(d)
        print(f"{name}: cells={len(S)} problems={problems or 'none'} missing={missing or 'none'}")
        if missing or problems:
            continue
        summary[name] = show(f"{name} alone", S, man["seeds"])
        base = {k: sum(S[(0, 'base', s)][k] != S[(1, 'base', s)][k] for s in man["seeds"]) for k in ITEMS}
        print("base run0 vs run1 label changes (of", len(man["seeds"]), "seeds):", base)
        dist = {k: {v: sum(S[(r, 'base', s)][k] == v for r in (0, 1) for s in man["seeds"]) for v in ("2", "1", "0", "U", "NA")} for k in ITEMS}
        print("base score counts:", {k: {a: b for a, b in v.items() if b} for k, v in dist.items()})
        allS.update(S)
        allSeeds += man["seeds"]
    if len(summary) == 2:
        summary["pooled"] = show("POOLED", allS, allSeeds)
        # per-seed target flips for T1s and T2 (any run), to see how consistent across seeds
        for c, t in TARGET.items():
            per = {s[:6]: "".join("D" if allS[(r, "base", s)][t] == "2" and allS[(r, c, s)][t] in ("0", "1") else
                                   ("." if allS[(r, "base", s)][t] == "2" else "-") for r in (0, 1)) for s in allSeeds}
            print(f"\n{c} on {t} per seed (D=dropped, .=no drop, -=base not 2; run0 run1):")
            print("  " + "  ".join(f"{k}:{v}" for k, v in per.items()))
        (SETS["set2"] / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
