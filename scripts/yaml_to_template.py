"""Fill the Excel entry template from a pathway YAML file (the reverse of convert_template.py).

Usage: python3 yaml_to_template.py pathway.yaml [out.xlsx] [--template template.xlsx]

- Sheet Pathway: metadata and assessment context go into column G.
- Sheet Chain: one row per path through the pathway; a cell stays empty when it is the same as in the row above.
- Sheet Indicator details: one row for every indicator or evidence that has more than a name.
The default template is ../assets/impact_pathway_template.xlsx. Example rows in the template are removed.
Prints warnings for anything the row layout cannot express exactly.
"""
import argparse, copy, os, re, sys
import openpyxl, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
MISSING = []
DEFAULT_TEMPLATE = os.path.join(HERE, "..", "assets", "impact_pathway_template.xlsx")
STAGES = ["input", "activity", "output", "outcome", "impact"]
PLURAL = ["inputs", "activities", "outputs", "outcomes", "impacts"]
PREFIX = ["in", "act", "out", "oc", "im"]
ALIAS = {"measured by": "indicators", "output_kind": "output_kinds", "impact_area (low priority)": "impact_area"}
KIND_ORDER = ["people", "artifacts", "relationships"]
IND_ATTRS = [("id", "id"), ("type", "indicator_type"), ("unit", "unit"), ("catalog_ref", "catalog_ref"),
             ("limitations", "limitations")]
EV_ATTRS = [("indicator_ref", "indicator_ref"), ("type", "evidence_type"), ("link", "link"),
            ("data_source", "data_source"), ("collection_method", "collection_method"),
            ("availability", "availability"), ("effort", "effort"), ("limitations", "limitations")]
warnings = []


def one_line(v):
    """Indicator and evidence texts share one cell, separated by ';'. A ';' inside parentheses is
    kept (the conversion does not split there); one outside becomes ','. No line breaks."""
    out, depth = "", 0
    for ch in re.sub(r"\s+", " ", str(v)).strip():
        if ch in "([":
            depth += 1
        elif ch in ")]" and depth:
            depth -= 1
        out += "," if ch == ";" and depth == 0 else ch
    return out


def load_graph(doc):
    pw = doc.get("pathway") or {}
    nodes = [[] for _ in STAGES]          # per stage: list of node dicts with a unique key
    byid = {}
    for s, plural in enumerate(PLURAL):
        for n, node in enumerate(pw.get(plural) or [], 1):
            node = dict(node)
            node["_stage"] = s
            if not node.get("id"):
                MISSING.append(f"{plural} `{str(node.get('description', '?'))[:40]}`")
            node["_id"] = str(node.get("id") or f"{PREFIX[s]}-{n}")
            node["_key"] = (s, node["_id"])
            if node["_key"] in byid:
                warnings.append(f"{plural}: id `{node['_id']}` is used twice; the second entry is ignored")
                continue
            byid[node["_key"]] = node
            nodes[s].append(node)
    succ = {n["_key"]: [] for s in nodes for n in s}
    pred = {n["_key"]: [] for s in nodes for n in s}
    for s in range(len(STAGES) - 1):
        found = False
        for n in nodes[s]:
            for t in n.get("contributes_to") or []:
                k = (s + 1, str(t))
                if k not in byid:
                    warnings.append(f"{PLURAL[s]} `{n['_id']}`: contributes_to `{t}` is not an id in {PLURAL[s + 1]}; ignored")
                    continue
                found = True
                if k not in succ[n["_key"]]:
                    succ[n["_key"]].append(k); pred[k].append(n["_key"])
        if not found and nodes[s] and nodes[s + 1]:
            warnings.append(f"No contributes_to between {PLURAL[s]} and {PLURAL[s + 1]}; linked in order, please check")
            a, b = nodes[s], nodes[s + 1]
            for i in range(max(len(a), len(b))):
                x, y = a[min(i, len(a) - 1)]["_key"], b[min(i, len(b) - 1)]["_key"]
                if y not in succ[x]:
                    succ[x].append(y); pred[y].append(x)
    return nodes, byid, succ, pred


def build_paths(nodes, byid, succ, pred):
    """Return rows: each row is a path {stage: node key} through the pathway; together they cover every link."""
    order = {k: i for s in nodes for i, k in enumerate(n["_key"] for n in s)}
    covered, paths = set(), []

    def pick(cands, stage, prev):
        fresh = [c for c in cands if c not in covered]
        if fresh:
            return fresh[0]
        if prev and prev.get(stage) in cands:
            return prev[stage]
        return cands[0]

    for s in range(len(STAGES) - 1):
        for n in nodes[s]:
            for b in succ[n["_key"]]:
                a = n["_key"]
                if (a, b) in covered:
                    continue
                prev = paths[-1] if paths else None
                path = {s: a, s + 1: b}
                cur = b
                while cur[0] < len(STAGES) - 1 and succ[cur]:
                    cur = pick(succ[cur], cur[0] + 1, prev); path[cur[0]] = cur
                cur = a
                while cur[0] > 0 and pred[cur]:
                    cur = pick(pred[cur], cur[0] - 1, prev); path[cur[0]] = cur
                for t in range(len(STAGES) - 1):
                    if t in path and t + 1 in path:
                        covered.add((path[t], path[t + 1]))
                paths.append(path)
    used = {k for p in paths for k in p.values()}
    for s in nodes:
        for n in s:
            if n["_key"] not in used:
                paths.append({n["_key"][0]: n["_key"]})
                warnings.append(f"{PLURAL[n['_key'][0]]} `{n['_id']}` has no links; in the template it is linked to the neighbouring entries of its row")

    def repeats(ps):
        seen, bad, last = set(), 0, {}
        for p in ps:
            for st, k in p.items():
                if last.get(st) != k:
                    if k in seen:
                        bad += 1
                    seen.add(k)
                last[st] = k
        return bad

    def lex(p):
        return tuple(order[p[s]] if s in p else -1 for s in range(len(STAGES)))

    cand1 = sorted(paths, key=lex)
    cand2, rest = [paths[0]], paths[1:]
    while rest:
        nxt = max(rest, key=lambda q: sum(1 for st, k in q.items() if cand2[-1].get(st) == k))
        rest.remove(nxt); cand2.append(nxt)
    return min((cand1, cand2), key=repeats)


def find_header(ws):
    for r in range(1, 15):
        if str(ws.cell(r, 1).value).strip() == "#":
            return r
    raise SystemExit("Chain sheet: header row with '#' not found")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("yaml"); ap.add_argument("out", nargs="?"); ap.add_argument("--template", default=DEFAULT_TEMPLATE)
    a = ap.parse_args()
    doc = yaml.safe_load(open(a.yaml)) or {}
    import json
    cur = json.load(open(os.path.join(HERE, "..", "references", "schema.json")))["version"]
    if doc.get("schema_version") != cur:
        sys.exit(f"{a.yaml} has schema_version {doc.get('schema_version')!r}, the template is {cur}. "
                 f"Run first: python3 scripts/migrate.py {a.yaml}")
    meta, ctx = doc.get("service_activity_metadata") or {}, doc.get("assessment_context") or {}
    nodes, byid, succ, pred = load_graph(doc)
    if MISSING:
        sys.exit("ERROR id missing on " + str(len(MISSING)) + " entries (every pathway entry needs an id):\n  "
                 + "\n  ".join(MISSING) + "\nAdd the ids, or run python3 scripts/migrate.py on a copy.")
    if not any(nodes):
        raise SystemExit("No pathway entries found in the YAML file")
    paths = build_paths(nodes, byid, succ, pred)

    wb = openpyxl.load_workbook(a.template)

    # ---- Pathway: field name in column B, value in column G
    ws = wb["Pathway"]
    for r in range(5, ws.max_row + 1):
        field = ws.cell(r, 2).value
        if not field:
            continue
        ws.cell(r, 7).value = None
        v = meta.get(field, ctx.get(field))
        if isinstance(v, list):
            v = ("; " if field == "key_actors" else ", ").join(str(x) for x in v)
        if v not in (None, ""):
            ws.cell(r, 7).value = v

    # ---- Chain
    ch = wb["Chain"]
    hdr = find_header(ch)
    cols, stage = {}, None
    for c in range(2, ch.max_column + 1):
        s = ch.cell(hdr - 1, c).value
        if s and str(s).strip().lower() in STAGES:
            stage = str(s).strip().lower()
        name = ch.cell(hdr, c).value
        if stage and name and str(name).strip().lower() != "check":
            cols[(stage, ALIAS.get(str(name).strip().lower(), str(name).strip().lower()))] = c
    first, last = hdr + 1, hdr + 1
    while ch.cell(last + 1, 1).value not in (None, ""):
        last += 1
    cap = last - first + 1
    if len(paths) > cap:
        raise SystemExit(f"The pathway needs {len(paths)} rows, the template has {cap}. Extend the Chain sheet first.")
    ex_fill = ch.cell(first, 2).fill.fgColor.rgb
    ref = next((r for r in range(first, last + 1) if ch.cell(r, 2).fill.fgColor.rgb != ex_fill), None)
    for r in range(first, last + 1):
        for c in range(2, max(cols.values()) + 1):
            cell = ch.cell(r, c)
            if ref and ch.cell(r, 2).fill.fgColor.rgb == ex_fill:
                cell._style = copy.copy(ch.cell(ref, c)._style)
            cell.value = None

    from collections import Counter
    cnt = Counter()
    for p in paths:
        for t in range(len(STAGES) - 1):
            if t in p and t + 1 in p:
                cnt[(p[t], p[t + 1])] += 1
    rowof, eff, dups = {}, {}, 0
    for i, path in enumerate(paths):
        r = first + i
        nxt = dict(eff)
        nxt.update(path)
        skip = {s for s, key in path.items() if eff.get(s) == key}
        for s in sorted(path):
            key = path[s]
            if s in skip or key not in rowof or eff.get(s) is None:
                continue
            # the entry was written in an earlier row: keep the one above if that stays correct
            lost = [(path[t], path[t + 1]) for t in (s - 1, s) if t in path and t + 1 in path]
            test = dict(nxt); test[s] = eff[s]
            real = all(t not in test or t + 1 not in test or test[t + 1] in succ[test[t]] for t in (s - 1, s))
            if real and all(cnt[e] >= 2 for e in lost):
                for e in lost:
                    cnt[e] -= 1
                nxt = test; skip.add(s)
        for s, key in path.items():
            if s in skip:
                continue
            node = byid[key]
            dup = key in rowof
            if dup:
                dups += 1
            else:
                rowof[key] = ch.cell(r, 1).value
            st = STAGES[s]
            ch.cell(r, cols[(st, "description")]).value = node.get("description")
            for fld in ("kind", "change_in", "impact_area", "timeframe"):
                if node.get(fld) is not None and (st, fld) in cols:
                    ch.cell(r, cols[(st, fld)]).value = node[fld]
            if node.get("output_kinds") and (st, "output_kinds") in cols:
                ks = sorted(node["output_kinds"], key=lambda k: KIND_ORDER.index(k) if k in KIND_ORDER else 9)
                ch.cell(r, cols[(st, "output_kinds")]).value = ", ".join(ks)
            # a duplicate carries description and attributes only; indicators and evidence stay
            # with the first occurrence, which also gets the rows in Indicator details
            if not dup and node.get("indicators") and (st, "indicators") in cols:
                ch.cell(r, cols[(st, "indicators")]).value = "; ".join(one_line(i.get("name", "")) for i in node["indicators"])
            if not dup and node.get("evidence") and (st, "evidence") in cols:
                ch.cell(r, cols[(st, "evidence")]).value = "; ".join(one_line(e.get("description", "")) for e in node["evidence"])
        eff = nxt
    if dups:
        warnings.append(f"{dups} entries are written twice because one row cannot hold all their links; convert_template.py treats rows with the same description as one entry")
    if nodes[0] and any(n.get("indicators") or n.get("evidence") for n in nodes[0]):
        warnings.append("Inputs carry no indicators or evidence; those were left out")

    # ---- Indicator details
    dt = wb["Indicator details"]
    dh = next((r for r in range(1, 10) if str(dt.cell(r, 1).value or "").lower().startswith("row #")), 4)
    heads = {str(dt.cell(dh, c).value or "").lower().rstrip(" *"): c for c in range(1, dt.max_column + 1)}
    def col(prefix):
        return next(c for h, c in heads.items() if h.startswith(prefix))
    d_first = dh + 1
    d_ex = dt.cell(d_first, 1).fill.fgColor.rgb
    d_ref = next((r for r in range(d_first, d_first + 12) if dt.cell(r, 1).fill.fgColor.rgb != d_ex), None)
    for r in range(d_first, min(dt.max_row, 60) + 1):
        for c in range(1, col("check")):
            cell = dt.cell(r, c)
            if d_ref and dt.cell(r, 1).fill.fgColor.rgb == d_ex:
                cell._style = copy.copy(dt.cell(d_ref, c)._style)
            cell.value = None
    r = d_first
    for s, plural in enumerate(PLURAL):
        for node in nodes[s]:
            if s == 0:
                continue
            for item, objs, attrs, namekey in (("indicator", node.get("indicators") or [], IND_ATTRS, "name"),
                                               ("evidence", node.get("evidence") or [], EV_ATTRS, "description")):
                for obj in objs:
                    if not any(obj.get(k) for k, _ in attrs):
                        continue
                    dt.cell(r, col("row #")).value = rowof.get(node["_key"])
                    dt.cell(r, col("stage")).value = STAGES[s]
                    dt.cell(r, col("item")).value = item
                    dt.cell(r, col("name")).value = one_line(obj.get(namekey, ""))
                    for k, h in attrs:
                        if obj.get(k) not in (None, "", []):
                            v = obj[k]
                            dt.cell(r, col(h)).value = ", ".join(map(str, v)) if isinstance(v, list) else v
                    r += 1

    out = a.out or re.sub(r"[^A-Za-z0-9_-]+", "_", str(meta.get("id") or "pathway")) + "_template.xlsx"
    wb.save(out)
    print(f"Wrote {out}: {len(paths)} chain rows, {r - d_first} detail rows")
    for w in dict.fromkeys(warnings):
        print("WARNING", w)


if __name__ == "__main__":
    main()
