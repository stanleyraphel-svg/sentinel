"""Metric governance: metrics.yml is complete, and from Day 20 every DAX measure is documented in it."""
import glob
import re
from pathlib import Path

import yaml

REQUIRED = {"name", "folder", "home_table", "definition", "dax"}       # every measure, chart helpers included
BUSINESS = REQUIRED | {"grain", "owner", "format"}                    # business metrics also need these
MEASURE = re.compile(r"^\s*measure\s+(?:'([^']+)'|(\S+))\s*=")


def metrics():
    return yaml.safe_load(Path("metrics/metrics.yml").read_text())


def tmdl_measures():
    """{measure name: has a /// description} from the model definition Fabric Git writes on Day 20."""
    found = {}
    for path in glob.glob("fabric/bi/**/definition/tables/*.tmdl", recursive=True):
        lines = Path(path).read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            m = MEASURE.match(line)
            if m:
                found[m.group(1) or m.group(2)] = i > 0 and lines[i - 1].strip().startswith("///")
    return found


def test_every_metric_is_complete():
    for m in metrics():
        need = REQUIRED if m.get("folder") == "Visual helpers" else BUSINESS
        assert need <= m.keys(), f"{m.get('name')} is missing {need - m.keys()}"


def test_names_are_unique():
    names = [m["name"] for m in metrics()]
    assert len(names) == len(set(names))


def test_model_matches_dictionary():
    found = tmdl_measures()
    if not found:                     # the model reaches Git on Day 20
        return
    documented = {m["name"] for m in metrics()}
    assert set(found) == documented, f"undocumented: {set(found) - documented}; missing: {documented - set(found)}"
    assert all(found.values()), f"no /// description: {[k for k, ok in found.items() if not ok]}"
