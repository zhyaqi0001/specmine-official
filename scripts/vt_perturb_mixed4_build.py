"""Repeat the V-side and half-strength perturbations of the first 10 seeds in mixed batches.

Usage: python3 -I scripts/vt_perturb_mixed4_build.py

Reuses the variant texts from reports/vt_perturbation_pilot/variants (same hand-written V1/V2
edits, same half-strength versions) so that only the batch design changes. Conditions: base, V1,
V1l, V2, V2l, T2l, C. Layout: 7 batches of 10 documents per run, seed s with condition c in batch
(s + k_c) mod 7 with k_c = c (run 0) and 3c mod 7 (run 1); every batch holds all conditions and
each seed once, and a seed's seven versions fall in seven different batches.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
PILOT = REPORTS / "vt_perturbation_pilot"
OUT = REPORTS / "vt_perturbation_mixed4"
CONDS = ["base", "V1", "V1l", "V2", "V2l", "T2l", "C"]
NB = 7


def main():
    man = json.loads((PILOT / "manifest.json").read_text(encoding="utf-8"))
    seeds = man["seeds"]
    sample = {d["id"].split(":")[1]: d for d in json.loads(
        (REPORTS / "vt_repeatability_spec_sample400.json").read_text(encoding="utf-8"))["documents"]}
    header = (PILOT / "input" / "prompt_batch0.txt").read_text(encoding="utf-8").split("DOCUMENTS:\n\n")[0] + "DOCUMENTS:\n\n"
    for sub in ("input", "claude"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    texts = {(s, c): (PILOT / "variants" / f"{s}__{c}.md").read_text(encoding="utf-8") for s in seeds for c in CONDS}
    ids, layout = {}, {}
    for r in (0, 1):
        batches = {b: [] for b in range(NB)}
        for si, seed in enumerate(seeds):
            for ci, cond in enumerate(CONDS):
                k = ci if r == 0 else (3 * ci) % NB
                b = (si + k) % NB
                doc_id = "mixed4:" + hashlib.sha256(f"{seed}|{cond}|mixed4".encode()).hexdigest()[:16]
                ids[doc_id] = {"seed": seed, "condition": cond, "changed": texts[(seed, cond)] != texts[(seed, "base")]}
                batches[b].append((doc_id, seed))
        for b, docs in batches.items():
            assert len(docs) == 10 and len({d[1] for d in docs}) == 10, (r, b, len(docs))
            docs.sort(key=lambda d: hashlib.sha256(f"{r}|{d[0]}".encode()).hexdigest())
            recs = []
            for doc_id, seed in docs:
                text = texts[(seed, ids[doc_id]["condition"])]
                numbered = "\n".join(f"{i}: {l}" for i, l in enumerate(text.split("\n"), 1))
                recs.append(json.dumps({"id": doc_id, "repo": sample[seed]["repo"], "path": sample[seed]["path"],
                                        "numbered_text": numbered}, ensure_ascii=False))
            (OUT / "input" / f"prompt_run{r}_batch{b}.txt").write_text(header + "\n".join(recs) + "\n", encoding="utf-8")
            layout[f"run{r}_batch{b}"] = [d[0] for d in docs]
    (OUT / "manifest.json").write_text(json.dumps({"seeds": seeds, "conditions": CONDS, "ids": ids, "layout": layout}, indent=1), encoding="utf-8")
    print("docs", len(ids), "batch files", len(layout), "unchanged non-base:",
          sorted({(v["seed"][:6], v["condition"]) for v in ids.values() if v["condition"] != "base" and not v["changed"]}))


if __name__ == "__main__":
    main()
