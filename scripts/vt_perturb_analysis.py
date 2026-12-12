"""Analyse the perturbation pilot (Claude, 2 runs per condition, 10 seeds).

Usage: python3 -I scripts/vt_perturb_analysis.py

Validates completeness (scores are normalised to strings: one rater file wrote
numeric scores), then compares each condition with the base documents scored in
the same run. Drops are counted only where the same-run base score is 2 (rises
where it is 1), so ceiling and floor effects are not counted as "no change".
Writes summary.json next to the manifest.
"""
import json
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent / "reports" / "vt_perturbation_pilot"
ITEMS = ["V1", "V2", "T1", "T2"]
NUM = {"0": 0, "1": 1, "2": 2}
TARGET = {"V1": "V1", "V1l": "V1", "V2": "V2", "V2l": "V2", "T1": "T1", "T1s": "T1",
          "T2": "T2", "T2l": "T2"}
ORDER = ["V1", "V1l", "V2", "V2l", "T1", "T1s", "T2", "T2l", "C", "C2"]


def load():
    m = json.loads((PILOT / "manifest.json").read_text(encoding="utf-8"))
    scores, problems, numeric_typed = {}, [], 0
    for r in (0, 1):
        for b, cond in enumerate(m["conditions"]):
            d = json.loads((PILOT / "claude" / f"run{r}_batch{b}.json").read_text(encoding="utf-8"))["documents"]
            if set(d) != set(m["batches"][b]):
                problems.append(f"run{r} {cond}: ID mismatch")
            for i, rec in d.items():
                row = {}
                for k in ITEMS:
                    x = rec.get(k) or {}
                    s = x.get("score")
                    numeric_typed += not isinstance(s, str)
                    s = str(s)
                    if s not in ("0", "1", "2", "U", "NA") or not str(x.get("reason", "")).strip():
                        problems.append(f"run{r} {cond} {i} {k}: invalid")
                    row[k] = s
                scores[(r, cond, m["ids"][i]["seed"])] = row
    return m, scores, problems, numeric_typed


def cell(S, seeds, cond, item):
    """Counts of drops (base==2), rises (base==1) and others for one condition and item."""
    n2 = n1 = drop = rise = other = 0
    for r in (0, 1):
        for s in seeds:
            b, v = S[(r, "base", s)][item], S[(r, cond, s)][item]
            if b == "2":
                n2 += 1
                drop += v in ("0", "1")
                other += v in ("U", "NA")
            elif b == "1":
                n1 += 1
                rise += v == "2"
    return {"drop": drop, "n_base2": n2, "rise": rise, "n_base1": n1, "to_U_NA": other}


def main():
    m, S, problems, numeric_typed = load()
    seeds = m["seeds"]
    print("validation problems:", problems or "none", "| cells:", len(S),
          "| scores stored as numbers (normalised):", numeric_typed)
    base_changes = {k: sum(S[(0, "base", s)][k] != S[(1, "base", s)][k] for s in seeds) for k in ITEMS}
    print("base run0 vs run1 label changes (of 10 seeds):", base_changes)
    out = {}
    hdr = "cond   | " + " | ".join(f"{k} drop(b=2)  rise(b=1)" for k in ITEMS)
    print("\n" + hdr)
    for c in ORDER:
        res = {k: cell(S, seeds, c, k) for k in ITEMS}
        out[c] = res
        cells = []
        for k in ITEMS:
            r = res[k]
            mark = "*" if TARGET.get(c) == k else " "
            cells.append(f"{mark}{r['drop']:>2}/{r['n_base2']:<2}      {r['rise']}/{r['n_base1']:<2}   ")
        print(f"{c:<6} | " + " | ".join(f"  {x}   " for x in cells))
    print("(* = targeted item; drops = score below same-run base, counted only where base was 2)")
    print("\nTarget-item score per seed (base run0 run1 -> variant run0 run1):")
    for c in ["V1", "V1l", "V2", "V2l", "T1", "T1s", "T2", "T2l"]:
        t = TARGET[c]
        print(f"  {c:<3}: " + " ".join(
            f"{s[:4]}:{S[(0,'base',s)][t]}{S[(1,'base',s)][t]}>{S[(0,c,s)][t]}{S[(1,c,s)][t]}" for s in seeds))
    (PILOT / "summary.json").write_text(json.dumps(
        {"base_run_to_run_changes": base_changes, "by_condition": out, "problems": problems,
         "scores_stored_as_numbers": numeric_typed}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
