"""Validate and analyse the third mixed-batch set and pool it with the first two (30 seeds).

Usage: python3 -I scripts/vt_perturb_set3_analysis.py

Drops are counted against the same-run base score of the same seed, only where that base is 2
(rises where it is 1). Scores are normalised to strings. Writes
reports/vt_perturbation_mixed3/summary.json.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
SETS = {"set1": "vt_perturbation_mixed", "set2": "vt_perturbation_mixed2", "set3": "vt_perturbation_mixed3"}
ITEMS = ["V1", "V2", "T1", "T2"]
TARGET = {"T1": "T1", "T1s": "T1", "T2": "T2"}

spec = importlib.util.spec_from_file_location("pa", ROOT / "scripts" / "vt_perturb_analysis.py")
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


def load(name):
    d = REPORTS / SETS[name]
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
    S, problems, missing = {}, [], []
    for key, want in man["layout"].items():
        doc = json.loads((d / "claude" / f"{key}.json").read_text(encoding="utf-8"))["documents"]
        r = int(key[3])
        for i in want:
            if i not in doc:
                missing.append((key, man["ids"][i]["seed"][:6], man["ids"][i]["condition"]))
        for i, rec in doc.items():
            row = {}
            for k in ITEMS:
                x = rec.get(k) or {}
                s = str(x.get("score"))
                if s not in ("0", "1", "2", "U", "NA") or not str(x.get("reason", "")).strip():
                    problems.append(f"{key} {i} {k}: invalid")
                row[k] = s
            S[(r, man["ids"][i]["condition"], man["ids"][i]["seed"])] = row
    return man, S, problems, missing


def show(title, S, seeds, conds):
    print(f"\n{title}  (seeds={len(seeds)})")
    print("cond | " + " | ".join(f"{k}: drop(b=2) rise(b=1)" for k in ITEMS))
    out = {}
    for c in conds:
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
    data, summary, bad = {}, {}, False
    for name in SETS:
        man, S, problems, missing = load(name)
        print(f"{name}: cells={len(S)} problems={problems or 'none'} missing={missing or 'none'}")
        bad |= bool(problems or missing)
        data[name] = (man, S)
    if bad:
        return
    man3, S3 = data["set3"]
    summary["set3"] = show("set3 alone", S3, man3["seeds"], ["T1", "T1s", "T2", "C", "C2"])
    b = {k: sum(S3[(0, 'base', s)][k] != S3[(1, 'base', s)][k] for s in man3["seeds"]) for k in ITEMS}
    print("set3 base run0 vs run1 label changes (of 10 seeds):", b)
    print("set3 base score counts:", {k: {v: sum(S3[(r, 'base', s)][k] == v for r in (0, 1) for s in man3["seeds"]) for v in ("2", "1", "0", "U", "NA") if any(S3[(r, 'base', s)][k] == v for r in (0, 1) for s in man3["seeds"])} for k in ITEMS})
    pooledS, pooledSeeds = {}, []
    for name in SETS:
        man, S = data[name]
        pooledS.update(S)
        pooledSeeds += man["seeds"]
    summary["pooled_30"] = show("POOLED T1s/T2/C/C2", pooledS, pooledSeeds, ["T1s", "T2", "C", "C2"])
    for c in ("T1", "T1s", "T2"):
        t = TARGET[c]
        per = {s[:6]: "".join("D" if S3[(r, "base", s)][t] == "2" and S3[(r, c, s)][t] in ("0", "1") else
                              ("." if S3[(r, "base", s)][t] == "2" else "-") for r in (0, 1)) for s in man3["seeds"]}
        print(f"\nset3 {c} on {t} per seed (D=dropped, .=no drop, -=base not 2):", per)
    (REPORTS / SETS["set3"] / "summary.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
