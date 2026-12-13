"""Validate and analyse the mixed-batch repeat of the V-side and half-strength edits (seeds 1-10).

Usage: python3 -I scripts/vt_perturb_set4_analysis.py

Compares, for each condition, drops against the same-run base (only where base is 2) in the mixed
batches with the earlier single-condition batches (same texts). Writes
reports/vt_perturbation_mixed4/summary.json.
"""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "reports" / "vt_perturbation_mixed4"
ITEMS = ["V1", "V2", "T1", "T2"]
CONDS = ["V1", "V1l", "V2", "V2l", "T2l", "C"]
TARGET = {"V1": "V1", "V1l": "V1", "V2": "V2", "V2l": "V2", "T2l": "T2"}

spec = importlib.util.spec_from_file_location("pa", ROOT / "scripts" / "vt_perturb_analysis.py")
pa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pa)


def load():
    man = json.loads((D / "manifest.json").read_text(encoding="utf-8"))
    S, problems, missing = {}, [], []
    for key, want in man["layout"].items():
        f = D / "claude" / f"{key}.json"
        if not f.exists():
            missing.append((key, "FILE"))
            continue
        doc = json.loads(f.read_text(encoding="utf-8"))["documents"]
        r = int(key[3])
        for i in want:
            if i not in doc:
                missing.append((key, man["ids"][i]["seed"][:6] + ":" + man["ids"][i]["condition"]))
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


def table(S, seeds, conds):
    return {c: {k: pa.cell(S, seeds, c, k) for k in ITEMS} for c in conds}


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
    man, S, problems, missing = load()
    print("cells:", len(S), "problems:", problems or "none", "missing:", missing or "none")
    if problems or missing:
        return
    seeds = man["seeds"]
    mixed = table(S, seeds, CONDS)
    _, PS, _, _ = pa.load()
    single = table(PS, seeds, CONDS)
    show("MIXED batches (this repeat)", mixed)
    show("SINGLE-condition batches (earlier, same texts)", single)
    base_chg = {k: sum(S[(0, "base", s)][k] != S[(1, "base", s)][k] for s in seeds) for k in ITEMS}
    print("\nbase run0 vs run1 label changes (of 10 seeds):", base_chg)
    same_text = {k: sum(S[(r, "base", s)][k] != PS[(r, "base", s)][k] for r in (0, 1) for s in seeds) for k in ITEMS}
    print("identical base text, mixed vs single batch label changes (of 20):", same_text)
    dist = {k: {v: sum(S[(r, "base", s)][k] == v for r in (0, 1) for s in seeds) for v in ("2", "1", "0", "U", "NA")} for k in ITEMS}
    print("mixed base counts:", {k: {a: b for a, b in v.items() if b} for k, v in dist.items()})
    for c in ("V1", "V1l", "V2", "V2l", "T2l"):
        t = TARGET[c]
        per = {s[:6]: "".join("D" if S[(r, "base", s)][t] == "2" and S[(r, c, s)][t] in ("0", "1") else
                              ("." if S[(r, "base", s)][t] == "2" else "-") for r in (0, 1)) for s in seeds}
        print(f"{c} on {t}:", per)
    (D / "summary.json").write_text(json.dumps({"mixed": mixed, "single": single, "base_run_changes": base_chg,
                                                 "same_text_mixed_vs_single": same_text}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
