"""Rebuild the Excel view of every example from its YAML.

Usage: python3 build_example_xlsx.py

The YAML files in references/examples/ are the master. Each example also gets an .xlsx with the
same name, written into the current template (assets/impact_pathway_template.xlsx), so it shows
what a filled template looks like today. Run this after changing an example YAML or the template.
"""
import glob, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, "..", "references", "examples")
TEMPLATE = os.path.join(HERE, "..", "assets", "impact_pathway_template.xlsx")

for y in sorted(glob.glob(os.path.join(EX, "*.yaml"))):
    out = y[:-5] + ".xlsx"
    r = subprocess.run([sys.executable, os.path.join(HERE, "yaml_to_template.py"), y, out, "--template", TEMPLATE],
                       capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        sys.exit(r.returncode)
