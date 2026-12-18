"""make dictionary: write docs/metric_dictionary.md from metrics/metrics.yml."""
from pathlib import Path

import yaml

rows = [m for m in yaml.safe_load(Path("metrics/metrics.yml").read_text()) if m["folder"] != "Visual helpers"]
lines = ["# Metric dictionary", "", "Generated from metrics/metrics.yml. Do not edit by hand.", "",
         "| Measure | Folder | Definition | Grain | Owner |", "| --- | --- | --- | --- | --- |"]
lines += [f"| {m['name']} | {m['folder']} | {m['definition']} | {m['grain']} | {m['owner']} |" for m in rows]
Path("docs/metric_dictionary.md").write_text("\n".join(lines) + "\n")
print(f"{len(rows)} metrics written")
