"""Check an impact pathway YAML file against the schema (version in references/schema.json).

Usage: python3 validate.py pathway.yaml
Prints errors and warnings. Exit code 1 if there are errors.
"""
import json, re, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "..", "references", "schema.json")))
L, TYPES = S["lists"], S["types"]
STAGES = ["inputs", "activities", "outputs", "outcomes", "impacts"]
errors, warnings = [], []


# "X and Y", "X & Y", "X; Y", "X / Y" usually means two values in one indicator. "X or Y" is left out:
# it is usually one number that counts both ("publications or preprints").
JOINERS = re.compile(r"\s(and|plus|&)\s|\s?/\s?|;", re.I)


def outside_brackets(text):
    out, depth = "", 0
    for ch in str(text or ""):
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth:
            depth -= 1
        elif depth == 0:
            out += ch
    return out


def compound(i):
    """Return the part of an indicator that looks like more than one value, or None."""
    for key in ("name", "unit"):
        text = outside_brackets(i.get(key))
        if key == "unit":
            # in a unit, "/" is a rate ("EUR / user", "hours/week"), not a second value
            text = re.sub(r"\s?/\s?", " per ", text)
        m = JOINERS.search(text)
        if m:
            return f"{key} contains `{m.group(0).strip()}`"
    return None


def check_value(where, value, lst):
    if value is not None and value not in L[lst]:
        errors.append(f"{where}: `{value}` is not one of {', '.join(L[lst])}")


def main(path):
    d = yaml.safe_load(open(path)) or {}
    meta = d.get("service_activity_metadata") or {}
    ctx = d.get("assessment_context") or {}
    pw = d.get("pathway") or {}

    # A version problem is reported, but the other checks still run, so missing ids and
    # other errors are always listed as well.
    v = d.get("schema_version")
    if v is None:
        errors.append("schema_version is missing, so the file follows the 0.9 rules. "
                      f"Lift it to {S['version']} with: python3 scripts/migrate.py {os.path.basename(path)}")
    elif not isinstance(v, str):
        errors.append(f"schema_version must be text in quotes, e.g. schema_version: \"{S['version']}\" (YAML read {v!r})")
    elif v not in S["supported_versions"]:
        hint = S.get("older_versions", {}).get(v)
        errors.append(f"schema_version `{v}` is not supported (current: {S['version']})"
                      + (f"; {hint}" if hint else ""))

    for blk in ("service_activity_metadata", "assessment_context"):
        unknown = sorted(set(d.get(blk) or {}) - set(S["fields"].get(blk, {})))
        if unknown:
            warnings.append(f"{blk}: unknown field(s) {', '.join(unknown)} (not in the schema)")
    top = sorted(set(d) - {"schema_version", "service_activity_metadata", "assessment_context", "pathway"})
    if top:
        warnings.append(f"unknown top-level field(s) {', '.join(top)} (not in the schema)")
    ind_ids = set()
    for f, spec in S["fields"]["service_activity_metadata"].items():
        if spec["required"] == "required" and not meta.get(f):
            errors.append(f"service_activity_metadata.{f} is required")
    check_value("category", meta.get("category"), "category")
    t = meta.get("type")
    if t is not None:
        if t not in TYPES:
            new = S.get("renamed_types", {}).get(t)
            errors.append(f"type `{t}` is not in the type list"
                          + (f"; it was renamed to `{new}` (fix with scripts/migrate.py)" if new else ""))
        elif meta.get("category") and TYPES[t]["category"] != meta["category"]:
            errors.append(f"type `{t}` belongs to category `{TYPES[t]['category']}`, not `{meta['category']}`")
    if meta.get("id") and any(c.isspace() for c in str(meta["id"])):
        errors.append("service_activity_metadata.id must not contain spaces")

    for v in ctx.get("purpose") or []:
        check_value("assessment_context.purpose", v, "purpose")
    for v in ctx.get("stakeholders") or []:
        check_value("assessment_context.stakeholders", v, "stakeholders")
    check_value("assessment_context.timing", ctx.get("timing"), "timing")

    ids = {}
    for st in STAGES:
        nodes = pw.get(st) or []
        if not nodes:
            errors.append(f"pathway.{st}: at least one entry is required")
        for n in nodes:
            where = f"{st} `{str(n.get('description', '?'))[:40]}`"
            unknown = sorted(set(n) - set(S["fields"].get(st, {})))
            if unknown:
                warnings.append(f"{where}: unknown field(s) {', '.join(unknown)} (not in the schema; check the spelling, "
                                "e.g. indicators, not indicator)")
            if not n.get("description"):
                errors.append(f"{where}: description is required")
            if not n.get("id") and (S["fields"].get(st, {}).get("id") or {}).get("required") == "required":
                errors.append(f"{where}: id is required")
            elif n.get("id") and any(c.isspace() for c in str(n["id"])):
                errors.append(f"{where}: id `{n['id']}` must not contain spaces")
            if n.get("id"):
                if n["id"] in ids:
                    errors.append(f"{where}: id `{n['id']}` is used twice")
                ids[n["id"]] = st
            if st == "inputs":
                if not n.get("kind"):
                    errors.append(f"{where}: kind is required")
                check_value(f"{where} kind", n.get("kind"), "input_kind")
                if n.get("indicators") or n.get("evidence"):
                    errors.append(f"{where}: inputs have no indicators or evidence")
            if st == "outputs":
                if not n.get("output_kinds"):
                    errors.append(f"{where}: output_kinds needs at least one value")
                for k in n.get("output_kinds") or []:
                    check_value(f"{where} output_kinds", k, "output_kinds")
            if st == "outcomes":
                check_value(f"{where} change_in", n.get("change_in"), "change_in")
            if st == "impacts":
                check_value(f"{where} timeframe", n.get("timeframe"), "timeframe")
            if st in ("outcomes", "impacts"):
                check_value(f"{where} impact_area", n.get("impact_area"), "impact_area")
            known = set(S["fields"]["indicator (shared)"])
            ev_known = set(S["fields"]["evidence (shared)"])
            n_ids = set()
            for i in n.get("indicators") or []:
                if not i.get("id"):
                    errors.append(f"{where}: indicator `{i.get('name', '?')}` needs an id (e.g. ind-1)")
                elif i["id"] in ind_ids:
                    errors.append(f"{where}: indicator id `{i['id']}` is used twice in the file")
                else:
                    ind_ids.add(i["id"]); n_ids.add(i["id"])
                if not i.get("name"):
                    errors.append(f"{where}: indicator without name")
                if not i.get("type"):
                    errors.append(f"{where}: indicator `{i.get('name', '?')}` needs type (quantitative or qualitative)")
                check_value(f"{where} indicator type", i.get("type"), "indicator_type")
                moved = [k for k in ("data_source", "collection_method", "availability", "effort") if k in i]
                if moved:
                    errors.append(f"{where}: indicator `{i.get('name', '?')}` has {', '.join(moved)}; since 0.11 these belong "
                                  "to an evidence that points to the indicator with indicator_ref (fix with scripts/migrate.py)")
                other = sorted(set(i) - known - set(moved))
                if other:
                    warnings.append(f"{where}: indicator `{i.get('name', '?')}` has unknown field(s) {', '.join(other)}")
                hint = compound(i)
                if hint:
                    warnings.append(f"{where}: indicator `{str(i.get('name'))[:50]}` may measure more than one value "
                                    f"({hint}); one indicator = one value with one unit, split it if these are separate counts")
            for e in n.get("evidence") or []:
                if not e.get("description"):
                    errors.append(f"{where}: evidence without description")
                check_value(f"{where} evidence type", e.get("type"), "evidence_type")
                check_value(f"{where} collection_method", e.get("collection_method"), "collection_method")
                check_value(f"{where} availability", e.get("availability"), "availability")
                check_value(f"{where} effort", e.get("effort"), "effort")
                refs = e.get("indicator_ref")
                if refs is not None and not isinstance(refs, list):
                    errors.append(f"{where}: evidence `{str(e.get('description'))[:40]}`: indicator_ref must be a list of indicator ids")
                    refs = [refs]
                for ref in refs or []:
                    if ref not in n_ids:
                        errors.append(f"{where}: evidence `{str(e.get('description'))[:40]}`: indicator_ref `{ref}` "
                                      "is not an indicator of this entry")
                other = sorted(set(e) - ev_known)
                if other:
                    warnings.append(f"{where}: evidence `{str(e.get('description'))[:40]}` has unknown field(s) {', '.join(other)}")

    for a, b in zip(STAGES, STAGES[1:]):
        reached = set()
        for n in pw.get(a) or []:
            for t in n.get("contributes_to") or []:
                if ids.get(t) != b:
                    errors.append(f"{a} `{n.get('id')}`: contributes_to `{t}` is not an id in {b}")
                reached.add(t)
        for n in pw.get(b) or []:
            if n.get("id") and n["id"] not in reached:
                warnings.append(f"{b} `{n['id']}` is not reached from any entry in {a}")

    return report()


def report():
    print(f"{'VALID' if not errors else 'NOT VALID'}: {len(errors)} errors, {len(warnings)} warnings")
    for e in errors:
        print("ERROR  ", e)
    for w in warnings:
        print("WARNING", w)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main(sys.argv[1])
