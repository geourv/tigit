#!/usr/bin/env python3
"""Check chapter 1 raw inputs and workbook without generating anything."""

from __future__ import annotations

import argparse
import json
import os
import struct

from openpyxl import load_workbook


from practice_paths import project_root
from preparar import (
    confined, read_territory_case, TERRITORY_INDICATORS,
    TERRITORY_EXTRA_INDICATORS, TERRITORY_METADATA_FIELDS,
)

PROJECT_ROOT = project_root()
RAW_DIR = PROJECT_ROOT / "data" / "raw"
WORKBOOK = PROJECT_ROOT / "data" / "processed" / "tigit-01-preparacio-dades-teaching.xlsx"


def dbf_keys(data: bytes, key: str, county: str) -> set[str]:
    """Read original attribute key bytes only; not a geometry/native-GIS check."""
    assert len(data) >= 33
    count = struct.unpack_from("<I", data, 4)[0]
    header, length = struct.unpack_from("<HH", data, 8)
    assert header >= 33 and length > 1 and len(data) >= header + count * length
    fields, offset = {}, 1
    for index in range(32, header - 1, 32):
        if data[index] == 13:
            break
        raw = data[index:index + 32]
        assert len(raw) == 32
        name = raw[:11].split(b"\x00")[0].decode("ascii")
        fields[name] = (chr(raw[11]), raw[16], offset)
        offset += raw[16]
    assert offset == length
    assert key in {"CODIMUNI", "CODICOMAR"}
    assert fields[key][:2] == ("C", 6 if key == "CODIMUNI" else 2)
    assert fields["CODICOMAR"][:2] == ("C", 2)
    selected, all_keys = [], []
    for index in range(count):
        record = data[header + index * length:header + (index + 1) * length]
        if record[:1] == b"*":
            continue
        _, width, start = fields[key]
        value = record[start:start + width].decode("ascii").strip()
        assert len(value) == width and value.isdigit()
        all_keys.append(value)
        _, county_width, county_start = fields["CODICOMAR"]
        county_value = record[county_start:county_start + county_width].decode("ascii").strip()
        if county_value == county:
            selected.append(value)
    assert len(all_keys) == len(set(all_keys)), "Original DBF keys are not unique"
    return set(selected)


def check_territory() -> None:
    metadata = json.loads((PROJECT_ROOT / "run-inputs.json").read_bytes())
    if metadata.get("territory_inputs") != "data/raw/territory":
        raise ValueError("Not an explicit territorial input run")
    root = confined(PROJECT_ROOT, metadata["territory_inputs"])
    case = read_territory_case(root)
    path = PROJECT_ROOT / "data/processed/tigit-01-preparacio-dades.xlsx"
    workbook = load_workbook(path, data_only=False)
    try:
        assert {"project", "sources", "Fonts", "Metadades", "Indicadors", "Periodes",
                "Cobertura", "municipal", "checks"}.issubset(workbook.sheetnames)
        territory = case["territory"]
        properties = {row[0]: row[1] for row in workbook["Metadades"].iter_rows(min_row=2, values_only=True)}
        assert properties["municipality_code"] == territory["municipality_code"]
        assert properties["county_code"] == territory["county_code"]
        assert isinstance(properties["municipality_code"], str) and len(properties["municipality_code"]) == 6
        assert isinstance(properties["county_code"], str) and len(properties["county_code"]) == 2
        assert properties["recipient"] == territory["role"]
        assert properties["statistical_period"] == case["period"]
        assert properties["surface_period"] == case["surface_period"]
        assert properties["geometry_date"] == case["geometry_date"]
        assert properties["crs"] == "EPSG:25831"
        for table in case["tables"]:
            sheet = workbook[table["sheet"]]
            assert [cell.value for cell in sheet[1]] == table["fields"]
            assert sheet.max_row == len(table["rows"]) + 1
            key_column = table["fields"].index(table["key"]) + 1
            for row_number, expected in enumerate(table["rows"], 2):
                for column, field in enumerate(table["fields"], 1):
                    cell = sheet.cell(row_number, column)
                    assert ("" if cell.value is None else str(cell.value)) == expected[field], (table["path"], row_number, field)
                    assert cell.data_type != "f", "Raw source text must not become a formula"
                    if field in {"Codi", "Codi comarca", "MUN", "COM", "CODIMUNI", "CODICOMAR"}:
                        assert isinstance(cell.value, str) and cell.number_format == "@"
                assert sheet.cell(row_number, key_column).value == expected[table["key"]]
        fonts = workbook["Fonts"]
        assert tuple(cell.value for cell in fonts[1]) == TERRITORY_METADATA_FIELDS
        assert fonts.max_row == len(case["metadata"]) + 1
        for row_number, source in enumerate(case["metadata"], 2):
            for column, field in enumerate(TERRITORY_METADATA_FIELDS, 1):
                expected = source[field]
                if field in {"fitxer_local", "original_local_staging"}:
                    target = confined(root, expected)
                    expected = os.path.relpath(target, path.parent).replace(os.sep, "/")
                    assert (path.parent / expected).resolve().is_relative_to(PROJECT_ROOT)
                    assert (path.parent / expected).is_file()
                cell = fonts.cell(row_number, column)
                assert cell.value == expected
                if field in {"url_pagina_oficial", "url_descarrega_real", "url_llicencia",
                             "fitxer_local", "original_local_staging"}:
                    assert cell.hyperlink and cell.hyperlink.target == expected
        assert [tuple(row[:3]) for row in workbook["Indicadors"].iter_rows(min_row=2, values_only=True)] == [
            *TERRITORY_INDICATORS, *TERRITORY_EXTRA_INDICATORS,
        ]
        periods = {row[0]: row for row in workbook["Periodes"].iter_rows(min_row=2, values_only=True)}
        coverage = {row[0]: row for row in workbook["Cobertura"].iter_rows(min_row=2, values_only=True)}
        for table in case["tables"]:
            assert periods[table["sheet"]][1:3] == (table["level"], table["period"])
            if "coverage_status" in table["fields"]:
                keys = {row[table["key"]] for row in table["rows"]}
                missing = {row[table["key"]] for row in table["rows"] if row["coverage_status"] != "published"}
                observed = coverage[table["sheet"]]
                assert observed[1:3] == (len(keys), len(keys - missing))
                assert (observed[3] or "") == "; ".join(sorted(missing))
                assert observed[4] == sum(row["value"] == "" and row["coverage_status"] == "published"
                                          for row in table["rows"])
        municipal_codes = {row[0].value for row in workbook["municipal"].iter_rows(min_row=2)}
        for source in case["metadata"]:
            if source["fitxer_local"].endswith(".shp"):
                value = source["fitxer_local"][:-4] + ".dbf"
                key = source["clau_unio"]
                expected = {territory["county_code"]} if key == "CODICOMAR" else municipal_codes
                assert dbf_keys(case["files"][value], key, territory["county_code"]) == expected
        assert workbook["municipal"].max_row == territory["municipality_count"] + 1
        for row in workbook["municipal"].iter_rows(min_row=2):
            assert isinstance(row[0].value, str) and len(row[0].value) == 6 and row[0].number_format == "@"
            assert row[2].value == territory["county_code"] and row[2].number_format == "@"
            assert all(cell.value is None for cell in row[4:]), "Starter must not masquerade as calculated/resolved"
        checks = {row[0]: row for row in workbook["checks"].iter_rows(min_row=2, values_only=True)}
        assert all(checks[identity][5] == "REVISAR" for identity in ("C07", "C14"))
    finally:
        workbook.close()
    print("Territorial source/workbook checks passed; native recalculation, reopening and edition review remain separate")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--territory", action="store_true")
    args = parser.parse_args()
    if args.territory:
        check_territory()
        return
    if json.loads((PROJECT_ROOT / "run-inputs.json").read_bytes()).get("territory_inputs"):
        raise ValueError("Use --territory for an explicit territorial input run")
    required_raw = {
        "mpiscatalunya.csv",
        "t30mun.csv",
        "t396mun.csv",
        "poblacio-edat-tarragones-2021.csv",
    }
    missing = sorted(name for name in required_raw if not (RAW_DIR / name).is_file())
    assert not missing, f"Missing raw files: {missing}"

    import csv
    with (RAW_DIR / "poblacio-edat-tarragones-2021.csv").open(encoding="utf-8", newline="") as handle:
        population = list(csv.DictReader(handle))
    assert len(population) == 2244
    assert {row["YEAR"] for row in population} == {"2021"}
    assert {row["SEX"] for row in population} == {"TOTAL"}
    assert len({row["MUN"] for row in population}) == 22

    workbook = load_workbook(WORKBOOK, data_only=False)
    expected_sheets = {
        "project",
        "sources",
        "dictionary",
        "source_codes",
        "source_surface",
        "source_population",
        "source_housing",
        "prepared_codes",
        "prepared_surface",
        "prepared_population",
        "prepared_housing",
        "checks",
        "municipal",
        "pivot_county_control",
    }
    assert expected_sheets.issubset(workbook.sheetnames)
    assert workbook["municipal"].max_row == 23
    assert workbook["source_population"].max_row == 2245
    assert workbook["prepared_population"].max_row == 2245
    assert workbook["municipal"]["E2"].value.startswith("=SUMIFS(")
    vila_seca_row = next(
        row for row in range(2, workbook["prepared_codes"].max_row + 1)
        if workbook["prepared_codes"].cell(row, 2).value == "431711"
    )
    assert any(
        workbook["municipal"].cell(row, 1).value == f"=prepared_codes!B{vila_seca_row}"
        and workbook["municipal"].cell(row, 2).value == f"=prepared_codes!C{vila_seca_row}"
        for row in range(2, 24)
    )

    print("Chapter 1 checks passed")


if __name__ == "__main__":
    main()
