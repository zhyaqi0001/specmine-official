"""Build the second mixed-batch perturbation set: 10 new seeds, conditions base/T1s/T2/C/C2.

Usage: python3 -I scripts/vt_perturb_mixed2_build.py

Seeds are in reports/vt_perturbation_mixed2/seeds (English OpenSpec specs whose T1 and T2 were
scored 2 in all four earlier ratings). Variant functions are reused from vt_perturb_build.py;
the batch layout is the same as in vt_perturb_mixed_build.py (Latin-square over 5 batches per run).
T1s rotates scenarios between requirement blocks where at least two blocks have scenarios, and
always removes the Traceability section; for seeds with a single scenario-bearing block only the
Traceability section is removed (recorded in the manifest).
"""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "vt_perturbation_mixed2"
PILOT = ROOT / "reports" / "vt_perturbation_pilot"
CONDS = ["base", "T1s", "T2", "C", "C2"]

spec = importlib.util.spec_from_file_location("pb", ROOT / "scripts" / "vt_perturb_build.py")
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)

DESIGN = "This document details *changes* to requirements and is additive to the [`design.md`](../../design.md) document, not a replacement."
GENERIC = "This document details *changes* to requirements."
T2 = {
    "13261c0bed281f15": [(DESIGN, GENERIC)],
    "1c1933baa8f8830e": [(DESIGN, GENERIC)],
    "8faaaf0b9bd38168": [(DESIGN, GENERIC)],
    "c3536f84dd98e355": [(DESIGN, GENERIC)],
    "fe20d34c7ea18e42": [
        ("is additive to the [`design.md`](../../changes/archive/2026-06-14-fix-campaign-catalog-copy/design.md) document, not a replacement.", "."),
        ("The copy action security is covered in `specs/campaign-catalog-copy/spec.md`.", "The copy action security is covered elsewhere."),
    ],
    "96c0c3345ce3e24d": [("is additive to the `design.md` document, not a replacement.", ".")],
    "bc8f0069ca86e5d6": [("is additive to the `../../changes/archive/2026-06-13-issue-405-doc-only-ci-skip/design.md` document, not a replacement.", ".")],
    "3491bb5b7ec4adf8": [
        ("Replacement of `_reinstall_deps_if_needed` (dispatcher sync) or `_post_merge_deps_install` (merger) — those continue to operate in their existing phases.", "Replacement of the existing dependency-install steps in other phases — those continue to operate unchanged."),
        ("`profile.detect_dep_install_command(wt_path)`", "the profile's install command"),
        ("does not implement `detect_package_manager()`", "does not implement package-manager detection"),
        ("`detect_package_manager(wt_path)` returns None or is absent", "package-manager detection returns None or is absent"),
        ("that `set-run-logs` and forensics tooling can surface", "that forensics tooling can surface"),
        ("#### Scenario: set-run-logs surfaces self-heal events", "#### Scenario: Run-log tooling surfaces self-heal events"),
        ("a developer runs `set-run-logs <run-id> --change foundation-setup`", "a developer inspects the run logs"),
    ],
    "5343533be5801602": [("(specified in the `design-fidelity-gate` spec delta)", "(specified elsewhere)")],
    "a3f3d3c798d4ea1f": [
        ("a `config/database.js` file", "a database configuration module"),
        ("as configured in `backend/.env`", "as configured in the local environment file"),
        ("reading `backend/.env`", "reading the local environment file"),
    ],
}


def variant(seed, cond, text, notes):
    if cond == "base":
        return text
    if cond == "T1s":
        try:
            rotated = pb.rotate_scenarios(text)
            notes[(seed, cond)] = "rotated"
        except SystemExit:
            rotated = text
            notes[(seed, cond)] = "no rotation (single scenario block)"
        return pb.TRACE.sub("", rotated)
    if cond == "T2":
        return pb.TRACE.sub("", pb.apply_pairs(text, T2[seed], seed, cond))
    if cond == "C":
        return pb.control(text)
    if cond == "C2":
        return pb.reorder_requirements(text)
    raise ValueError(cond)


def main():
    seeds = sorted(p.stem for p in (OUT / "seeds").glob("*.md"))
    assert len(seeds) == 10, seeds
    sample = {d["id"].split(":")[1]: d for d in json.loads(
        (ROOT / "reports" / "vt_repeatability_spec_sample400.json").read_text(encoding="utf-8"))["documents"]}
    header = (PILOT / "input" / "prompt_batch0.txt").read_text(encoding="utf-8").split("DOCUMENTS:\n\n")[0] + "DOCUMENTS:\n\n"
    (OUT / "variants").mkdir(exist_ok=True)
    (OUT / "input").mkdir(exist_ok=True)
    (OUT / "claude").mkdir(exist_ok=True)
    ids, layout, notes = {}, {}, {}
    texts = {}
    for seed in seeds:
        base = (OUT / "seeds" / f"{seed}.md").read_text(encoding="utf-8")
        for cond in CONDS:
            v = variant(seed, cond, base, notes)
            texts[(seed, cond)] = v
            (OUT / "variants" / f"{seed}__{cond}.md").write_text(v, encoding="utf-8")
    for r in (0, 1):
        batches = {b: [] for b in range(5)}
        for si, seed in enumerate(seeds):
            for ci, cond in enumerate(CONDS):
                b = (si + (ci if r == 0 else 2 * ci)) % 5
                doc_id = "mixed2:" + hashlib.sha256(f"{seed}|{cond}|mixed2".encode()).hexdigest()[:16]
                ids[doc_id] = {"seed": seed, "condition": cond,
                               "changed": texts[(seed, cond)] != texts[(seed, "base")],
                               "note": notes.get((seed, cond), "")}
                batches[b].append((doc_id, seed, texts[(seed, cond)]))
        for b, docs in batches.items():
            assert len(docs) == 10 and len({d[1] for d in docs}) == 10
            docs.sort(key=lambda d: hashlib.sha256(f"{r}|{d[0]}".encode()).hexdigest())
            recs = []
            for doc_id, seed, text in docs:
                numbered = "\n".join(f"{i}: {l}" for i, l in enumerate(text.split("\n"), 1))
                recs.append(json.dumps({"id": doc_id, "repo": sample[seed]["repo"], "path": sample[seed]["path"],
                                        "numbered_text": numbered}, ensure_ascii=False))
            (OUT / "input" / f"prompt_run{r}_batch{b}.txt").write_text(header + "\n".join(recs) + "\n", encoding="utf-8")
            layout[f"run{r}_batch{b}"] = [d[0] for d in docs]
    (OUT / "manifest.json").write_text(json.dumps(
        {"seeds": seeds, "conditions": CONDS, "ids": ids, "layout": layout}, indent=1), encoding="utf-8")
    unchanged = sorted({(v["seed"][:6], v["condition"]) for v in ids.values() if v["condition"] != "base" and not v["changed"]})
    print("docs", len(ids), "batch files", len(layout), "| unchanged non-base:", unchanged)
    print("notes:", {f"{k[0][:6]}:{k[1]}": v for k, v in notes.items() if v != "rotated"})


if __name__ == "__main__":
    main()
