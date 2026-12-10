"""Rebuild the Excel view of every example from its YAML.

Usage: python3 build_example_xlsx.py

The YAML files in references/examples/ are the master. Each example also gets an .xlsx with the
same name. It is written into the template version handed out to the participants
(references/examples/_participant_template_v0.9.xlsx), so it looks like the files people filled in.
If an example uses a value that this old template's lists do not offer (e.g. a type added later),
the current template (assets/impact_pathway_template.xlsx) is used instead, so every cell matches
the selection lists of the file it is in. Run this after changing an example YAML.
"""
import glob, os, subprocess, sys
import openpyxl, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, "..", "references", "examples")
OLD = os.path.join(EX, "_participant_template_v0.9.xlsx")
NEW = os.path.join(HERE, "..", "assets", "impact_pathway_template.xlsx")


def lists(path):
    ws = openpyxl.load_workbook(path, read_only=True)["Lists"]
    rows = list(ws.iter_rows(values_only=True))
    return {h: {r[i] for r in rows[1:] if r[i] is not None} for i, h in enumerate(rows[0]) if h}


def fits(doc, L):
    """True if every list value of the example is offered by the template's Lists sheet."""
    m = doc.get("service_activity_metadata") or {}
    c = doc.get("assessment_context") or {}
    pw = doc.get("pathway") or {}
    checks = [("category", m.get("category")), ("type", m.get("type")), ("timing", c.get("timing"))]
    checks += [("purpose", v) for v in c.get("purpose") or []]
    checks += [("stakeholders", v) for v in c.get("stakeholders") or []]
    checks += [("input_kind", n.get("kind")) for n in pw.get("inputs") or []]
    checks += [("change_in", n.get("change_in")) for n in pw.get("outcomes") or []]
    checks += [("timeframe", n.get("timeframe")) for n in pw.get("impacts") or []]
    checks += [("impact_area", n.get("impact_area")) for st in ("outcomes", "impacts") for n in pw.get(st) or []]
    for st in pw:
        for n in pw[st] or []:
            for i in n.get("indicators") or []:
                checks += [("indicator_type", i.get("type")), ("collection_method", i.get("collection_method")),
                           ("availability", i.get("availability")), ("effort", i.get("effort"))]
            checks += [("evidence_type", e.get("type")) for e in n.get("evidence") or []]
    miss = [(k, v) for k, v in checks if v and k in L and v not in L[k]]
    if len(c.get("purpose") or []) > 1:
        # the participant template has a one-value drop-down for purpose; it became a list later
        miss.append(("purpose", ", ".join(c["purpose"]) + " (more than one value)"))
    return miss


old_lists = lists(OLD)
for y in sorted(glob.glob(os.path.join(EX, "*.yaml"))):
    miss = fits(yaml.safe_load(open(y)), old_lists)
    base = NEW if miss else OLD
    out = y[:-5] + ".xlsx"
    r = subprocess.run([sys.executable, os.path.join(HERE, "yaml_to_template.py"), y, out, "--template", base],
                       capture_output=True, text=True)
    note = (" [current template; not in the participant template: "
            + ", ".join(f"{k}={v}" for k, v in miss) + "]") if miss else " [participant template v0.9]"
    print((r.stdout + r.stderr).strip() + note)
    if r.returncode:
        sys.exit(r.returncode)
