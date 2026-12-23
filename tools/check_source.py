#!/usr/bin/env python3
"""Annual source check for cms-drug-spending (nothing runs automatically).

One GET of https://data.cms.gov/data.json, then compare the three drug-spending dashboard families
against plan.json: new vintages (CMS adds results each fall, rosters each
January, county files on a lag), vanished pinned URLs, and drift on pinned
records (modified date / distribution URL changes, e.g. a revised PY results
PUF). Findings are reported; extending coverage = refreeze plan.json and
rebuild.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
plan = json.loads((REPO / "plan.json").read_text())
pinned = {f["dataset_uuid"]: f for f in plan["files"]}
FAMILIES = {f["family_title"] for f in plan["files"]}

req = urllib.request.Request("https://data.cms.gov/data.json",
                             headers={"User-Agent": "public-data-check"})
with urllib.request.urlopen(req, timeout=120) as r:
    cat = json.load(r)

findings = []
seen = set()
for ds in cat["dataset"]:
    title = ds.get("title", "")
    fam = next((f for f in FAMILIES if title == f or title.startswith(f + " :")), None)
    if not fam:
        continue
    m = re.search(r"/dataset/([0-9a-f-]{36})/", ds.get("identifier", ""))
    uuid = m.group(1) if m else None
    seen.add(uuid)
    urls = [d.get("downloadURL") for d in ds.get("distribution", []) if d.get("downloadURL")]
    if uuid not in pinned:
        findings.append(f"NEW record: {title} ({uuid}) urls={urls}")
        continue
    p = pinned[uuid]
    if ds.get("modified") != p["catalog_modified"]:
        findings.append(f"MODIFIED {p['table']}: catalog modified {p['catalog_modified']} -> {ds.get('modified')}")
    if p["url"] not in urls:
        findings.append(f"URL DRIFT {p['table']}: pinned {p['url']} not in {urls}")

for uuid, p in pinned.items():
    if uuid not in seen:
        findings.append(f"VANISHED from catalog: {p['table']} ({uuid})")

if findings:
    print(f"{len(findings)} finding(s):")
    for f in findings:
        print(" -", f)
    sys.exit(2)
print(f"OK: all {len(pinned)} pinned records present and unchanged; no new family records.")
