"""Build the mixed-batch repeat of the perturbation pilot (removes the condition/batch confound).

Usage: python3 -I scripts/vt_perturb_mixed_build.py

Conditions: base, T1s, T2, C, C2 (variants reused from reports/vt_perturbation_pilot/variants).
Each run has 5 batches of 10 documents: every batch holds each condition for two seeds and
every seed once. Seed s with condition c goes to batch (s + k_c) mod 5, with k_c = c in
run 0 and 2c in run 1, so a seed's five versions fall in five different batches and the
layout differs between runs. Documents inside a batch are ordered by an opaque hash.
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PILOT = ROOT / "reports" / "vt_perturbation_pilot"
OUT = ROOT / "reports" / "vt_perturbation_mixed"
CONDS = ["base", "T1s", "T2", "C", "C2"]


def main():
    man = json.loads((PILOT / "manifest.json").read_text(encoding="utf-8"))
    seeds = man["seeds"]
    sample = {d["id"].split(":")[1]: d for d in json.loads(
        (ROOT / "reports" / "vt_repeatability_spec_sample400.json").read_text(encoding="utf-8"))["documents"]}
    header = (PILOT / "input" / "prompt_batch0.txt").read_text(encoding="utf-8").split("DOCUMENTS:\n\n")[0] + "DOCUMENTS:\n\n"
    (OUT / "input").mkdir(parents=True, exist_ok=True)
    ids, layout = {}, {}
    for r in (0, 1):
        batches = {b: [] for b in range(5)}
        for si, seed in enumerate(seeds):
            for ci, cond in enumerate(CONDS):
                b = (si + (ci if r == 0 else 2 * ci)) % 5
                text = (PILOT / "variants" / f"{seed}__{cond}.md").read_text(encoding="utf-8")
                doc_id = "mixed:" + hashlib.sha256(f"{seed}|{cond}|mixed".encode()).hexdigest()[:16]
                ids[doc_id] = {"seed": seed, "condition": cond}
                batches[b].append((doc_id, seed, text))
        for b, docs in batches.items():
            assert len(docs) == 10 and len({d[1] for d in docs}) == 10, (r, b)
            docs.sort(key=lambda d: hashlib.sha256(f"{r}|{d[0]}".encode()).hexdigest())
            recs = []
            for doc_id, seed, text in docs:
                numbered = "\n".join(f"{i}: {l}" for i, l in enumerate(text.split("\n"), 1))
                recs.append(json.dumps({"id": doc_id, "repo": sample[seed]["repo"],
                                        "path": sample[seed]["path"], "numbered_text": numbered},
                                       ensure_ascii=False))
            (OUT / "input" / f"prompt_run{r}_batch{b}.txt").write_text(
                header + "\n".join(recs) + "\n", encoding="utf-8")
            layout[f"run{r}_batch{b}"] = [d[0] for d in docs]
    (OUT / "manifest.json").write_text(json.dumps(
        {"seeds": seeds, "conditions": CONDS, "ids": ids, "layout": layout}, indent=1), encoding="utf-8")
    print("docs", len(ids), "batch files", len(layout))


if __name__ == "__main__":
    main()
