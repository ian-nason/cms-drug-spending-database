#!/usr/bin/env python3
"""Render sources-manifest.json (for --source-manifest) from plan.json."""
import json
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
plan = json.loads((REPO / "plan.json").read_text())
out = {
    "catalog": plan["catalog"],
    "landing": plan["landing_page"],
    
    "frozen_utc": plan["frozen_utc"],
    "files": {f["table"]: {
        "title": f["title"], "dataset_uuid": f["dataset_uuid"], "url": f["url"],
        "bytes": f["bytes"], "sha256": f["sha256"], "last_modified": f["last_modified"],
        "retrieved_utc": f["retrieved_utc"], "rows": f["rows"],
        "dictionary": f.get("dictionary_file_url") or f.get("dictionary_page"),
    } for f in plan["files"]},
    "raw_retained": "gzipped under sources/ in this repo (deterministic gzip, roundtrip-verified to the pinned sha256)",
}
(REPO / "evidence" / "sources-manifest.json").write_text(json.dumps(out, indent=1) + "\n")
print("wrote evidence/sources-manifest.json:", len(out["files"]), "files")
