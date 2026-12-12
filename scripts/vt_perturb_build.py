"""Build the destructive-perturbation pilot for the V/T rubric.

Usage: python3 -I scripts/vt_perturb_build.py

Reads the 10 seed documents exported to reports/vt_perturbation_pilot/seeds,
writes one variant per (seed, condition) to .../variants, and one prompt file
per condition to .../input (same header and rubric as the 400-file prompts).
Conditions: base (unchanged), V1, V2, T1, T2 (destructive), C (neutral control: scenario
order and bullet style). Round 2: T1s (T1 plus Traceability section removed), V1l/V2l/T2l
(light versions: roughly half of the edits), C2 (control: requirement-block order).
Each condition is its own batch, so no batch contains two versions of a seed.
Document IDs are opaque hashes; the mapping is in manifest.json.
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PILOT = ROOT / "reports" / "vt_perturbation_pilot"
SEEDS = PILOT / "seeds"
SRC_PROMPT = ROOT / "reports" / "vt_repeatability_spec400_input" / "prompt_batch0.txt"
CONDS = ["base", "V1", "V2", "T1", "T2", "C", "T1s", "V1l", "V2l", "T2l", "C2"]

# ---- hand-written substring replacements (V2 = evaluation conditions, T2 = cross-artifact links)
# Each (old, new) must occur in the seed; new == "" with a leading "LINE:" marker deletes the line.
V2 = {
 "e36dc98715fa844f": [
  ("Integration tests using Pax Exam 4.13.5 with Karaf 4.4.7", "Integration tests using a test harness with an OSGi container"),
  ("a bundle with MANIFEST header `Query-Models: name=myQuery;file=model/query.model`", "a bundle with a `Query-Models` manifest header"),
  ('an error is logged: "Query model already loaded: myQuery"', "an error is logged"),
  ("`bundleContext.registerService(QueryModel.class, queryModel, queryModel.toDictionary())` is called", "the model is registered as a service"),
  ("provisioned into a Karaf 4.4.7 test container", "provisioned into a test container"),
 ],
 "77ca86ebe0ed8fe9": [
  ("valid entries for Windows (NSIS), macOS (DMG), and Linux (AppImage)", "valid entries for the supported platforms"),
  (" (e.g. `v1.2.0`)", ""),
  ("SHALL equal `1.2.0`", "SHALL match the tag version"),
  (" stored in GitHub Secrets (`TAURI_SIGNING_PRIVATE_KEY`)", " stored as a CI secret"),
  ("`{ version: string, body: string | null, date: string | null }`", "an update descriptor"),
  ("The status SHALL transition through states: idle → checking → up-to-date / update-available.", "The status SHALL reflect the progress of the check."),
 ],
 "8561811b569933e2": [
  ("executes `DELETE FROM sessions` within a transaction, removing all rows from the `sessions` table. The command SHALL return `Ok(())` on success and propagate a string error on failure.", "clears the stored sessions. The command SHALL report whether it succeeded."),
  ("- `log::info!` before the delete, indicating the operation is starting\n- `log::info!` after a successful delete, including the number of rows removed\n- `log::error!` if the delete fails, including the error detail", "- a message before the operation starts\n- a message after success\n- a message if the operation fails"),
  ("and a `log::info!` message SHALL record the number of rows removed", "and the outcome SHALL be logged"),
  ("the command SHALL return `Ok(())` without error and log that 0 rows were removed", "the command SHALL succeed and log the outcome"),
  ("a `log::error!` message SHALL be emitted with the `[sessions]` prefix and error detail before the error is propagated to the caller", "an error message SHALL be logged before the error is propagated"),
 ],
 "2e51bcbd12b81acd": [
  ("`@testcontainers/mongodb` ^12.0.1, `@testcontainers/postgresql` ^12.0.1, and `ts-jest` ^29.4.11", "current versions of the test infrastructure packages"),
  ("`npm audit --audit-level=high` is executed", "a dependency audit is executed"),
  ("the command exits with code 0, confirming zero HIGH or CRITICAL vulnerabilities are present in the dependency tree.", "the audit reports no serious vulnerabilities."),
 ],
 "5012f58e67a7cef6": [
  ("matching `/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i`", "that is a valid UUID"),
  ("a 32-character lowercase hexadecimal string (no hyphens)", "a compact identifier string"),
  ("the Node 25.6.1 runtime", "the supported Node runtime"),
  ("the system is running on Node 25.6.1", "the system is running on a supported Node version"),
  ("`grep -r \"from 'uuid'\\|from \\\"uuid\\\"\\|require('uuid')\\|require(\\\"uuid\\\")\" --include=\"*.ts\" --include=\"*.tsx\" --include=\"*.js\"` is run from the project root (excluding node_modules)", "a search for uuid imports is run over the project sources"),
  ("it exits with code 0 and `package-lock.json` contains no `uuid` entries", "it completes successfully"),
 ],
 "d8f31009e7a9c27b": [
  ("a party whose members include 2 characters with `characterType=\"character\"`, 1 with `characterType=\"npc\"`, and 1 with `characterType=\"companion\"`", "a party whose members include several character types"),
  ("three labelled sections are visible: \"Player Characters\" (2 cards), \"Travelling NPCs\" (1 card), and \"Companions\" (1 card)", "labelled sections are visible for the member types present"),
  ("no additional `fetch` or HTTP requests are made", "no unnecessary requests are made"),
 ],
 "ecedfd1f78922c17": [
  ("the API returns HTTP 200", "the API reports success"),
  ("the API returns HTTP 401", "the API rejects the request"),
  ("the API returns HTTP 404", "the API rejects the request"),
  ("a valid auth token", "valid credentials"),
 ],
 "120fc476bd54c83c": [
  ("Web project lists all 13 gates", "Web project lists its gates"),
  ("all 8 universal gates (`build`, `test`, `scope_check`, `test_files`, `e2e_coverage`, `review`, `rules`, `spec_verify`) AND all 5 web gates (`i18n_check`, `e2e`, `lint`, `design-fidelity`, `required-components`)", "the universal gates AND the web gates"),
  ("the response SHALL be HTTP 200 with `{\"gates\": [], \"warning\": \"<one-line cause>\"}`", "the response SHALL be successful and contain no gates plus a warning"),
  ("the response SHALL NOT be 5xx", "the response SHALL NOT be an error"),
  ("one of `\"always\"`, `\"cached\"`, or `\"scoped\"`", "one of the supported policies"),
  ("`gate_retry_policy()[\"e2e\"] == \"cached\"`", "the web profile declares a retry policy for `e2e`"),
  ("the entry's `retry_policy` field SHALL equal `\"cached\"`", "the entry SHALL carry that policy"),
 ],
 "e3b0b5282b530e9c": [],  # handled by regex below
 "8ac1cfc51f3967a5": [
  (" (default sonnet)", ""),
  (" (default opus-4-6)", ""),
  ("The default value of `agent_small` in DIRECTIVE_DEFAULTS SHALL be `\"sonnet\"`.", "`agent_small` SHALL have a sensible default."),
  ("#### Scenario: agent_small default is sonnet", "#### Scenario: agent_small has a default"),
  ("- **THEN** the result is `\"sonnet\"`", "- **THEN** the result is the default model"),
  ("(`\"opus\"`, `\"sonnet\"`, `\"haiku\"`, `\"opus-4-6\"`, `\"opus-4-7\"`, `\"sonnet-1m\"`, `\"opus-1m\"`, `\"opus-4-6-1m\"`, `\"opus-4-7-1m\"`)", "(model names)"),
 ],
}

T2 = {
 "e36dc98715fa844f": [
  ("**osgi module** — Maven bundle packaging using `maven-bundle-plugin`. Exports all `hu.blackbelt.judo.meta.query.*` packages and embeds the model JAR.", "**bundle packaging** — Packages the model for OSGi."),
  (" (`osgi/src/main/java/.../osgi/QueryModelBundleTracker.java`)", ""),
  ("References `BundleTrackerManager` from `hu.blackbelt.osgi.utils`", "References a bundle tracker manager"),
  ("**osgi-itest module** — Integration tests using Pax Exam 4.13.5 with Karaf 4.4.7", "**integration tests** — Tests run in a container"),
  ("The `osgi-itest` module SHALL", "The integration tests SHALL"),
 ],
 "77ca86ebe0ed8fe9": [
  (" under the updater plugin configuration", ""),
  ("`src-tauri/capabilities/default.json`", "the application capability configuration"),
  ("`tauri.conf.json`", "the application configuration"),
  ("`tauri-plugin-updater`", "the updater"),
 ],
 "8561811b569933e2": [
  (", consistent with the existing logging conventions in `commands.rs`", ""),
  ("The system SHALL expose a `clearSessionHistory()` wrapper in `src/lib/ipc/index.ts` that invokes the `sessions_clear` command.", "The system SHALL expose a wrapper that invokes the command."),
  ("`clearSessionHistory()` SHALL be invoked", "the wrapper SHALL be invoked"),
 ],
 "2e51bcbd12b81acd": [
  ("This document details *changes* to requirements and is additive to the [`design.md`](../../changes/archive/2026-06-14-fix-audit-cves/design.md) document, not a replacement.", "This document details *changes* to requirements."),
 ],
 "5012f58e67a7cef6": [
  ("This document details *changes* to requirements and is additive to the `design.md` document, not a replacement.", "This document details *changes* to requirements."),
  ("`spell-helpers.ts` constructs", "a helper constructs"),
  ("the E2E `actions.ts` helper runs", "an E2E helper runs"),
  ("`isolation.ts` generates", "an E2E helper generates"),
 ],
 "d8f31009e7a9c27b": [
  ("This document details *changes* to requirements and is additive to the `design.md` document, not a replacement.", "This document details *changes* to requirements."),
 ],
 "ecedfd1f78922c17": [
  ("This document details *changes* to requirements and is additive to the `design.md` document, not a replacement.", "This document details *changes* to requirements."),
  ("Full validation of admin global template deletion is tracked in #126 (the route passes `auth.userId` instead of `GLOBAL_USER_ID` to `deleteMonsterTemplate`, a separate bug). This requirement covers only the loader id-ordering fix.", "This requirement covers only the loader id-ordering fix."),
 ],
 "120fc476bd54c83c": [
  (" (from `_get_universal_gates()`)", ""),
  (" (from `profile.register_gates()`)", ""),
  (" — those are returned in the existing `/api/{project}/changes/{name}` response, not the registry endpoint.", "."),
  ("sourced from `profile.gate_retry_policy()`", "declared by the profile"),
 ],
 "e3b0b5282b530e9c": [
  ("a developer reads `docs/developer-memory.md`", "a developer reads the memory documentation"),
  ("The developer memory documentation SHALL include", "The documentation SHALL include"),
 ],
 "8ac1cfc51f3967a5": [
  ("- `lib/set_orch/config.py::DIRECTIVE_DEFAULTS[\"models\"]` (the canonical defaults table)\n- `lib/set_orch/model_config.py` (the resolver — preset definitions and last-resort fallbacks)\n- `lib/set_orch/subprocess_utils.py::_MODEL_MAP` (the short-name → full-id translation table)\n- `lib/set_orch/cost.py::_RATES` (the cost-tracking rates table)\n- `lib/set_orch/cli.py` argparse `choices=` lists (validation only)\n- Test files (`tests/**`)", "- the defaults table, the resolver and a few translation, cost and validation tables\n- Test files"),
  ("in `lib/set_orch/`, `modules/web/set_project_web/`, and `bin/` (Python entry points)", "in the orchestrator, web module and entry points"),
  ("`manager.supervisor.py` builds", "the supervisor manager builds"),
  ("#### Scenario: manager.supervisor.py uses resolve_model for sentinel agent", "#### Scenario: supervisor manager uses resolve_model for sentinel agent"),
 ],
}

TRACE = re.compile(r"\n## Traceability\n.*?(?=\n## |\Z)", re.S)


def apply_pairs(text, pairs, seed, cond):
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"{seed} {cond}: not found: {old[:70]!r}")
        text = text.replace(old, new, 1)
    return text


def v1(text):
    out = []
    for line in text.split("\n"):
        m = re.match(r"^(\s*-\s*)\*\*(THEN|Then)\*\*", line)
        if m:
            out.append(f"{m.group(1)}**{m.group(2)}** the system responds appropriately")
        elif re.match(r"^\s*-\s*\*\*(AND|And)\*\*", line) or re.match(r"^\s*-\s*\*\*(THEN|Then)\*\*", line):
            continue
        else:
            out.append(line)
    return "\n".join(out)


def v1_strip_and(text):
    return "\n".join(l for l in v1(text).split("\n")
                     if not re.match(r"^\s*-\s*\*\*(AND|And)\*\*", l))


def blocks(lines):
    """Indices (start, end) of '### ' blocks that contain '#### ' scenarios, and scenario start."""
    res, i, n = [], 0, len(lines)
    while i < n:
        if lines[i].startswith("### "):
            j = i + 1
            while j < n and not lines[j].startswith("## ") and not lines[j].startswith("### "):
                j += 1
            s = next((k for k in range(i + 1, j) if lines[k].startswith("#### ")), None)
            if s is not None:
                res.append((i, s, j))
            i = j
        else:
            i += 1
    return res


def rotate_scenarios(text):
    lines = text.split("\n")
    bl = blocks(lines)
    if len(bl) < 2:
        raise SystemExit("T1 needs at least two requirement blocks with scenarios")
    scen = [lines[s:e] for _, s, e in bl]
    new = scen[1:] + scen[:1]
    out, prev = [], 0
    for (b, s, e), sc in zip(bl, new):
        out += lines[prev:s]
        body = list(sc)
        while body and body[-1] == "":
            body.pop()
        out += body + [""]
        prev = e
    out += lines[prev:]
    return "\n".join(out)


def control(text):
    lines = text.split("\n")
    out, prev = [], 0
    for b, s, e in blocks(lines):
        out += lines[prev:s]
        body = lines[s:e]
        while body and body[-1] in ("", "---"):
            body.pop()
        tail = ["---", ""] if "---" in lines[s:e] else []
        chunks, cur = [], []
        for l in body:
            if l.startswith("#### ") and cur:
                chunks.append(cur)
                cur = []
            cur.append(l)
        chunks.append(cur)
        chunks = [[l for l in c if l != ""] for c in chunks]
        flat = []
        for c in reversed(chunks):
            flat += c + [""]
        out += [re.sub(r"^(\s*)- ", r"\1* ", l) for l in flat] + tail
        prev = e
    out += lines[prev:]
    return "\n".join(out)


def v1_light(text):
    """Vague-ify every other THEN line (and its AND lines); leave the rest."""
    out, n, skipping = [], 0, False
    for line in text.split("\n"):
        m = re.match(r"^(\s*-\s*)\*\*(THEN|Then)\*\*", line)
        a = re.match(r"^\s*-\s*\*\*(AND|And)\*\*", line)
        if m:
            n += 1
            skipping = n % 2 == 1
            out.append(f"{m.group(1)}**{m.group(2)}** the system responds appropriately" if skipping else line)
        elif a and skipping:
            continue
        else:
            if not a:
                skipping = False
            out.append(line)
    return "\n".join(out)


def reorder_requirements(text):
    """Reverse the order of '### ' blocks inside each '## ' section."""
    lines = text.split("\n")
    out, i, n = [], 0, len(lines)
    while i < n:
        out.append(lines[i])
        if lines[i].startswith("## "):
            j = i + 1
            while j < n and not lines[j].startswith("## "):
                j += 1
            sect = lines[i + 1:j]
            first = next((k for k, l in enumerate(sect) if l.startswith("### ")), None)
            if first is None:
                out += sect
            else:
                pre, rest = sect[:first], sect[first:]
                blks, cur = [], []
                for l in rest:
                    if l.startswith("### ") and cur:
                        blks.append(cur)
                        cur = []
                    cur.append(l)
                blks.append(cur)
                blks = [[x for x in b if x != "---"] for b in blks]
                flat = []
                for b in reversed(blks):
                    while b and b[-1] == "":
                        b.pop()
                    flat += b + [""]
                out += pre + flat
            i = j
        else:
            i += 1
    return "\n".join(out)


def e3b0_v2(text):
    t = re.sub(r" \(([A-Za-z]+)(?: matcher \"Bash\")?, timeout \d+\)", lambda m: f" ({m.group(0)[2:].split(', timeout')[0]})", text)
    t = re.sub(r" with timeout \d+", " with an appropriate timeout", t)
    t = re.sub(r"SHALL have `\"timeout\": \d+`", "SHALL have an appropriate timeout", t)
    t = t.replace("(SessionStart, timeout 10)", "(SessionStart)")
    return t


def build_variant(seed, cond, text):
    if cond == "base":
        return text
    if cond == "V1":
        return v1_strip_and(text)
    if cond == "V2":
        return e3b0_v2(text) if seed == "e3b0b5282b530e9c" else apply_pairs(text, V2[seed], seed, cond)
    if cond == "T1":
        return rotate_scenarios(text)
    if cond == "T2":
        t = apply_pairs(text, T2[seed], seed, cond)
        return TRACE.sub("", t)
    if cond == "C":
        return control(text)
    if cond == "T1s":
        return TRACE.sub("", rotate_scenarios(text))
    if cond == "V1l":
        return v1_light(text)
    if cond == "V2l":
        if seed == "e3b0b5282b530e9c":
            return re.sub(r" \(([A-Za-z]+)(?: matcher \"Bash\")?, timeout \d+\)", lambda m: m.group(0).split(", timeout")[0] + ")", text)
        return apply_pairs(text, V2[seed][:max(1, len(V2[seed]) // 2)], seed, cond)
    if cond == "T2l":
        return apply_pairs(text, T2[seed][:max(1, len(T2[seed]) // 2)], seed, cond)
    if cond == "C2":
        return reorder_requirements(text)
    raise ValueError(cond)


def main():
    seeds = sorted(p.stem for p in SEEDS.glob("*.md"))
    sample = {d["id"].split(":")[1]: d for d in json.loads(
        (ROOT / "reports" / "vt_repeatability_spec_sample400.json").read_text(encoding="utf-8"))["documents"]}
    header = SRC_PROMPT.read_text(encoding="utf-8").split("DOCUMENTS:\n\n")[0] + "DOCUMENTS:\n\n"
    (PILOT / "variants").mkdir(exist_ok=True)
    (PILOT / "input").mkdir(exist_ok=True)
    manifest = {"seeds": seeds, "conditions": CONDS, "batches": [], "ids": {}}
    for bi, cond in enumerate(CONDS):
        records, ids = [], []
        for seed in seeds:
            text = (SEEDS / f"{seed}.md").read_text(encoding="utf-8")
            var = build_variant(seed, cond, text)
            (PILOT / "variants" / f"{seed}__{cond}.md").write_text(var, encoding="utf-8")
            doc_id = "pilot:" + hashlib.sha256(f"{seed}|{cond}|v1".encode()).hexdigest()[:16]
            ids.append(doc_id)
            manifest["ids"][doc_id] = {"seed": seed, "condition": cond,
                                       "changed": var != text}
            numbered = "\n".join(f"{i}: {l}" for i, l in enumerate(var.split("\n"), 1))
            records.append(json.dumps({"id": doc_id, "repo": sample[seed]["repo"],
                                       "path": sample[seed]["path"],
                                       "numbered_text": numbered}, ensure_ascii=False))
        (PILOT / "input" / f"prompt_batch{bi}.txt").write_text(
            header + "\n".join(records) + "\n", encoding="utf-8")
        manifest["batches"].append(ids)
    (PILOT / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    unchanged = [(v["seed"], v["condition"]) for v in manifest["ids"].values()
                 if v["condition"] != "base" and not v["changed"]]
    print("variants:", len(manifest["ids"]), "unchanged non-base:", unchanged)


if __name__ == "__main__":
    main()
