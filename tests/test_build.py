import csv
import hashlib
import json
import sys
from pathlib import Path

import duckdb
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import build_database as bd  # noqa: E402

PLAN = json.loads((REPO / "plan.json").read_text())


def test_plan_integrity():
    files = PLAN["files"]
    assert len(files) == 3
    assert [f["table"] for f in files] == ["part_b", "part_d", "medicaid"]
    assert PLAN["total_rows"] == sum(f["rows"] for f in files)
    for f in files:
        assert f["grain"], f["table"]
        assert all(g in f["header"] for g in f["grain"])
        assert "never sum across programs" in f["universe_note"]


def test_part_b_grain_is_hcpcs():
    f = next(f for f in PLAN["files"] if f["table"] == "part_b")
    assert f["grain"] == ["HCPCS_Cd"]


def test_annual_view_sql_unpivots_each_year_once():
    for f in PLAN["files"]:
        sql = bd.annual_view_sql(f, f["table"] + "_annual")
        years = sorted({m.group(2) for c in f["header"] if (m := bd.YEAR_COL.match(c))})
        assert len(years) >= 5
        for y in years:
            assert f"'{y}' AS year" in sql
        # change metrics stay out of the annual views
        assert "chg_" not in sql.lower().replace("avg_spnd", "")
        assert "cagr" not in sql.lower()


def _plan_item(tmp_path, rows, header=("HCPCS_Cd", "Brnd_Name", "Tot_Spndng_2024"),
               grain=("HCPCS_Cd",)):
    path = tmp_path / "t.csv"
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    data = path.read_bytes()
    item = {
        "table": "part_b", "role": "dsd_ptb", "edition": "9999-01-01",
        "dataset_uuid": "fixture-uuid", "file": "t.csv",
        "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "rows": len(rows), "cols": len(header), "header": list(header),
        "encoding": "utf-8", "grain": list(grain),
    }
    d = tmp_path / "fixture-uuid"
    d.mkdir()
    (d / "t.csv").write_bytes(data)
    return item, tmp_path


def test_fixture_ingest_preserves_blanks_and_star_markers(tmp_path):
    item, downloads = _plan_item(
        tmp_path, [["J0135", "*", ""], ["J0137", "**", "0"], ["J9999", "Humira", "1234.56"]])
    con = duckdb.connect()
    rec = bd.ingest_file(con, item, downloads, lambda m: None)
    assert rec["rows"] == 3
    got = con.execute('SELECT "HCPCS_Cd", "Brnd_Name", "Tot_Spndng_2024" FROM "part_b" ORDER BY 1').fetchall()
    assert got == [("J0135", "*", ""), ("J0137", "**", "0"), ("J9999", "Humira", "1234.56")]


def test_fixture_duplicate_grain_rejected(tmp_path):
    item, downloads = _plan_item(tmp_path, [["J0135", "a", "1"], ["J0135", "b", "2"]])
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)


def test_fixture_identity_mismatch_rejected(tmp_path):
    item, downloads = _plan_item(tmp_path, [["J0135", "a", "1"]])
    item["sha256"] = "0" * 64
    con = duckdb.connect()
    with pytest.raises(SystemExit):
        bd.ingest_file(con, item, downloads, lambda m: None)
