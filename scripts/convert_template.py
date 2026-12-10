"""Convert a filled impact pathway template (row-based) to YAML and check it.

Usage: python3 convert_template.py filled.xlsx [out_dir]
Writes <id>.yaml and <id>_report.md; prints the report.
Reads older template copies too: old column names (measured by, output_kind) are accepted,
values are checked against references/schema.json (not the file's own Lists sheet), and a
0.9 template is lifted to the current schema version where this is unambiguous.
"""
import sys, os, re, json
import openpyxl, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA = [os.path.join(HERE, "..", "references", "schema.json"),
           "/home/claude/skill/impact-pathway-interview/references/schema.json"]
S = json.load(open(next(p for p in _SCHEMA if os.path.exists(p))))
DATA_ATTRS = ("data_source", "collection_method", "availability", "effort")
SCHEMA_LISTS = ["input_kind", "change_in", "impact_area", "timeframe", "purpose", "timing", "stakeholders",
                "indicator_type", "collection_method", "availability", "effort", "evidence_type"]

STAGES = ["input", "activity", "output", "outcome", "impact"]
PLURAL = {"input": "inputs", "activity": "activities", "output": "outputs",
          "outcome": "outcomes", "impact": "impacts"}
PREFIX = {"input": "in", "activity": "act", "output": "out", "outcome": "oc", "impact": "im"}
ALIAS = {"measured by": "indicators", "indicator": "indicators", "output_kind": "output_kinds",
         "impact_area (low priority)": "impact_area"}


def clean(v):
    if v is None:
        return None
    if isinstance(v, str):
        v = v.strip()
        return v or None
    return v


def split_top(v, seps):
    """Split on the given separators, but not inside parentheses or brackets."""
    if v is None:
        return []
    parts, buf, depth = [], "", 0
    for ch in str(v):
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth:
            depth -= 1
        if ch in seps and depth == 0:
            parts.append(buf); buf = ""
        else:
            buf += ch
    parts.append(buf)
    return [p.strip() for p in parts if p.strip()]


def split_list(v):
    return split_top(v, ";,\n")


def split_items(v):
    """Indicators and evidence: split on ; or new line only (names may contain commas)."""
    return split_top(v, ";\n")


def read_lists(wb):
    if "Lists" not in wb.sheetnames:
        return {}
    ws = wb["Lists"]
    out = {}
    for c in ws[1]:
        if c.value:
            out[c.value] = [x.value for x in ws[c.column_letter][1:] if x.value is not None]
    return out


def convert(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    L = read_lists(wb)
    errors, warnings = [], []

    # ---- template version and Lists sheet against the schema
    tv = str((L.get("schema_version") or [None])[0] or "") or None
    file_types = list(zip(L.get("type", []), L.get("type_category", [])))
    schema_types = [(t, v["category"]) for t, v in S["types"].items()]
    if tv != S["version"]:
        warnings.append(f"Template is from schema {tv or '0.9'} (current: {S['version']}); "
                        "values are checked against the current schema and lifted where possible")
    elif sorted(file_types) != sorted(schema_types):
        warnings.append("Lists sheet differs from the schema; values are checked against the schema")
    L["category"] = S["lists"]["category"]
    L["type"] = [t for t, _ in schema_types]
    L["type_category"] = [c for _, c in schema_types]
    for k in SCHEMA_LISTS:
        if k in S["lists"]:
            L[k] = S["lists"][k]

    # ---- Pathway sheet: field in column B, value in column G
    ws = wb["Pathway"]
    meta, ctx = {}, {}
    for r in range(5, ws.max_row + 1):
        block, field, val = ws.cell(r, 1).value, clean(ws.cell(r, 2).value), clean(ws.cell(r, 7).value)
        if not field:
            continue
        target = ctx if block and "Assessment" in str(block) else meta
        if field in ("purpose", "stakeholders", "key_actors"):
            val = split_list(val) or None
        if val is not None:
            target[field] = val

    if meta.get("type") in S.get("renamed_types", {}):
        newt = S["renamed_types"][meta["type"]]
        warnings.append(f"Pathway: type {meta['type']} renamed to {newt}")
        meta["type"] = newt
    if meta.get("type") == "training_materials" and meta.get("category") == "training":
        meta["category"] = "training_material"
        warnings.append("Pathway: category training changed to training_material "
                        "(type training_materials moved in schema 0.10)")

    for f in ["title", "category", "type", "description", "target_audience", "id", "language"]:
        if f not in meta:
            errors.append(f"Pathway: required field `{f}` is empty")
    if "category" in meta and L.get("category") and meta["category"] not in L["category"]:
        errors.append(f"Pathway: category `{meta['category']}` is not in the list")
    if "type" in meta and L.get("type"):
        if meta["type"] not in L["type"]:
            errors.append(f"Pathway: type `{meta['type']}` is not in the list")
        elif "category" in meta:
            cat = L["type_category"][L["type"].index(meta["type"])]
            if cat != meta["category"]:
                errors.append(f"Pathway: type `{meta['type']}` belongs to category `{cat}`, not `{meta['category']}`")
    if "id" in meta and re.search(r"\s", str(meta["id"])):
        errors.append(f"Pathway: id `{meta['id']}` contains spaces")
    for f, lst in [("purpose", "purpose"), ("stakeholders", "stakeholders")]:
        for v in ctx.get(f, []):
            if L.get(lst) and v not in L[lst]:
                errors.append(f"Pathway: {f} value `{v}` is not in the list")
    if ctx.get("timing") and L.get("timing") and ctx["timing"] not in L["timing"]:
        errors.append(f"Pathway: timing `{ctx['timing']}` is not in the list")

    # ---- Chain sheet: header row with stage labels above, column names below
    ws = wb["Chain"]
    hdr_row = None
    for r in range(1, 15):
        if str(ws.cell(r, 1).value).strip() == "#":
            hdr_row = r
            break
    if hdr_row is None:
        errors.append("Chain: header row with '#' not found")
        return meta, ctx, {}, errors, warnings
    cols, stage = {}, None
    for c in range(2, ws.max_column + 1):
        s = clean(ws.cell(hdr_row - 1, c).value)
        if s and s.lower() in STAGES:
            stage = s.lower()
        name = clean(ws.cell(hdr_row, c).value)
        if stage and name and name.lower() != "check":
            name = name.rstrip("* ").strip().lower()
            name = ALIAS.get(name, name)
            cols[(stage, name)] = c

    nodes = {s: [] for s in STAGES}
    current = {s: None for s in STAGES}
    rows_used = 0
    for r in range(hdr_row + 1, ws.max_row + 1):
        rownum = clean(ws.cell(r, 1).value)
        vals = {k: clean(ws.cell(r, c).value) for k, c in cols.items()}
        if not any(vals.values()):
            continue
        rows_used += 1
        for s in STAGES:
            desc = vals.get((s, "description"))
            extra = [k for k in vals if k[0] == s and k[1] != "description" and vals[k]]
            same = next((x for x in nodes[s] if desc and x["description"].strip().lower() == desc.strip().lower()), None)
            if same is not None:
                # the same description again (e.g. an entry repeated to link it in another row): same entry
                same["_rows"].append(rownum)
                for key, objkey in (("indicators", "name"), ("evidence", "description")):
                    v = vals.get((s, key))
                    have = {o[objkey].lower() for o in same.get(key, [])}
                    for x in split_items(v) if v else []:
                        if x.lower() not in have:
                            same.setdefault(key, []).append({objkey: x})
                current[s] = same
            elif desc:
                n = {"id": f"{PREFIX[s]}-{len(nodes[s]) + 1}", "description": desc, "_rows": [rownum]}
                for (st, name) in [k for k in cols if k[0] == s]:
                    v = vals.get((st, name))
                    if name == "description" or v is None:
                        continue
                    if name == "indicators":
                        n["indicators"] = [{"name": x} for x in split_items(v)]
                    elif name == "evidence":
                        n["evidence"] = [{"description": x} for x in split_items(v)]
                    elif name == "output_kinds":
                        n["output_kinds"] = split_list(v)
                    else:
                        n[name] = v
                nodes[s].append(n)
                current[s] = n
            elif extra:
                warnings.append(f"Chain row {rownum}: {s} has values ({', '.join(k[1] for k in extra)}) but no description; they were ignored")
            elif current[s] is not None:
                current[s]["_rows"].append(rownum)
        # links along the row
        for a, b in zip(STAGES, STAGES[1:]):
            if current[a] and current[b]:
                ct = current[a].setdefault("contributes_to", [])
                if current[b]["id"] not in ct:
                    ct.append(current[b]["id"])
    if rows_used == 0:
        errors.append("Chain: no rows filled")

    # ---- stage checks
    for s in STAGES:
        if not nodes[s]:
            errors.append(f"Chain: no {s} described (at least one is required)")
    for n in nodes["input"]:
        if "kind" not in n:
            errors.append(f"Chain: input `{n['description'][:40]}` has no kind")
        elif L.get("input_kind") and n["kind"] not in L["input_kind"]:
            errors.append(f"Chain: input kind `{n['kind']}` is not in the list")
        n.pop("indicators", None); n.pop("evidence", None)
    for n in nodes["output"]:
        if not n.get("output_kinds"):
            errors.append(f"Chain: output `{n['description'][:40]}` has no output_kinds")
        for k in n.get("output_kinds", []):
            if k not in ("people", "artifacts", "relationships"):
                errors.append(f"Chain: output_kinds value `{k}` is not people, artifacts or relationships")
    for s, field, lst in [("outcome", "change_in", "change_in"), ("outcome", "impact_area", "impact_area"),
                          ("impact", "impact_area", "impact_area"), ("impact", "timeframe", "timeframe")]:
        for n in nodes[s]:
            if n.get(field) and L.get(lst) and n[field] not in L[lst]:
                errors.append(f"Chain: {s} {field} `{n[field]}` is not in the list")
    for a, b in zip(STAGES, STAGES[1:]):
        linked = {i for n in nodes[a] for i in n.get("contributes_to", [])}
        for n in nodes[b]:
            if n["id"] not in linked:
                warnings.append(f"Chain: {b} `{n['description'][:40]}` has no {a} leading to it")

    # ---- Indicator details: enrich by row #, stage and name
    if "Indicator details" in wb.sheetnames:
        ws = wb["Indicator details"]
        heads = {clean(ws.cell(4, c).value): c for c in range(1, ws.max_column + 1) if ws.cell(4, c).value}
        def g(r, h):
            for k, c in heads.items():
                if k and k.lower().startswith(h):
                    return clean(ws.cell(r, c).value)
        for r in range(5, ws.max_row + 1):
            rn, st, item, name = g(r, "row #"), g(r, "stage"), g(r, "item"), g(r, "name")
            if not any([rn, st, item, name]):
                continue
            st = (st or "").lower()
            cands = [n for n in nodes.get(st, []) if rn in n["_rows"] or str(rn) in map(str, n["_rows"])]
            if not cands:
                warnings.append(f"Indicator details row {r}: no {st or '?'} found in Chain row {rn}")
                continue
            n = cands[0]
            if item == "evidence":
                lst = n.setdefault("evidence", [])
                hit = next((e for e in lst if name and e["description"].lower() == name.lower()), None)
                if hit is None:
                    hit = {"description": name}; lst.append(hit)
                    if len(lst) > 1:
                        warnings.append(f"Indicator details row {r}: evidence `{(name or '')[:40]}` does not match a name in Chain row {rn}; added as extra evidence")
                if g(r, "indicator_ref"):
                    hit["indicator_ref"] = split_list(g(r, "indicator_ref"))
                for h, key in [("evidence_type", "type"), ("link", "link")] + [(a, a) for a in DATA_ATTRS] + [("limitations", "limitations")]:
                    if g(r, h): hit[key] = g(r, h)
                wrong = [h for h in ("id", "indicator_type", "unit", "catalog_ref") if g(r, h)]
                if wrong:
                    warnings.append(f"Indicator details row {r}: {', '.join(wrong)} filled on an evidence row; ignored (indicator columns)")
            else:
                lst = n.setdefault("indicators", [])
                hit = next((i for i in lst if name and i["name"].lower() == name.lower()), None)
                if hit is None:
                    hit = {"name": name}; lst.append(hit)
                    if len(lst) > 1:
                        warnings.append(f"Indicator details row {r}: indicator `{(name or '')[:40]}` does not match a name in Chain row {rn}; added as extra indicator")
                if g(r, "id"):
                    hit["id"] = g(r, "id")
                for h, key in [("indicator_type", "type"), ("unit", "unit"), ("limitations", "limitations"),
                               ("catalog_ref", "catalog_ref")] + [(a, a) for a in DATA_ATTRS]:
                    if g(r, h): hit[key] = g(r, h)
                ignored = [h for h in ("evidence_type", "link", "indicator_ref") if g(r, h)]
                if ignored:
                    warnings.append(f"Indicator details row {r}: {' and '.join(ignored)} filled on an indicator row; "
                                    "they belong to evidence and were ignored (add an evidence row for them)")

    # ---- 0.11: indicator ids, indicator_ref, data attributes on the evidence
    has_id_col = "Indicator details" in wb.sheetnames and any(
        str(wb["Indicator details"].cell(4, c).value or "").lower().startswith("id") for c in range(1, 30))
    seen, k = set(), 0
    for s in STAGES:
        for n in nodes[s]:
            for i in n.get("indicators", []):
                if not i.get("id"):
                    if has_id_col:
                        errors.append(f"{s} indicator `{i['name'][:40]}`: id missing; set it in sheet Indicator details")
                    k += 1
                    while f"ind-{k}" in seen:
                        k += 1
                    i["id"] = f"ind-{k}"
                if i["id"] in seen:
                    errors.append(f"{s} indicator `{i['name'][:40]}`: id `{i['id']}` used twice")
                seen.add(i["id"])
    if not has_id_col and seen:
        warnings.append("Indicator details has no id column (template before 0.11): indicator ids were generated "
                        "and their data attributes moved to evidence")
    for s in STAGES:
        for n in nodes[s]:
            ids = {i["id"] for i in n.get("indicators", [])}
            evs = n.setdefault("evidence", [])
            for e in evs:
                for ref in e.get("indicator_ref", []):
                    if ref not in ids:
                        errors.append(f"{s} evidence `{e['description'][:40]}`: indicator_ref `{ref}` is not an indicator of this {s}")
            for i in n.get("indicators", []):
                attrs = {a: i.pop(a) for a in DATA_ATTRS if i.get(a)}
                if not attrs:
                    continue
                e = next((e for e in evs if i["id"] in e.get("indicator_ref", [])
                          and all(e.get(a) in (None, v) for a, v in attrs.items())), None)
                src_l = str(attrs.get("data_source", "")).strip().lower()
                if e is None and src_l:
                    # an evidence named like the data source, without other data attributes, is the same evidence
                    e = next((e for e in evs if str(e.get("description", "")).strip().lower() == src_l
                              and all(e.get(a) in (None, v) for a, v in attrs.items())), None)
                    if e is not None:
                        e.setdefault("indicator_ref", []).append(i["id"])
                if e is None:
                    src = attrs.get("data_source") or f"Data for {i['name']}"
                    e = {"indicator_ref": [i["id"]], "description": src[:1].upper() + src[1:]}
                    evs.append(e)
                e.update(attrs)
            if not evs:
                n.pop("evidence")
            for i in n.get("indicators", []):
                order = ("id", "name", "type", "unit", "limitations", "catalog_ref")
                i.update({kk: i.pop(kk) for kk in order if kk in i})
            for e in evs:
                order = ("indicator_ref", "description", "type", "link") + DATA_ATTRS + ("limitations",)
                e.update({kk: e.pop(kk) for kk in order if kk in e})
                rest = {kk: e.pop(kk) for kk in list(e) if kk not in order}
                e.update(rest)

    n_ind = 0
    for s in STAGES:
        for n in nodes[s]:
            for e in n.get("evidence", []):
                if e.get("type") and L.get("evidence_type") and e["type"] not in L["evidence_type"]:
                    errors.append(f"{s} evidence `{e['description'][:40]}`: type `{e['type']}` is not one of "
                                  f"{', '.join(L['evidence_type'])} (one value only)")
                for key in ("collection_method", "availability", "effort"):
                    if e.get(key) and L.get(key) and e[key] not in L[key]:
                        errors.append(f"{s} evidence `{e['description'][:40]}`: {key} `{e[key]}` is not one of {', '.join(L[key])}")
            for i in n.get("indicators", []):
                n_ind += 1
                for key in ("name", "unit"):
                    text = re.sub(r"\([^()]*\)", "", str(i.get(key) or ""))
                    if key == "unit":
                        text = re.sub(r"\s?/\s?", " per ", text)  # a rate, not a second value
                    m = re.search(r"\s(and|plus|&)\s|\s?/\s?|;", text, re.I)
                    if m:
                        warnings.append(f"{s} indicator `{i['name'][:40]}` may measure more than one value "
                                        f"({key} contains `{m.group(0).strip()}`); one indicator = one value with one unit")
                        break
                if i.get("type") and L.get("indicator_type") and i["type"] not in L["indicator_type"]:
                    errors.append(f"{s} indicator `{i['name'][:40]}`: type `{i['type']}` is not one of {', '.join(L['indicator_type'])}")
                if "type" not in i:
                    errors.append(f"{s} indicator `{i['name'][:40]}`: type (quantitative/qualitative) missing; "
                                  "set it in sheet Indicator details (required for every indicator)")
            n.pop("_rows", None)
    pathway = {PLURAL[s]: nodes[s] for s in STAGES}
    return meta, ctx, pathway, errors, warnings


def main():
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(out, exist_ok=True)
    meta, ctx, pathway, errors, warnings = convert(src)
    doc = {"schema_version": S["version"], "service_activity_metadata": meta, "assessment_context": ctx, "pathway": pathway}
    base = re.sub(r"[^A-Za-z0-9_-]+", "_", str(meta.get("id") or os.path.splitext(os.path.basename(src))[0]))
    y = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100)
    open(os.path.join(out, base + ".yaml"), "w").write(y)
    counts = ", ".join(f"{len(v)} {k}" for k, v in pathway.items())
    rep = [f"# Check: {os.path.basename(src)}", "",
           f"**Result:** {'valid' if not errors else 'not valid'} · {len(errors)} errors · {len(warnings)} warnings",
           f"**Chain:** {counts}", "", "## Errors"] + [f"- {e}" for e in errors or ["none"]] + \
          ["", "## Warnings"] + [f"- {w}" for w in warnings or ["none"]]
    open(os.path.join(out, base + "_report.md"), "w").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    print("\n---\n" + y)


if __name__ == "__main__":
    main()
