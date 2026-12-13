"""Build the third mixed-batch perturbation set: 10 new seeds, conditions base/T1/T1s/T2/C/C2.

Usage: python3 -I scripts/vt_perturb_mixed3_build.py

Seeds: English OpenSpec spec.md files (<=150 lines, >=2 scenario-bearing requirement blocks) whose
T1 and T2 were 2 in all four earlier ratings and that were not used in earlier sets, picked
round-robin across repositories. New here: T1 (scenarios rotated, Traceability section kept) and a
rule-based T2 edit instead of hand-written ones: removes the Traceability section, design/tasks/
proposal document references and file links, issue numbers and backticked file paths.
Layout: 6 batches of 10 documents per run; seed s with condition c goes to batch (s + k_c) mod 6
with k_c = c (run 0) and 5c (run 1), so a seed's six versions fall in six different batches.
"""
import hashlib
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
OUT = REPORTS / "vt_perturbation_mixed3"
PILOT = REPORTS / "vt_perturbation_pilot"
INPUT = REPORTS / "vt_repeatability_spec400_input"
CONDS = ["base", "T1", "T1s", "T2", "C", "C2"]
N_SEEDS = 10

spec = importlib.util.spec_from_file_location("pb", ROOT / "scripts" / "vt_perturb_build.py")
pb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pb)

DOC_REF = re.compile(r"(?:the |a )?(?:\[`?(design|tasks|proposal)\.md`?\]\([^)]*\)|`[^`]*?(design|tasks|proposal)\.md`)")
LINK = re.compile(r"\[([^\]]+)\]\([^)]*\.md[^)]*\)")
ISSUE = re.compile(r"(?<=[\s(])#\d{1,6}\b")
PATH = re.compile(r"`[\w@.\-]+(?:/[\w@.\-\[\]{}*<>]+)+\.\w{1,6}`")
SENT = re.compile(r"This document details \*changes\* to requirements and is additive to the [^\n]*? document, not a replacement\.")


def t2_rules(text):
    t = SENT.sub("This document details *changes* to requirements.", text)
    t = DOC_REF.sub("the design document", t)
    t = LINK.sub(r"\1", t)
    t = ISSUE.sub("", t)
    t = PATH.sub("the referenced file", t)
    return pb.TRACE.sub("", t)


def variant(cond, text, note):
    if cond == "base":
        return text
    if cond in ("T1", "T1s"):
        try:
            t = pb.rotate_scenarios(text)
        except SystemExit:
            note.append("no rotation")
            t = text
        return pb.TRACE.sub("", t) if cond == "T1s" else t
    if cond == "T2":
        return t2_rules(text)
    if cond == "C":
        return pb.control(text)
    if cond == "C2":
        return pb.reorder_requirements(text)
    raise ValueError(cond)


def candidates():
    sample = {d["id"]: d for d in json.loads((REPORTS / "vt_repeatability_spec_sample400.json").read_text(encoding="utf-8"))["documents"]}
    runs = [json.loads((REPORTS / f / f"run{r}.json").read_text(encoding="utf-8"))["documents"]
            for f, r in (("vt_repeatability_spec400_claude", 0), ("vt_repeatability_spec400_claude", 1),
                         ("vt_repeatability_spec400_gpt61", 0), ("vt_repeatability_spec400_gpt61", 1))]
    used = set()
    for m in ("vt_perturbation_pilot", "vt_perturbation_mixed2"):
        used |= set(json.loads((REPORTS / m / "manifest.json").read_text(encoding="utf-8"))["seeds"])
    docs = {}
    for b in range(19):
        for line in (INPUT / f"prompt_batch{b}.txt").read_text(encoding="utf-8").splitlines():
            if line.startswith('{"id"'):
                r = json.loads(line)
                docs[r["id"]] = re.sub(r"(?m)^\d+: ?", "", r["numbered_text"]) if False else r["numbered_text"]
    out = []
    for i, nt in sorted(docs.items()):
        h = i.split(":")[1]
        if h in used or sample[i]["tool"] != "openspec":
            continue
        rows = [re.sub(r"^\d+: ?", "", x, count=1) for x in nt.split("\n")]
        text = "\n".join(rows)
        if len(rows) > 150 or sum(c < "\x80" for c in text) / len(text) < 0.99:
            continue
        if not all(rr[i][k]["score"] in ("2", 2) for rr in runs for k in ("T1", "T2")):
            continue
        if len(pb.blocks(text.split("\n"))) < 2 or t2_rules(text) == text:
            continue
        out.append((sample[i]["repo"], h, text, sample[i]))
    return out


def pick(cands):
    by_repo = {}
    for c in cands:
        by_repo.setdefault(c[0], []).append(c)
    chosen, repos = [], sorted(by_repo)
    while len(chosen) < N_SEEDS and any(by_repo.values()):
        for r in repos:
            if by_repo[r] and len(chosen) < N_SEEDS:
                chosen.append(by_repo[r].pop(0))
    return chosen


def main():
    cands = candidates()
    print("eligible new seeds:", len(cands), "repos:", len({c[0] for c in cands}))
    chosen = pick(cands)
    seeds = [c[1] for c in chosen]
    print("chosen:", [(c[0].split("/")[1], c[1][:6]) for c in chosen])
    (OUT / "seeds").mkdir(parents=True, exist_ok=True)
    (OUT / "variants").mkdir(exist_ok=True)
    (OUT / "input").mkdir(exist_ok=True)
    (OUT / "claude").mkdir(exist_ok=True)
    header = (PILOT / "input" / "prompt_batch0.txt").read_text(encoding="utf-8").split("DOCUMENTS:\n\n")[0] + "DOCUMENTS:\n\n"
    texts, ids, layout = {}, {}, {}
    for repo, h, text, meta in chosen:
        (OUT / "seeds" / f"{h}.md").write_text(text, encoding="utf-8")
        for cond in CONDS:
            note = []
            v = variant(cond, text, note)
            texts[(h, cond)] = (v, note, meta)
            (OUT / "variants" / f"{h}__{cond}.md").write_text(v, encoding="utf-8")
    for r in (0, 1):
        batches = {b: [] for b in range(6)}
        for si, h in enumerate(seeds):
            for ci, cond in enumerate(CONDS):
                b = (si + (ci if r == 0 else 5 * ci)) % 6
                doc_id = "mixed3:" + hashlib.sha256(f"{h}|{cond}|mixed3".encode()).hexdigest()[:16]
                v, note, meta = texts[(h, cond)]
                ids[doc_id] = {"seed": h, "condition": cond, "changed": v != texts[(h, "base")][0], "note": ";".join(note)}
                batches[b].append((doc_id, v, meta))
        for b, docs in batches.items():
            assert len(docs) == 10 and len({ids[d[0]]["seed"] for d in docs}) == 10, (r, b, len(docs))
            docs.sort(key=lambda d: hashlib.sha256(f"{r}|{d[0]}".encode()).hexdigest())
            recs = []
            for doc_id, v, meta in docs:
                numbered = "\n".join(f"{i}: {l}" for i, l in enumerate(v.split("\n"), 1))
                recs.append(json.dumps({"id": doc_id, "repo": meta["repo"], "path": meta["path"], "numbered_text": numbered}, ensure_ascii=False))
            (OUT / "input" / f"prompt_run{r}_batch{b}.txt").write_text(header + "\n".join(recs) + "\n", encoding="utf-8")
            layout[f"run{r}_batch{b}"] = [d[0] for d in docs]
    (OUT / "manifest.json").write_text(json.dumps({"seeds": seeds, "conditions": CONDS, "ids": ids, "layout": layout}, indent=1), encoding="utf-8")
    unchanged = sorted({(v["seed"][:6], v["condition"]) for v in ids.values() if v["condition"] != "base" and not v["changed"]})
    print("docs", len(ids), "batch files", len(layout), "| unchanged non-base:", unchanged)
    print("notes:", sorted({(v["seed"][:6], v["condition"], v["note"]) for v in ids.values() if v["note"]}))


if __name__ == "__main__":
    main()
