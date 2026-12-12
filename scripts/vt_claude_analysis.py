"""Merge, validate and compare the Claude V/T runs on the 400-file sample.

Usage: python3 -I scripts/vt_claude_analysis.py

Reads reports/vt_repeatability_spec400_{input,claude,gpt61}; writes
run0.json, run1.json, score_comparison.csv and agreement_summary.json in the
Claude folder. Agreement reuses weighted_kappa/summarize from
scripts/vt_repeatability.py so the statistics match the GPT analysis.
"""
import csv
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
INPUT = REPORTS / "vt_repeatability_spec400_input"
CLAUDE = REPORTS / "vt_repeatability_spec400_claude"
GPT = REPORTS / "vt_repeatability_spec400_gpt61"
ITEMS = ["V1", "V2", "T1", "T2"]
SCORES = {"0", "1", "2", "U", "NA"}

spec = importlib.util.spec_from_file_location(
    "vt_repeatability", ROOT / "scripts" / "vt_repeatability.py")
vt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vt)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def merge(folder, run, batches):
    merged, problems = {}, []
    for b, ids in enumerate(batches):
        docs = read(folder / f"run{run}_batch{b}.json")["documents"]
        if set(docs) != set(ids):
            problems.append(f"run{run}_batch{b}: ID mismatch")
        merged.update(docs)
    return merged, problems


def check(merged, ids, label):
    problems = []
    if set(merged) != set(ids) or len(merged) != 400:
        problems.append(f"{label}: {len(merged)} IDs, expected 400")
    for i, rec in merged.items():
        if set(rec) != set(ITEMS):
            problems.append(f"{label} {i}: items {sorted(rec)}")
        for k in ITEMS:
            x = rec.get(k, {})
            if x.get("score") not in SCORES:
                problems.append(f"{label} {i} {k}: bad score {x.get('score')!r}")
            if not str(x.get("reason", "")).strip():
                problems.append(f"{label} {i} {k}: empty reason")
    return problems


def numbered_lines(batch):
    out = {}
    for line in (INPUT / f"prompt_batch{batch}.txt").read_text(
            encoding="utf-8").splitlines():
        if line.startswith('{"id"'):
            rec = json.loads(line)
            rows = {}
            for row in rec["numbered_text"].split("\n"):
                m = re.match(r"^(\d+): ?(.*)$", row)
                if m:
                    rows[int(m.group(1))] = m.group(2)
            out[rec["id"]] = rows
    return out


def evidence_audit(folder, run, batches):
    """Descriptive only: how often an excerpt is a verbatim substring of its line."""
    total = bad_line = verbatim = missing_field = 0
    norm = lambda s: re.sub(r"\s+", " ", s.replace("`", "")).strip()
    for b in range(len(batches)):
        lines = numbered_lines(b)
        for i, rec in read(folder / f"run{run}_batch{b}.json")["documents"].items():
            for k in ITEMS:
                ev = rec[k].get("evidence")
                if ev is None:
                    missing_field += 1
                    continue
                for e in ev:
                    total += 1
                    m = re.match(r"^\s*L(\d+)(?:\s*[-–]\s*L?(\d+))?\s*:\s*(.*)$", e, re.S)
                    if not m or int(m.group(1)) not in lines.get(i, {}):
                        bad_line += 1
                        continue
                    lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
                    src = norm(" ".join(lines[i].get(n, "") for n in range(lo, hi + 1)))
                    parts = [p for p in re.split(r"\.{3}|…", m.group(3)) if norm(p)]
                    verbatim += all(norm(p).strip("\"'") in src for p in parts)
    return {"evidence_entries": total, "invalid_line_citation": bad_line,
            "verbatim_in_cited_line": verbatim,
            "items_without_evidence_field": missing_field}


def rows_for(a, b, docs):
    return [(it, d["tool"], a[d["id"]][it]["score"], b[d["id"]][it]["score"])
            for d in docs for it in ITEMS]


def main():
    exp = read(INPUT / "experiment.json")
    batches = exp["batches"]
    sample = read(REPORTS / "vt_repeatability_spec_sample400.json")
    docs = sample["documents"]
    ids = [d["id"] for d in docs]
    runs = {"claude0": merge(CLAUDE, 0, batches), "claude1": merge(CLAUDE, 1, batches),
            "gpt0": merge(GPT, 0, batches), "gpt1": merge(GPT, 1, batches)}
    problems = []
    for name, (merged, p) in runs.items():
        problems += p + check(merged, ids, name)
    for r in (0, 1):
        (CLAUDE / f"run{r}.json").write_text(
            json.dumps({"documents": runs[f"claude{r}"][0]}, ensure_ascii=False,
                       indent=1) + "\n", encoding="utf-8")
    print("validation problems:", problems or "none")
    for name, (m, _) in runs.items():
        print(name, "IDs", len(m), "items", sum(len(v) for v in m.values()))
    data = {n: m for n, (m, _) in runs.items()}

    comparisons = {
        "Claude run0 vs Claude run1 (repeatability)": ("claude0", "claude1"),
        "GPT run0 vs GPT run1 (repeatability, existing)": ("gpt0", "gpt1"),
        "Claude run0 vs GPT run0": ("claude0", "gpt0"),
        "Claude run1 vs GPT run1": ("claude1", "gpt1"),
        "Claude run0 vs GPT run1": ("claude0", "gpt1"),
        "Claude run1 vs GPT run0": ("claude1", "gpt0"),
    }
    summaries, by_tool = {}, {}
    for label, (a, b) in comparisons.items():
        rows = rows_for(data[a], data[b], docs)
        summaries[label] = vt.summarize(a, b, rows)["by_item"]
        for tool in ("openspec", "speckit"):
            by_tool[f"{label} | {tool}"] = vt.summarize(
                a, b, [r for r in rows if r[1] == tool])["by_item"]["ALL"]

    dist = {n: {it: dict(Counter(data[n][i][it]["score"] for i in ids))
                for it in ITEMS} for n in data}
    audit = {f"claude_run{r}": evidence_audit(CLAUDE, r, batches) for r in (0, 1)}
    out = {"validation_problems": problems, "summaries": summaries,
           "by_tool": by_tool, "score_distribution": dist,
           "claude_evidence_audit": audit,
           "n_by_tool": dict(Counter(d["tool"] for d in docs))}
    (CLAUDE / "agreement_summary.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8")
    with (CLAUDE / "score_comparison.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "tool", "item", "claude_run0", "claude_run1", "gpt_run0", "gpt_run1"])
        for d in docs:
            for it in ITEMS:
                w.writerow([d["id"], d["tool"], it] +
                           [data[n][d["id"]][it]["score"] for n in ("claude0", "claude1", "gpt0", "gpt1")])
    for label, by in summaries.items():
        print(label)
        for it, m in by.items():
            k = "n/a" if m["weighted_kappa"] is None else f"{m['weighted_kappa']:.3f}"
            print(f"  {it:>3}: exact {m['exact']:.4f} kappa_w {k} numeric {m['numeric_pairs']}/{m['pairs']}"
                  f" nonnum_disagree {m['non_numeric_disagree']}")
    for k, m in by_tool.items():
        print(k, f"exact {m['exact']:.4f} kappa {m['weighted_kappa']:.3f} n={m['numeric_pairs']}/{m['pairs']}")
    print(json.dumps(dist, indent=1))
    print(json.dumps(audit, indent=1))


if __name__ == "__main__":
    main()
