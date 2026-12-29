"""Regenerate figures by running each entry's figures.py, in parallel.

    npm run figures                 everything
    npm run figures -- <slug>       one entry
    npm run figures -- examples     research/examples
"""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if os.environ.get("FIGURES_RUNNING"):
    sys.exit("The figure runner must not start itself.")
os.environ["FIGURES_RUNNING"] = "1"

ROOT = Path(__file__).resolve().parents[2]
# Name the sections. A wildcard would also match this file, which would then run itself
# without end; the check below is a second defence against that.
SECTIONS = ("writing", "notes", "papers", "projects")
targets = {
    f"{section}/{p.parent.name}": p
    for section in SECTIONS
    for folder in (ROOT / section, ROOT / "drafts" / section)
    for p in sorted(folder.glob("*/figures.py"))
}
targets["examples"] = ROOT / "research/examples/figures.py"

# An entry may be named by its slug alone, or as section/slug.
wanted = []
for name in sys.argv[1:] or targets:
    matches = [t for t in targets if name in (t, t.rsplit("/")[-1])]
    if not matches:
        sys.exit(f"No figures.py for {name}. Known: {', '.join(targets)}")
    wanted += matches


def run(name):
    return name, subprocess.run([sys.executable, targets[name]], capture_output=True, text=True)


failed = False
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
    for name, result in pool.map(run, wanted):
        print(name, result.stdout, sep="\n", end="")
        if result.returncode:
            failed = True
            print(result.stderr, file=sys.stderr)
sys.exit(failed)
