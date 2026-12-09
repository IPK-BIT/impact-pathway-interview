"""Lift an impact pathway YAML file to the current schema version.

Usage: python3 migrate.py pathway.yaml [out.yaml]

A file without schema_version follows the 0.9 rules. Migration 0.9 -> 0.10:
  - schema_version: "0.10" is added at the top
  - type training_materials moved from category training to training_material
  - every pathway entry gets an id if it has none (in-N, act-N, out-N, oc-N, im-N)
Renamed types (e.g. selflearning_material -> self_learning_material) are fixed in any version.
The original file is not changed; the result goes to out.yaml
(default: <name>_v<version>.yaml next to the input). Every change is listed.
Run validate.py on the result afterwards.
"""
import json, os, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "..", "references", "schema.json")))
STAGES = ["inputs", "activities", "outputs", "outcomes", "impacts"]
PREFIX = {"inputs": "in", "activities": "act", "outputs": "out", "outcomes": "oc", "impacts": "im"}


def to_0_10(d, changes):
    meta = d.get("service_activity_metadata") or {}
    if meta.get("type") == "training_materials" and meta.get("category") == "training":
        meta["category"] = "training_material"
        changes.append("category training -> training_material (type training_materials moved in 0.10)")
    pw = d.get("pathway") or {}
    used = {n.get("id") for st in STAGES for n in (pw.get(st) or []) if n.get("id")}
    for st in STAGES:
        k = 0
        for n in pw.get(st) or []:
            if not n.get("id"):
                k += 1
                while f"{PREFIX[st]}-{k}" in used:
                    k += 1
                new = f"{PREFIX[st]}-{k}"
                used.add(new)
                # put id first so the entry reads like the examples
                items = list(n.items())
                n.clear()
                n["id"] = new
                n.update(items)
                changes.append(f"{st}: id `{new}` added to `{str(n.get('description', '?'))[:40]}`")
    return "0.10"


STEPS = {None: to_0_10, "0.9": to_0_10}


def main(path, out=None):
    d = yaml.safe_load(open(path)) or {}
    old = d.get("schema_version")
    v, changes = old, []
    if isinstance(old, float):
        if abs(old - 0.1) < 1e-9:
            v = "0.10"
            changes.append('schema_version was written without quotes (YAML reads 0.10 as 0.1); now "0.10"')
        else:
            v = str(old)
    while v != S["version"]:
        step = STEPS.get(v)
        if step is None:
            sys.exit(f"Don't know how to migrate from schema_version {v!r} to {S['version']}")
        v = step(d, changes)
    meta = d.get("service_activity_metadata") or {}
    new = S.get("renamed_types", {}).get(meta.get("type"))
    if new:
        changes.append(f"type {meta['type']} -> {new} (renamed)")
        meta["type"] = new
    if old == S["version"] and not changes:
        print(f"Already at schema_version {S['version']}; nothing to do.")
        return
    d.pop("schema_version", None)
    d = {"schema_version": S["version"], **d}
    if not isinstance(old, float) and old != S["version"]:
        changes.insert(0, f'schema_version: "{S["version"]}" set (was {old if old else "missing, i.e. 0.9"})')
    if out is None:
        base, ext = os.path.splitext(path)
        out = f"{base}_v{S['version']}{ext or '.yaml'}"
    with open(out, "w", encoding="utf-8") as f:
        yaml.safe_dump(d, f, sort_keys=False, allow_unicode=True, width=200)
    print(f"Wrote {out} ({len(changes)} changes):")
    for c in changes:
        print("  -", c)
    print("Check the result with: python3 scripts/validate.py " + out)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
