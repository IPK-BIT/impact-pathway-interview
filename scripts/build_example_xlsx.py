"""Rebuild the Excel view of every example from its YAML.

Usage: python3 build_example_xlsx.py

The YAML files in references/examples/ are the master. Each example also gets an .xlsx with the
same name, written into the template version that was handed out to the participants
(references/examples/_participant_template_v0.9.xlsx), so it looks like the files people filled in.
Run this after changing an example YAML.
"""
import glob, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
EX = os.path.join(HERE, "..", "references", "examples")
BASE = os.path.join(EX, "_participant_template_v0.9.xlsx")

for y in sorted(glob.glob(os.path.join(EX, "*.yaml"))):
    out = y[:-5] + ".xlsx"
    r = subprocess.run([sys.executable, os.path.join(HERE, "yaml_to_template.py"), y, out, "--template", BASE],
                       capture_output=True, text=True)
    print((r.stdout + r.stderr).strip())
    if r.returncode:
        sys.exit(r.returncode)
