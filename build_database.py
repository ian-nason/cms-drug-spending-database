#!/usr/bin/env python3
"""Build the cms-drug-spending DuckDB database.

Scope (frozen in ``plan.json``): the current edition of each of the three
public CMS drug-spending dashboard files (data.cms.gov publishes only the
latest edition of each in its catalog; each file carries a five-year window
of per-year columns):

* ``part_b``   - "Medicare Part B Spending by Drug": one row per HCPCS code
                 (billing code for drugs furnished by providers). Universe:
                 Medicare Part B fee-for-service drug claims.
* ``part_d``   - "Medicare Part D Spending by Drug": one row per brand x
                 generic x manufacturer (incl. an 'Overall' roll-up row per
                 drug). Universe: Medicare Part D prescription drug events,
                 gross covered drug costs (NOT net of DIR/rebates).
* ``medicaid`` - "Medicaid Spending by Drug": one row per brand x generic x
                 manufacturer (incl. 'Overall' rows). Universe: Medicaid
                 state drug utilization, amounts reimbursed (NOT net of
                 rebates); no beneficiary counts are published.

THE THREE PROGRAMS HAVE DIFFERENT UNIVERSES AND DENOMINATORS - never sum or
compare dollar totals across the three tables.

Faithful-copy rules: every source column stays VARCHAR under its exact
source name; blanks load as '' (never NULL); brand/generic/manufacturer
names are retained exactly as CMS publishes them ('*' = multiple names,
'**' = unavailable - markers, not data errors); nothing external is mapped
in. Row provenance ``source_edition``/``source_dataset_id`` appended.
The ``*_annual`` views unpivot the year-suffixed columns into one row per
drug per year - column NAMES are mapped (documented), values never change;
the dashboards' own cross-year change metrics stay in the wide base tables.

Per-file gates: pinned sha256/bytes; frozen row count in BOTH readers;
row multiset equality cell-for-cell; declared grain uniqueness; zero NULLs.

Usage:
  python build_database.py --workdir WORK [--downloads DIR] [--skip-gzip]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import duckdb
from datapond_build import (Checker, build_columns_table, connect,
                            ensure_metadata, export_dictionary)
from datapond_build.publish import detect_build_provenance

REPO = Path(__file__).resolve().parent
PLAN_PATH = REPO / "plan.json"
DB_NAME = "cms-drug-spending.duckdb"
DEFAULT_DOWNLOADS = Path("/home/inason/datapond-scratch/run-20261222-fable/cms-puf/downloads")

YEAR_COL = re.compile(r"^(.*)_(20\d{2})$")
NON_ID_PREFIX = re.compile(r"^(Chg_|CAGR_|Avg_DY)")

JOIN_HINTS = {
    "HCPCS_Cd": "HCPCS billing code (Part B only); joins other CMS files keyed on HCPCS",
    "Brnd_Name": "brand name as published by CMS ('*' multiple, '**' unavailable); part_d and medicaid tables share this spelling universe only loosely - match with care, never across programs for dollar comparisons",
    "Gnrc_Name": "generic name as published by CMS ('*' multiple, '**' unavailable)",
    "Mftr_Name": "manufacturer name; 'Overall' rows are per-drug roll-ups - never sum 'Overall' with per-manufacturer rows",
    "source_edition": "edition label; joins sources.edition",
    "source_dataset_id": "data.cms.gov dataset UUID; joins sources.dataset_uuid",
}

TABLE_DESC = {
    "part_b": ("Medicare Part B Spending by Drug dashboard file, exact VARCHAR copy. One row per HCPCS code: "
               "per-year total spending, dosage units, claims, beneficiaries, average spending per dosage "
               "unit/claim/beneficiary, outlier flag, plus ASP price and the dashboard's own change/CAGR metrics. "
               "Part B fee-for-service drug claims only - a different universe from part_d and medicaid; never sum across programs."),
    "part_d": ("Medicare Part D Spending by Drug dashboard file, exact VARCHAR copy. One row per brand x generic x "
               "manufacturer ('Overall' rows are per-drug roll-ups): per-year total (gross, NOT rebate-net) spending, "
               "dosage units, claims, beneficiaries, weighted average spending per dosage unit, per claim, per "
               "beneficiary, outlier flag, plus the dashboard's own change/CAGR metrics. A different universe from "
               "part_b and medicaid; never sum across programs."),
    "medicaid": ("Medicaid Spending by Drug dashboard file, exact VARCHAR copy. One row per brand x generic x "
                 "manufacturer ('Overall' rows are per-drug roll-ups): per-year total (amounts reimbursed, NOT "
                 "rebate-net) spending, dosage units, claims, weighted average spending per dosage unit and per claim, "
                 "outlier flag, plus the dashboard's own change/CAGR metrics. No beneficiary counts are published. "
                 "A different universe from part_b and part_d; never sum across programs."),
    "sources": "One row per pinned official CMS source file: catalog identity, download URL, SHA-256, bytes, HTTP Last-Modified, retrieval instant, catalog modified date, temporal coverage, row/column counts, data-dictionary links and universe note.",
}


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def quote(ident: str) -> str:
    return '"' + ident.replace('"', '""') + '"'


def normalize(col: str) -> str:
    c = col.strip().lower()
    c = re.sub(r"[^a-z0-9]+", "_", c)
    return c.strip("_")


def load_plan() -> dict:
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    files = plan["files"]
    assert len(files) == 3
    assert {f["table"] for f in files} == {"part_b", "part_d", "medicaid"}
    return plan


def _multiset_digest(rows) -> str:
    ser = sorted("\x1f".join(r) for r in rows)
    h = hashlib.sha256()
    for line in ser:
        h.update(line.encode("utf-8"))
        h.update(b"\x1e")
    return h.hexdigest()


def ingest_file(con, item: dict, downloads: Path, log) -> dict:
    table = item["table"]
    path = downloads / item["dataset_uuid"] / item["file"]
    size = path.stat().st_size
    digest = sha256_file(path)
    if size != item["bytes"] or digest != item["sha256"]:
        raise SystemExit(f"{table}: source identity mismatch bytes={size} sha256={digest}")

    header = item["header"]
    ncol = len(header)

    py_rows = 0
    with open(path, newline="", encoding=item["encoding"]) as fh:
        rd = csv.reader(fh)
        file_header = next(rd)
        if file_header != header:
            raise SystemExit(f"{table}: header drift vs frozen plan")
        py_cells = []
        for row in rd:
            if len(row) != ncol:
                raise SystemExit(f"{table}: ragged row at {py_rows + 1}")
            py_cells.append(row)
            py_rows += 1
    py_digest = _multiset_digest(py_cells)
    del py_cells

    scan_path = path
    tmp = None
    if item["encoding"] != "utf-8":
        tmp = path.parent / (item["file"] + ".utf8.tmp")
        tmp.write_text(path.read_text(encoding=item["encoding"]), encoding="utf-8")
        scan_path = tmp
    names = [f"c{i}" for i in range(ncol)]
    scan = (f"read_csv({str(scan_path)!r}, header=false, skip=1, all_varchar=true, "
            f"delim=',', quote='\"', escape='\"', "
            f"names=[{', '.join(repr(c) for c in names)}], "
            f"force_not_null=[{', '.join(repr(c) for c in names)}])")
    sel = ", ".join(f"{n} AS {quote(c)}" for n, c in zip(names, header))
    con.execute(f"DROP TABLE IF EXISTS {quote(table)}")
    con.execute(
        f"CREATE TABLE {quote(table)} AS SELECT {sel}, "
        f"{item['edition']!r} AS source_edition, {item['dataset_uuid']!r} AS source_dataset_id "
        f"FROM {scan}")
    if tmp:
        tmp.unlink()

    got = con.execute(f"SELECT count(*) FROM {quote(table)}").fetchone()[0]
    if got != item["rows"] or py_rows != item["rows"]:
        raise SystemExit(f"{table}: rows duckdb={got} python={py_rows} != plan {item['rows']}")

    collist = ", ".join(quote(c) for c in header)
    db_rows = con.execute(f"SELECT {collist} FROM {quote(table)}").fetchall()
    if any(any(c is None for c in r) for r in db_rows):
        raise SystemExit(f"{table}: NULL cell from DuckDB CSV load")
    db_digest = _multiset_digest(db_rows)
    del db_rows
    if db_digest != py_digest:
        raise SystemExit(f"{table}: cross-reader multiset mismatch")

    nullable = con.execute(
        "SELECT count(*) FROM " + quote(table) + " WHERE " +
        " OR ".join(f"{quote(c)} IS NULL" for c in header)).fetchone()[0]
    if nullable:
        raise SystemExit(f"{table}: {nullable} NULL source cells")

    grain_cols = item.get("grain")
    if grain_cols:
        k = ", ".join(quote(c) for c in grain_cols)
        dup = con.execute(f"SELECT count(*) FROM (SELECT {k} FROM {quote(table)} "
                          f"GROUP BY {k} HAVING count(*) > 1)").fetchone()[0]
        if dup:
            raise SystemExit(f"{table}: grain {grain_cols} not unique ({dup} dup keys)")

    norms = [normalize(c) for c in header]
    if len(set(norms)) != len(norms):
        raise SystemExit(f"{table}: normalized column collision")

    log(f"  {table}: {got:,} rows OK (grain={grain_cols})")
    return {"table": table, "rows": got, "sha256": digest, "bytes": size,
            "grain": grain_cols, "checked_utc": utcnow()}


def gzip_source(item: dict, downloads: Path, out_dir: Path) -> dict:
    src = downloads / item["dataset_uuid"] / item["file"]
    dst = out_dir / f"{item['table']}.csv.gz"
    with open(src, "rb") as fi, open(dst, "wb") as fo:
        gz = gzip.GzipFile(fileobj=fo, mode="wb", compresslevel=9, mtime=0)
        shutil.copyfileobj(fi, gz)
        gz.close()
    h = hashlib.sha256()
    with gzip.open(dst, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    if h.hexdigest() != item["sha256"]:
        raise SystemExit(f"{item['table']}: gzip roundtrip mismatch")
    return {"member": item["file"], "gz": dst.name, "gz_bytes": dst.stat().st_size,
            "gz_sha256": sha256_file(dst), "member_sha256": item["sha256"]}


def build_sources_table(con, plan: dict) -> None:
    con.execute("DROP TABLE IF EXISTS sources")
    con.execute("""
        CREATE TABLE sources (
          table_name VARCHAR, role VARCHAR, family_title VARCHAR, title VARCHAR,
          edition VARCHAR, dataset_uuid VARCHAR, url VARCHAR, source_file VARCHAR,
          bytes BIGINT, sha256 VARCHAR, last_modified VARCHAR, retrieved_utc VARCHAR,
          catalog_modified VARCHAR, catalog_temporal_start VARCHAR,
          catalog_temporal_end VARCHAR, encoding VARCHAR, rows BIGINT, cols INTEGER,
          dictionary_page VARCHAR, dictionary_file_url VARCHAR, landing_page VARCHAR,
          universe_note VARCHAR)""")
    for f in plan["files"]:
        con.execute("INSERT INTO sources VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
            f["table"], f["role"], f["family_title"], f["title"], f["edition"],
            f["dataset_uuid"], f["url"], f["file"], f["bytes"], f["sha256"],
            f["last_modified"], f["retrieved_utc"], f["catalog_modified"],
            f["catalog_temporal_start"], f["catalog_temporal_end"], f["encoding"],
            f["rows"], f["cols"], f.get("dictionary_page"), f.get("dictionary_file_url"),
            f.get("landing_page"), f.get("universe_note")])


def annual_view_sql(item: dict, view: str) -> str:
    """Unpivot year-suffixed columns: one branch per year, names mapped,
    values untouched. Id columns = non-year, non-change-metric columns."""
    header = item["header"]
    years = sorted({m.group(2) for c in header if (m := YEAR_COL.match(c))})
    id_cols = [c for c in header if not YEAR_COL.match(c) and not NON_ID_PREFIX.match(c)]
    branches = []
    for y in years:
        sel = [f"{quote(c)} AS {quote(normalize(c))}" for c in id_cols]
        sel.append(f"'{y}' AS year")
        for c in header:
            m = YEAR_COL.match(c)
            if m and m.group(2) == y:
                sel.append(f"{quote(c)} AS {quote(normalize(m.group(1)))}")
        sel.append("source_edition")
        branches.append("SELECT " + ", ".join(sel) + f" FROM {quote(item['table'])}")
    inner = "\nUNION ALL BY NAME\n".join(branches)
    return f"CREATE VIEW {view} AS SELECT * FROM (\n{inner}\n)"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--downloads", default=str(DEFAULT_DOWNLOADS))
    ap.add_argument("--skip-gzip", action="store_true")
    args = ap.parse_args()

    workdir = Path(args.workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    downloads = Path(args.downloads)
    logf = open(workdir / "build.log", "a")

    def log(msg: str) -> None:
        line = f"{utcnow()} {msg}"
        print(line, flush=True)
        logf.write(line + "\n")
        logf.flush()

    plan = load_plan()
    db_path = workdir / DB_NAME
    con = connect(db_path, fresh=True, memory_limit="2GB", threads=2,
                  temp_dir=workdir / "duckdb_tmp")

    log(f"build start: {len(plan['files'])} files -> {db_path}")
    receipts = []
    gzips = []
    for item in plan["files"]:
        receipts.append(ingest_file(con, item, downloads, log))
        if not args.skip_gzip:
            gzips.append(gzip_source(item, downloads, REPO / "sources"))

    build_sources_table(con, plan)
    assert con.execute("SELECT count(*) FROM sources").fetchone()[0] == 3

    views = []
    for item in plan["files"]:
        view = f"{item['table']}_annual"
        views.append(view)
        con.execute(f"DROP VIEW IF EXISTS {view}")
        con.execute(annual_view_sql(item, view))
        years = sorted({m.group(2) for c in item["header"] if (m := YEAR_COL.match(c))})
        v = con.execute(f"SELECT count(*) FROM {view}").fetchone()[0]
        expect = item["rows"] * len(years)
        if v != expect:
            raise SystemExit(f"view {view}: {v} != {expect}")
        log(f"  view {view}: {v:,} rows ({len(years)} years x {item['rows']})")

    descriptions = dict(TABLE_DESC)
    ensure_metadata(con, descriptions=descriptions,
                    source_url=plan["landing_page"],
                    license="United States government work (public domain)",
                    replace=True)
    build_columns_table(con, join_hints=JOIN_HINTS, quiet=True)
    export_dictionary(con, REPO / "DICTIONARY.md",
                      title="cms-drug-spending data dictionary",
                      intro=[
                          "Source: [CMS Medicare & Medicaid Spending by Drug dashboards](" + plan["landing_page"] + ")",
                          "All source columns are exact VARCHAR copies. Brand/generic/manufacturer names are the "
                          "official published values ('*' = multiple names for the code, '**' = name unavailable; "
                          "'Overall' manufacturer rows are per-drug roll-ups - never sum them with per-manufacturer rows). "
                          "part_b (Part B FFS claims, per HCPCS), part_d (Part D gross covered drug costs, NOT net of "
                          "rebates/DIR) and medicaid (Medicaid amounts reimbursed, NOT net of rebates; no beneficiary "
                          "counts) have DIFFERENT universes and denominators - never sum or compare across the three. "
                          "The *_annual views unpivot year columns (names mapped, values untouched); the dashboards' own "
                          "change/CAGR/ASP metrics stay in the wide base tables.",
                      ])

    ck = Checker("cms-drug-spending build gates")
    ck.query(con, "3 source files in sources", "SELECT count(*) FROM sources", lambda n: n == 3)
    for c in plan["controls"]:
        ck.query(con, c["name"], c["sql"], (lambda want: (lambda n: n == want))(c["want"]))
    ck.report()
    ck.exit_if_failed()

    con.close()

    receipt = {
        "plan_frozen_utc": plan["frozen_utc"],
        "db": DB_NAME,
        "db_bytes": db_path.stat().st_size,
        "db_sha256": sha256_file(db_path),
        "tables": receipts,
        "gzip_sources": gzips,
        "build": detect_build_provenance("python build_database.py"),
        "duckdb": duckdb.__version__,
    }
    (REPO / "evidence" / "build-receipt.json").write_text(json.dumps(receipt, indent=1) + "\n")
    log(f"DONE db={db_path} bytes={receipt['db_bytes']} sha256={receipt['db_sha256']}")


if __name__ == "__main__":
    main()
