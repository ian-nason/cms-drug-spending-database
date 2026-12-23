#!/usr/bin/env python3
"""Upload the gzipped pinned source CSVs + plan.json to the HF release repo in
ONE commit (chained on the card commit), then verify every uploaded object at
the final revision by content identity (LFS sha256 / git blob OID).

Usage: python tools/upload_sources.py --parent <card_commit_sha>
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

from huggingface_hub import CommitOperationAdd, HfApi

REPO_DIR = Path(__file__).resolve().parent.parent
REPO_ID = "Nason/cms-drug-spending-database"


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def git_blob_oid(p: Path) -> str:
    data = p.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parent", required=True)
    args = ap.parse_args()

    api = HfApi()
    files = sorted((REPO_DIR / "sources").glob("*.csv.gz")) + [REPO_DIR / "plan.json"]
    assert len(files) == 4, len(files)
    local = {("sources/" + f.name if f.suffix == ".gz" else f.name): f for f in files}
    ops = [CommitOperationAdd(path_in_repo=rp, path_or_fileobj=str(p)) for rp, p in local.items()]
    info = api.create_commit(repo_id=REPO_ID, repo_type="dataset", operations=ops,
                             commit_message="Pinned gzipped source CSVs + frozen plan",
                             parent_commit=args.parent)
    rev = info.oid
    print("sources commit:", rev)

    paths = api.get_paths_info(REPO_ID, list(local), repo_type="dataset", revision=rev)
    byname = {p.path: p for p in paths}
    bad = []
    for rp, p in local.items():
        meta = byname.get(rp)
        if meta is None:
            bad.append((rp, "missing"))
            continue
        if meta.lfs:
            ok = meta.lfs.sha256 == sha256_file(p) and meta.lfs.size == p.stat().st_size
        else:
            ok = meta.blob_id == git_blob_oid(p) and meta.size == p.stat().st_size
        if not ok:
            bad.append((rp, "identity mismatch"))
    if bad:
        print("VERIFICATION FAILED:", bad)
        sys.exit(1)
    out = {"sources_commit": rev, "verified_objects": len(local),
           "verification": "exact identity (LFS sha256+size / git blob OID+size) at the final revision"}
    (REPO_DIR / "evidence" / "sources-verification.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
