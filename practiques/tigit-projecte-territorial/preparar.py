#!/usr/bin/env python3
"""Prepare the fixed TIGIT teaching inputs; GIS, PDF and editions remain native.

recursos.yml uses the JSON subset of YAML so preparation needs only Python's
standard library. Its Git origin identifies the retained bytes, including
derived tables; it is not a claim of a new download from Idescat or ICGC.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
from itertools import product
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
from urllib.request import Request, urlopen
from urllib.parse import parse_qs, urlsplit


SOURCE_ROOT = Path(__file__).resolve().parent
WORKSPACE = SOURCE_ROOT.parents[1]
RESOURCE_ROOT = "sandbox/practiques/tigit-projecte-territorial/recursos"
QGIS_INPUT_ROOT = "sandbox/practiques/tigit-projecte-territorial/entrades-qgis"
WORKBOOK_ROOT = "sandbox/practiques/tigit-projecte-territorial/fulls"
CASE_ROOT = "sandbox/practiques/tigit-projecte-territorial/casos"
CLASS_INPUT_ROOT = "sandbox/practiques/tigit-projecte-territorial/entrades-classe"
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024

TERRITORY_METADATA_FIELDS = (
    "organisme", "dataset", "variable", "unitat", "ambit", "nivell_geografic",
    "periode_dades", "any_geometria", "data_acces", "actualitzacio_font",
    "llicencia", "url_llicencia", "url_pagina_oficial", "url_descarrega_real",
    "fitxer_local", "original_local_staging", "sha256_original",
    "clau_unio", "tipus_clau", "notes",
)

# Definitions already used in chapter 02; no values or new indicators are computed.
TERRITORY_INDICATORS = (
    ("population_0_14_pct", "population_0_14 / population_total × 100", "%"),
    ("population_65_plus_pct", "population_65_plus / population_total × 100", "%"),
    ("ageing_index_per_100_young", "population_65_plus / population_0_14 × 100", "persones per 100"),
    ("population_density_hab_km2", "population_total / surface_km2", "habitants/km²"),
    ("housing_non_main_pct", "housing_non_main / housing_total × 100", "%"),
    ("residents_per_housing_main", "population_total / housing_main", "residents/habitatge"),
)
TERRITORY_EXTRA_INDICATORS = (
    ("born_abroad_pct", "born_abroad / birthplace_total × 100", "%"),
    ("foreign_national_pct", "foreign_national / nationality_total × 100", "%"),
    ("activity_16_plus_pct", "population_active / population_16_plus × 100", "%"),
    ("employment_16_plus_pct", "population_employed / population_16_plus × 100", "%"),
    ("census_unemployment_pct", "population_unemployed / population_active × 100", "%"),
    ("employed_services_pct", "employed_services / sector_employed_total × 100", "%"),
)

# Selected series, not a general downloader. Each series keeps its own period,
# observation unit and published geographic coverage.
TERRITORY_SERIES = {
    "censph-293-296": (
        "persones", "Lloc de naixement; no és nacionalitat ni flux migratori. "
        "Catalunya inclou mateixa comarca i altra comarca: no sumar totals i subtotals.",
    ),
    "censph-5992-5987": (
        "persones", "Nacionalitat; no identifica lloc de naixement ni arribades durant l'any.",
    ),
    "censph-270-20184": (
        "persones de 16 anys o més", "Relació censal amb l'activitat econòmica, no atur registrat. "
        "Ocupació i desocupació són components de la població activa; no sumar subtotals.",
    ),
    "censph-408-21491": (
        "persones ocupades", "Ocupació de la població resident, no llocs de treball localitzats. "
        "Arrodoniment aleatori a múltiples de tres; els components poden diferir del total.",
    ),
    "rfdbc-21181-25017": (
        "segons INDICATOR", "RFDB, revisió estadística 2024. Conservar separats milers d'euros, "
        "euros per habitant i índex Catalunya=100; no és PIB ni salari.",
    ),
}
INCOME_UNITS = {
    "VALUE_EK": "milers d'euros",
    "PER_CAPITA_EUR": "euros per habitant",
    "PER_CAPITA_INDEX": "índex Catalunya=100",
}
NOT_PUBLISHED = "Territori no publicat en l'índex geogràfic d'aquesta font"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def relative_path(value: str) -> PurePosixPath:
    if not isinstance(value, str) or not value or "\\" in value:
        raise ValueError(f"Invalid relative path: {value!r}")
    path = PurePosixPath(value)
    if path.is_absolute() or path.as_posix() != value or any(part in {".", ".."} for part in path.parts):
        raise ValueError(f"Invalid relative path: {value!r}")
    return path


def confined(root: Path, value: str) -> Path:
    result = root
    for part in relative_path(value).parts:
        result = result / part
        if result.is_symlink():
            raise ValueError(f"Symlink in resource path: {result}")
    if root.is_symlink() or not result.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Resource path escapes its root: {value}")
    return result


def load_manifest(path: Path) -> tuple[dict, str]:
    raw = path.read_bytes()
    manifest = json.loads(raw)
    keys = {"schema_version", "kind", "version", "source_commit", "source_prefix", "source_url", "snapshot", "files"}
    if set(manifest) != keys or manifest["schema_version"] != 1 or manifest["kind"] != "tigit-teaching-resources":
        raise ValueError("Unsupported TIGIT resource manifest")
    if not re.fullmatch(r"[0-9a-f]{40}", manifest["source_commit"]):
        raise ValueError("The resource source must be an immutable Git commit")
    relative_path(manifest["source_prefix"].rstrip("/"))
    expected_url = f"https://raw.githubusercontent.com/geourv/tigit/{manifest['source_commit']}/{manifest['source_prefix']}"
    if manifest["source_url"] != expected_url or not expected_url.endswith("/"):
        raise ValueError("Unexpected resource source URL")
    snapshot = relative_path(manifest["snapshot"])
    if not snapshot.is_relative_to(RESOURCE_ROOT) or len(snapshot.parts) != 5:
        raise ValueError("Resource snapshots must use one named directory under the TIGIT resource root")
    rows = manifest["files"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 64:
        raise ValueError("Invalid resource inventory")
    seen = set()
    for row in rows:
        if set(row) != {"path", "sha256", "bytes"}:
            raise ValueError("Invalid resource declaration")
        item = relative_path(row["path"])
        data_input = item.parts[:2] in {("data", "raw"), ("data", "processed")}
        audit_figure = item.parts[:2] == ("outputs", "figures") and item.suffix == ".pdf"
        if len(item.parts) != 3 or not (data_input or audit_figure):
            raise ValueError("Only declared teaching data and historical audit PDFs are supported")
        if row["path"] in seen or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
            raise ValueError("Duplicate resource or invalid SHA-256")
        if type(row["bytes"]) is not int or not 0 < row["bytes"] <= MAX_FILE_BYTES:
            raise ValueError("Invalid resource size")
        seen.add(row["path"])
    if sum(row["bytes"] for row in rows) > MAX_TOTAL_BYTES:
        raise ValueError("Resource snapshot is too large")
    return manifest, sha256(raw)


def check_bytes(data: bytes, row: dict) -> None:
    if len(data) != row["bytes"] or sha256(data) != row["sha256"]:
        raise ValueError(f"Resource differs from its manifest: {row['path']}")


def check_snapshot(root: Path, manifest: dict, manifest_sha: str) -> dict:
    metadata = json.loads(confined(root, "resources.json").read_bytes())
    if metadata["manifest_sha256"] != manifest_sha or metadata["source_commit"] != manifest["source_commit"]:
        raise ValueError("Snapshot belongs to a different resource manifest")
    if metadata["files"] != manifest["files"]:
        raise ValueError("Snapshot inventory differs from its manifest")
    expected = {"resources.json"} | {row["path"] for row in manifest["files"]}
    observed = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Symlink in resource snapshot: {path}")
        if path.is_file():
            observed.add(path.relative_to(root).as_posix())
    if observed != expected:
        raise ValueError("Snapshot has missing or undeclared files")
    for row in manifest["files"]:
        check_bytes(confined(root, row["path"]).read_bytes(), row)
    return {"ok": True, "files": len(manifest["files"]), "bytes": sum(row["bytes"] for row in manifest["files"]), "manifest_sha256": manifest_sha}


def prepare_snapshot(root: Path, manifest: dict, manifest_sha: str, *, source: Path | None = None, fetch: bool = False) -> dict:
    if (source is None) == (not fetch):
        raise ValueError("Select exactly one explicit input mode: local files or fetch")
    if root.exists() or root.is_symlink():
        raise FileExistsError(f"Snapshot already exists; use check-resources: {root}")
    payloads = []
    for row in manifest["files"]:
        if source is not None:
            data = confined(source, row["path"]).read_bytes()
        else:
            request = Request(manifest["source_url"] + row["path"], headers={"User-Agent": "TIGIT resource preparation"})
            with urlopen(request, timeout=120) as response:
                data = response.read(row["bytes"] + 1)
        check_bytes(data, row)
        payloads.append((row, data))
    # Validate every input before creating output. An interrupted write is retained
    # without a success marker; another invocation must not overwrite that attempt.
    root.mkdir(parents=True, exist_ok=False)
    for row, data in payloads:
        destination = confined(root, row["path"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write(data)
    metadata = {"kind": "tigit-resource-snapshot", "manifest_sha256": manifest_sha, "source_commit": manifest["source_commit"], "input_mode": "local" if source else "fetch", "files": manifest["files"]}
    with (root / "resources.json").open("x", encoding="utf-8") as handle:
        json.dump(metadata, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return check_snapshot(root, manifest, manifest_sha)


def prepare_qgis_inputs(workspace: Path, source_root: Path, root: Path, manifest: dict, manifest_sha: str) -> dict:
    """Snapshot this course's authored request/model and its exact declared inputs.

    The resulting request is passed to native practice-run. This operation neither
    executes the model nor interprets QGIS products, projects or dependency closure.
    """
    root = confined(workspace, root.relative_to(workspace).as_posix())
    source_root = confined(workspace, source_root.relative_to(workspace).as_posix())
    if root.exists():
        raise FileExistsError(f"QGIS input packet already exists: {root}")
    snapshot = confined(workspace, manifest["snapshot"])
    check_snapshot(snapshot, manifest, manifest_sha)
    request_raw = confined(source_root, "activity-qgis.json").read_bytes()
    request = json.loads(request_raw)
    if request.get("schema_version") != 2 or request.get("kind") != "qgis-practice-request-v2":
        raise ValueError("The TIGIT model requires the native qgis-practice-request-v2 contract")
    script = relative_path(request["script"]).as_posix()
    if not script.startswith("activities/") or not script.endswith(".py"):
        raise ValueError("The authored QGIS model must be a Python source under activities/")
    script_raw = confined(source_root, script).read_bytes()
    payloads = {"activity-qgis.json": request_raw, script: script_raw}
    available = {row["path"]: row for row in manifest["files"]}
    inputs = request.get("inputs", [])
    if not inputs:
        raise ValueError("The QGIS request declares no teaching inputs")
    ids = set()
    for item in inputs:
        path = relative_path(item["path"]).as_posix()
        if item["id"] in ids or path in payloads:
            raise ValueError("Duplicate QGIS input ID or path")
        ids.add(item["id"])
        row = available.get(path)
        if row is None or item["sha256"] != row["sha256"]:
            raise ValueError(f"QGIS input is not bound to the resource manifest: {path}")
        data = confined(snapshot, path).read_bytes()
        check_bytes(data, row)
        payloads[path] = data
    origin = {
        "kind": "tigit-qgis-input-origin",
        "resource_manifest_sha256": manifest_sha,
        "resource_snapshot": manifest["snapshot"],
        "sources": {
            (source_root / path).relative_to(workspace).as_posix(): sha256(data)
            for path, data in (("activity-qgis.json", request_raw), (script, script_raw))
        },
        "files": {path: sha256(data) for path, data in payloads.items()},
    }
    root.mkdir(parents=True, exist_ok=False)
    for path, data in payloads.items():
        destination = confined(root, path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write(data)
        if sha256(destination.read_bytes()) != origin["files"][path]:
            raise ValueError(f"QGIS input copy failed its hash check: {path}")
    with (root / "origin.json").open("x", encoding="utf-8") as handle:
        json.dump(origin, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return {
        "ok": True,
        "request": (root / "activity-qgis.json").relative_to(workspace).as_posix(),
        "inputs": len(inputs),
        "source_hashes": origin["sources"],
        "origin_sha256": sha256((root / "origin.json").read_bytes()),
    }


def prepare_workbook_inputs(workspace: Path, source_root: Path, root: Path, manifest: dict, manifest_sha: str) -> dict:
    """Copy pinned raw tables to a new mutable run; never copy legacy workbooks."""
    root = confined(workspace, root.relative_to(workspace).as_posix())
    source_root = confined(workspace, source_root.relative_to(workspace).as_posix())
    if root.exists():
        raise FileExistsError(f"Workbook run already exists: {root}")
    snapshot = confined(workspace, manifest["snapshot"])
    check_snapshot(snapshot, manifest, manifest_sha)
    inputs = [row for row in manifest["files"] if row["path"].startswith("data/raw/")]
    payloads = [(row, confined(snapshot, row["path"]).read_bytes()) for row in inputs]
    for row, data in payloads:
        check_bytes(data, row)
    sources = [source_root / "preparar.py", source_root / "scripts/requirements.txt", *sorted((source_root / "scripts").glob("*.py"))]
    metadata = {
        "kind": "tigit-workbook-inputs",
        "resource_manifest_sha256": manifest_sha,
        "resource_snapshot": manifest["snapshot"],
        "files": {row["path"]: row["sha256"] for row in inputs},
        "sources": {path.relative_to(workspace).as_posix(): sha256(confined(source_root, path.relative_to(source_root).as_posix()).read_bytes()) for path in sources},
    }
    root.mkdir(parents=True, exist_ok=False)
    for row, data in payloads:
        destination = confined(root, row["path"])
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write(data)
    (root / "data/processed").mkdir(parents=True)
    with (root / "run-inputs.json").open("x", encoding="utf-8") as handle:
        json.dump(metadata, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return {"ok": True, "inputs": len(inputs), "source_count": len(sources), "origin_sha256": sha256((root / "run-inputs.json").read_bytes())}


def territory_sheet_name(value: str) -> str:
    path = relative_path(value)
    prefixes = {"municipal": "m", "municipis-comarca": "mc", "comarcal": "c", "codis": "codis"}
    if len(path.parts) != 3 or path.parts[0] != "dades" or path.parts[1] not in prefixes or path.suffix != ".csv":
        raise ValueError("Unexpected territorial table path: " + value)
    return (prefixes[path.parts[1]] + "_" + re.sub(r"[^A-Za-z0-9_]", "_", path.stem))[:31]


def jsonstat_indexes(dataset: dict) -> list[list[str]]:
    """Use the actual dimension order; never assume AGE/SEX or a numeric key."""
    dimensions, sizes = dataset.get("id", []), dataset.get("size", [])
    if (dataset.get("class") != "dataset" or not dimensions
            or len(dimensions) != len(set(dimensions)) or len(dimensions) != len(sizes)):
        raise ValueError("Unexpected original JSON-stat dataset")
    indexes = []
    for dimension, size in zip(dimensions, sizes):
        category = dataset["dimension"][dimension]["category"]
        index = category["index"]
        if isinstance(index, dict):
            if set(index.values()) != set(range(size)):
                raise ValueError("Original JSON-stat index positions differ")
            index = sorted(index, key=index.get)
        if (not isinstance(index, list) or len(index) != size
                or len(index) != len(set(index)) or any(not isinstance(code, str) for code in index)):
            raise ValueError("Original JSON-stat dimension differs")
        indexes.append(index)
    return indexes


def jsonstat_records(dataset: dict) -> dict[tuple[str, ...], dict]:
    indexes = jsonstat_indexes(dataset)
    values = dataset["value"]
    if not isinstance(values, list) or len(values) != math.prod(dataset["size"]):
        raise ValueError("Review sparse or incomplete JSON-stat originals explicitly before adoption")
    records = {}
    for position, coordinates in enumerate(product(*indexes)):
        observation = values[position]
        if observation is not None and (isinstance(observation, bool)
                                        or not isinstance(observation, (int, float))
                                        or not math.isfinite(observation)):
            raise ValueError("Non-numeric JSON-stat observation")
        statuses = dataset.get("status", {})
        status = (statuses.get(str(position), "") if isinstance(statuses, dict)
                  else statuses[position] if isinstance(statuses, list) else statuses)
        if status is not None and not isinstance(status, str):
            raise ValueError("Unexpected JSON-stat observation status")
        record = dict(zip(dataset["id"], coordinates))
        record["value"] = "" if observation is None else str(observation)
        record["value_status"] = status or ("Dada no disponible" if observation is None else "")
        records[coordinates] = record
    return records


def select_jsonstat_rows(dataset: dict, published: dict, wanted: dict[str, str],
                         key: str, url: str) -> tuple[list[str], list[dict]]:
    """Include every expected territory, marking unpublished geography explicitly."""
    indexes = jsonstat_indexes(dataset)
    published_indexes = jsonstat_indexes(published)
    if dataset["id"] != published["id"] or key not in dataset["id"]:
        raise ValueError("Data and published geographic index disagree")
    key_position = dataset["id"].index(key)
    available = set(published_indexes[key_position])
    if set(indexes[key_position]) != set(wanted) & available:
        # A retained download can cover several counties. A case may select a subset.
        if not (set(wanted) & available).issubset(indexes[key_position]):
            raise ValueError("Download omits a geography present in the published index")
    for position, index in enumerate(indexes):
        if not set(index).issubset(published_indexes[position]):
            raise ValueError("Downloaded category absent from source metadata")
    original = jsonstat_records(dataset)
    labels = [dimension + "_label" for dimension in dataset["id"]]
    fields = dataset["id"] + labels + [
        "value", "value_status", "coverage_status", "geographic_level", "source_url",
    ]
    indexes[key_position] = sorted(wanted)
    rows = []
    for coordinates in product(*indexes):
        code = coordinates[key_position]
        record = dict(zip(dataset["id"], coordinates))
        if code in available:
            row = dict(original[coordinates])
            row["coverage_status"] = "published"
        else:
            row = dict(record, value="", value_status=NOT_PUBLISHED,
                       coverage_status="not_in_published_index")
        for dimension in dataset["id"]:
            category_labels = published["dimension"][dimension]["category"].get("label", {})
            row[dimension + "_label"] = (wanted[code] if dimension == key
                                         else category_labels.get(record[dimension], record[dimension]))
        row["geographic_level"] = "municipal" if key == "MUN" else "comarcal"
        row["source_url"] = url
        rows.append(row)
    return fields, rows


def csv_bytes(fields: list[str] | tuple[str, ...], rows: list[dict]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def write_new_tree(root: Path, payloads: dict[str, bytes]) -> None:
    if root.exists() or root.is_symlink():
        raise FileExistsError("Input destination already exists: " + str(root))
    for value in payloads:
        confined(root, value)
    root.mkdir(parents=True, exist_ok=False)
    for value, data in payloads.items():
        path = confined(root, value)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)
        if sha256(path.read_bytes()) != sha256(data):
            raise ValueError("Input copy failed: " + value)


def read_territory_case(root: Path) -> dict:
    """Inspect this course's local case inputs; never infer native admission."""
    payloads = {}

    def take(value: str) -> bytes:
        if value not in payloads:
            path = confined(root, value)
            if not path.is_file() or not 0 < path.stat().st_size <= MAX_FILE_BYTES:
                raise ValueError("Missing or oversized territorial input: " + value)
            payloads[value] = path.read_bytes()
            if sum(map(len, payloads.values())) > MAX_TOTAL_BYTES:
                raise ValueError("Territorial inputs exceed the input size limit")
        return payloads[value]

    territory = json.loads(take("territori.json"))
    county, focus = territory["county_code"], territory["municipality_code"]
    if not isinstance(county, str) or not re.fullmatch(r"\d{2}", county):
        raise ValueError("County code must be two textual digits")
    if not isinstance(focus, str) or not re.fullmatch(r"\d{6}", focus):
        raise ValueError("Municipality code must be six textual digits")
    if territory["role"] not in {"student-territory", "teacher-demo"}:
        raise ValueError("Missing explicit student/demo separation")

    inventory = json.loads(take("materials-offline-host.json"))
    if inventory.get("kind") != "tigit-host-offline-material-inputs":
        raise ValueError("Expected the selected local teaching input inventory")
    for item in inventory["original_copies"]:
        value = item["path"]
        if not relative_path(value).is_relative_to("originals"):
            raise ValueError("Original files must remain under originals/")
        data = take(value)
        if len(data) != item["bytes"] or sha256(data) != item["sha256"]:
            raise ValueError("Original input differs: " + value)

    code_data = take("originals/idescat/mpiscatalunya.csv").decode("utf-8-sig").splitlines()
    header = next((i for i, line in enumerate(code_data) if line.startswith("Codi;")), None)
    if header is None:
        raise ValueError("Official nomenclature header not found")
    codes = list(csv.DictReader(code_data[header:], delimiter=";"))
    codes = [row for row in codes if re.fullmatch(r"\d{6}", row.get("Codi", ""))]
    if len(codes) != len({row["Codi"] for row in codes}):
        raise ValueError("Duplicate official municipality keys")
    selected = [row for row in codes if row["Codi comarca"] == county]
    expected = {row["Codi"] for row in selected}
    reference = [row for row in selected if row["Codi"] == focus]
    if (len(reference) != 1 or len(selected) != territory["municipality_count"]
            or reference[0]["Nom"] != territory["official_municipality_name"]
            or any(row["Nom comarca"] != territory["official_county_name"] for row in selected)):
        raise ValueError("Territory does not match the downloaded official nomenclature")

    metadata_path = inventory["metadata_input"]
    reader = csv.DictReader(io.StringIO(take(metadata_path).decode("utf-8-sig")))
    if tuple(reader.fieldnames or ()) != TERRITORY_METADATA_FIELDS:
        raise ValueError("Incomplete Fonts/Metadades schema")
    metadata = list(reader)
    if not metadata:
        raise ValueError("No source metadata")
    table_paths, periods = set(), set()
    official_hosts = {"www.idescat.cat", "api.idescat.cat", "www.icgc.cat", "datacloud.icgc.cat"}
    for row in metadata:
        if any(not row[field] for field in TERRITORY_METADATA_FIELDS):
            raise ValueError("Empty source metadata field")
        for field in ("url_pagina_oficial", "url_descarrega_real"):
            url = urlsplit(row[field])
            if url.scheme != "https" or url.hostname not in official_hosts or url.username or url.password:
                raise ValueError("Expected a real official source/download URL")
        original = row["original_local_staging"]
        if sha256(take(original)) != row["sha256_original"]:
            raise ValueError("Metadata original hash differs: " + original)
        local = row["fitxer_local"]
        take(local)
        if local.startswith("dades/"):
            territory_sheet_name(local)
            table_paths.add(local)
            expected_level = "comarcal" if relative_path(local).parts[1] == "comarcal" else "municipal"
            if row["nivell_geografic"] != expected_level:
                raise ValueError("Metadata level disagrees with the selected table")
            query = parse_qs(urlsplit(row["url_pagina_oficial"]).query)
            if query.get("id") in (["censph"], ["turall"], ["rfdbc"]):
                if query.get("t") != [row["periode_dades"] + "00"]:
                    raise ValueError("Source URL and statistical period disagree")
                if query.get("id") == ["turall"] or (query.get("id") == ["censph"]
                                                     and query.get("n") in (["10"], ["30"])):
                    periods.add(row["periode_dades"])
        if row["nivell_geografic"] not in {"municipal", "comarcal"}:
            raise ValueError("Municipal and county levels must be explicit")
    if len(periods) != 1:
        raise ValueError("Population, housing and tourism must share an explicit period")
    period = next(iter(periods))
    surface_periods = {row["periode_dades"] for row in metadata
                       if parse_qs(urlsplit(row["url_pagina_oficial"]).query).get("id") == ["inddt"]}
    geometry_dates = {row["any_geometria"] for row in metadata}
    if len(surface_periods) != 1 or len(geometry_dates) != 1:
        raise ValueError("Surface period and geometry date must be explicit and consistent")

    tables, names = [], set()
    for value in sorted(table_paths):
        sheet = territory_sheet_name(value)
        if sheet.lower() in names:
            raise ValueError("Worksheet name collision: " + sheet)
        names.add(sheet.lower())
        source = csv.DictReader(io.StringIO(take(value).decode("utf-8-sig")))
        fields, rows = source.fieldnames, list(source)
        if (not fields or len(fields) != len(set(fields)) or not rows
                or any(None in row or any(value is None for value in row.values()) for row in rows)):
            raise ValueError("Malformed or empty selected table: " + value)
        scope = relative_path(value).parts[1]
        key = "Codi" if "Codi" in fields else "COM" if scope == "comarcal" else "MUN"
        if key not in fields:
            raise ValueError("No real territorial key: " + value)
        wanted = {county} if scope == "comarcal" else {focus} if scope == "municipal" else expected
        if {row[key] for row in rows} != wanted:
            raise ValueError("Missing/extra territorial keys: " + value)
        if any(not re.fullmatch(r"\d{2}" if scope == "comarcal" else r"\d{6}", row[key]) for row in rows):
            raise ValueError("Textual keys lost their original width")
        source_metadata = next(row for row in metadata if row["fitxer_local"] == value)
        source_periods = {row["periode_dades"] for row in metadata if row["fitxer_local"] == value}
        if len(source_periods) != 1:
            raise ValueError("A source table needs its own unambiguous period")
        original_path = source_metadata["original_local_staging"]
        original = json.loads(take(original_path)) if original_path.endswith(".json") else None
        key_fields = original["id"] if original is not None else [key]
        if not set(key_fields).issubset(fields):
            raise ValueError("Selected table lost original observation dimensions")
        if len({tuple(row[field] for field in key_fields) for row in rows}) != len(rows):
            raise ValueError("Duplicate keys for the actual observation unit")
        if "YEAR" in fields and {row["YEAR"] for row in rows} != source_periods:
            raise ValueError("Selected source period differs")
        if scope == "codis" and any(row["Codi comarca"] != county for row in rows):
            raise ValueError("Selected nomenclature contains a different county")
        if original is not None:
            original_rows = jsonstat_records(original)
            declaration = inventory.get("jsonstat_sources", {}).get(original_path)
            if declaration is not None:
                published_raw = take(declaration["metadata_original"])
                if sha256(published_raw) != declaration["metadata_sha256"]:
                    raise ValueError("Published source metadata hash differs")
                names_by_code = ({county: territory["official_county_name"]} if scope == "comarcal" else
                                 {row["Codi"]: row["Nom"] for row in selected if row["Codi"] in wanted})
                expected_fields, expected_rows = select_jsonstat_rows(
                    original, json.loads(published_raw), names_by_code, key,
                    source_metadata["url_descarrega_real"],
                )
                actual = {tuple(row[field] for field in key_fields): row for row in rows}
                expected_rows = {tuple(row[field] for field in key_fields): row for row in expected_rows}
                if fields != expected_fields or actual != expected_rows:
                    raise ValueError("Selected value/status/coverage differs from original JSON-stat")
            else:
                # Preserve the previously qualified age/sex input contract.
                for row in rows:
                    record = original_rows[tuple(row[field] for field in key_fields)]
                    if (row["value"] != record["value"] or row["value_status"] != record["value_status"]
                            or row["source_url"] != source_metadata["url_descarrega_real"]
                            or row["geographic_level"] != ("comarcal" if scope == "comarcal" else "municipal")):
                        raise ValueError("Selected population value/status differs from original")
                relevant = {identity for identity in original_rows
                            if identity[key_fields.index(key)] in wanted}
                if relevant != {tuple(row[field] for field in key_fields) for row in rows}:
                    raise ValueError("Population category coverage differs from the original")
        else:
            lines = take(original_path).decode("utf-8-sig").splitlines()
            start = next((i for i, line in enumerate(lines) if line.startswith("Codi;")), None)
            if start is None:
                raise ValueError("Original official CSV header not found")
            originals = [row for row in csv.DictReader(lines[start:], delimiter=";")
                         if re.fullmatch(r"\d{2}|\d{6}", row.get("Codi", ""))]
            by_code = {row["Codi"]: row for row in originals}
            if len(originals) != len(by_code):
                raise ValueError("Duplicate keys in the original official CSV")
            if any(row[field] != by_code[row[key]][field] for row in rows for field in fields):
                raise ValueError("Selected CSV value differs from original")
        take(str(relative_path(value).with_suffix(".csvt")))
        tables.append({"path": value, "sheet": sheet, "fields": fields, "rows": rows, "key": key,
                       "key_fields": key_fields, "period": next(iter(source_periods)),
                       "level": "comarcal" if scope == "comarcal" else "municipal"})

    shape_paths = [value for value in payloads if value.endswith(".shp")]
    if not shape_paths:
        raise ValueError("Offline Shapefile inputs are required")
    for value in shape_paths:
        for extension in (".shp", ".shx", ".dbf", ".prj", ".cpg"):
            take(str(relative_path(value).with_suffix(extension)))
    if not any("/comarcal/" in table["path"] for table in tables):
        raise ValueError("Separate published county tables are required")
    for scope, prefix in (("codis", "municipis-comarca"), ("municipis-comarca", "t30mun"),
                          ("municipis-comarca", "t396mun")):
        if not any(relative_path(table["path"]).parts[1] == scope
                   and relative_path(table["path"]).name.startswith(prefix) for table in tables):
            raise ValueError("Missing cumulative chapter-01 input: " + scope + "/" + prefix)
    return {"territory": territory, "metadata": metadata, "tables": tables,
             "period": period, "surface_period": next(iter(surface_periods)),
            "geometry_date": next(iter(geometry_dates)), "files": payloads}


def prepare_territory_workbook_inputs(workspace: Path, source_root: Path, root: Path, case: Path) -> dict:
    """Create-only input snapshot for the same workbook generator; no XLSX/GIS run."""
    root = confined(workspace, root.relative_to(workspace).as_posix())
    source_root = confined(workspace, source_root.relative_to(workspace).as_posix())
    case = confined(workspace, case.relative_to(workspace).as_posix())
    output = root.relative_to(workspace)
    if not output.is_relative_to(WORKBOOK_ROOT) or len(output.parts) != 5:
        raise ValueError("Output must be one named workbook run")
    if root.exists():
        raise FileExistsError("Workbook run already exists: " + str(root))
    if not case.is_relative_to(workspace / "sandbox/practiques/tigit-projecte-territorial"):
        raise ValueError("Territorial cases must be selected local TIGIT inputs")
    inspected = read_territory_case(case)
    payloads = {"data/raw/territory/" + path: data for path, data in inspected["files"].items()}
    sources = [source_root / "preparar.py", source_root / "scripts/requirements.txt",
               *sorted((source_root / "scripts").glob("*.py"))]
    metadata = {
        "kind": "tigit-workbook-inputs",
        "territory_inputs": "data/raw/territory",
        "origin_case": case.relative_to(workspace).as_posix(),
        "files": {path: sha256(data) for path, data in payloads.items()},
        "sources": {path.relative_to(workspace).as_posix():
                    sha256(confined(source_root, path.relative_to(source_root).as_posix()).read_bytes())
                    for path in sources},
    }
    root.mkdir(parents=True, exist_ok=False)
    for path, data in payloads.items():
        destination = confined(root, path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write(data)
        if sha256(destination.read_bytes()) != metadata["files"][path]:
            raise ValueError("Input copy failed: " + path)
    (root / "data/processed").mkdir(parents=True)
    with (root / "run-inputs.json").open("x", encoding="utf-8") as handle:
        json.dump(metadata, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    return {"ok": True, "inputs": len(payloads), "territory": inspected["territory"]["directory"],
            "origin_sha256": sha256((root / "run-inputs.json").read_bytes())}


def expand_territory_case(workspace: Path, source_root: Path, root: Path,
                          case: Path, acquisition: Path) -> dict:
    """Add bounded, already downloaded official series to a new local case."""
    if root.exists() or root.is_symlink():
        raise FileExistsError("Territorial case already exists: " + str(root))
    inspected = read_territory_case(case)
    territory = inspected["territory"]
    payloads = dict(inspected["files"])
    inventory = json.loads(payloads["materials-offline-host.json"])
    metadata = [dict(row) for row in inspected["metadata"]]
    acquisition_raw = acquisition.read_bytes()
    acquired = json.loads(acquisition_raw)
    if acquired.get("kind") != "tigit-host-bounded-official-acquisition":
        raise ValueError("Select the explicit bounded official acquisition")
    library = acquisition.parent
    nomenclature = next(table for table in inspected["tables"] if "/codis/" in table["path"])
    names = {row["Codi"]: row["Nom"] for row in nomenclature["rows"]}
    licence = next(row for row in metadata if row["organisme"].startswith("Idescat"))
    inventory.setdefault("jsonstat_sources", {})
    coverage, seen = [], set()
    for item in acquired["files"]:
        raw = confined(library, item["path"]).read_bytes()
        if len(raw) != item["bytes"] or sha256(raw) != item["sha256"]:
            raise ValueError("Acquired original hash differs: " + item["path"])
        filename = relative_path(item["path"]).name
        identity = filename.removesuffix(".json").rsplit("-", 2)
        if len(identity) != 3:
            raise ValueError("Unexpected selected series filename")
        family, level, year = identity
        if family not in TERRITORY_SERIES or level not in {"mun", "com"} or (family, level) in seen:
            raise ValueError("Undeclared or duplicate selected series")
        seen.add((family, level))
        dataset = json.loads(raw)
        records = jsonstat_records(dataset)
        key = "MUN" if level == "mun" else "COM"
        if ({record["YEAR"] for record in records.values()} != {year}
                or item["selected_year"] != year):
            raise ValueError("Each selected source must keep its actual year")
        url = urlsplit(item["url_requested"])
        query = parse_qs(url.query)
        if (url.scheme != "https" or url.hostname != "api.idescat.cat"
                or query.get("YEAR") != [year]
                or set(query.get(key, [""])[0].split(",")) !=
                {record[key] for record in records.values()}):
            raise ValueError("Acquisition URL and actual source selection disagree")
        publication, number, series = family.split("-")
        if url.path != f"/taules/v2/{publication}/{number}/{series}/{level}/data":
            raise ValueError("Unexpected official data endpoint")
        published_raw = confined(library, item["source_metadata"]).read_bytes()
        published = json.loads(published_raw)
        metadata_url = f"https://api.idescat.cat/taules/v2/{publication}/{number}/{series}/{level}"
        if urlsplit(published["href"]).path != urlsplit(metadata_url).path:
            raise ValueError("Published coverage metadata belongs to a different series")
        original = "originals/idescat/" + filename
        metadata_original = original.removesuffix(".json") + ".metadata.json"
        for path, data in ((original, raw), (metadata_original, published_raw)):
            if path in payloads:
                raise ValueError("Expanded original would overwrite an existing input")
            payloads[path] = data
            inventory["original_copies"].append({
                "path": path, "sha256": sha256(data), "bytes": len(data),
                "original_source": str((library / (item["path"] if path == original else
                                                  item["source_metadata"])).relative_to(workspace)),
            })
        inventory["jsonstat_sources"][original] = {
            "metadata_original": metadata_original, "metadata_sha256": sha256(published_raw),
            "metadata_url": metadata_url,
        }
        scopes = [("comarcal", {territory["county_code"]: territory["official_county_name"]})] if level == "com" else [
            ("municipal", {territory["municipality_code"]: territory["official_municipality_name"]}),
            ("municipis-comarca", names),
        ]
        for scope, wanted in scopes:
            fields, rows = select_jsonstat_rows(dataset, published, wanted, key, item["url_requested"])
            table = f"dades/{scope}/{filename.removesuffix('.json')}.csv"
            if table in payloads:
                raise ValueError("Expanded table would overwrite an existing input")
            payloads[table] = csv_bytes(fields, rows)
            payloads[table + "t"] = (",".join('"String"' for _ in fields) + "\n").encode()
            geographic_level = "comarcal" if level == "com" else "municipal"
            unit, caution = TERRITORY_SERIES[family]
            variables = [(dataset["label"], unit)]
            if publication == "rfdbc":
                labels = dataset["dimension"]["INDICATOR"]["category"]["label"]
                variables = [(labels[indicator], INCOME_UNITS[indicator]) for indicator in INCOME_UNITS]
            unavailable = sorted({row[key] for row in rows if row["coverage_status"] != "published"})
            notes = ("Selecció per totes les dimensions originals. Sense imputar zeros. "
                     "Un territori absent de l'índex publicat queda identificat, amb valor buit. "
                     + caution + " Notes originals: " + " | ".join(dataset.get("note", [])))
            for variable, variable_unit in variables:
                metadata.append({
                    "organisme": dataset.get("source", "Idescat"), "dataset": dataset["label"],
                    "variable": variable, "unitat": variable_unit,
                    "ambit": (territory["official_municipality_name"] if scope == "municipal"
                              else territory["official_county_name"]),
                    "nivell_geografic": geographic_level, "periode_dades": year,
                    "any_geometria": inspected["geometry_date"],
                    "data_acces": item["accessed_at_utc"], "actualitzacio_font": dataset["updated"],
                    "llicencia": licence["llicencia"], "url_llicencia": licence["url_llicencia"],
                    "url_pagina_oficial": f"https://www.idescat.cat/pub/?id={publication}&n={number}&geo={level}&t={year}00&lang=ca",
                    "url_descarrega_real": item["url_requested"], "fitxer_local": table,
                    "original_local_staging": original, "sha256_original": sha256(raw),
                    "clau_unio": key, "tipus_clau": "text; longitud " + ("6" if level == "mun" else "2"),
                    "notes": notes,
                })
            coverage.append({
                "table": table, "year": year, "expected_geographies": len(wanted),
                "not_in_published_index": unavailable,
                "published_null_observations": sum(row["value"] == "" and row["coverage_status"] == "published"
                                                   for row in rows),
                "rows": len(rows), "unit": unit,
            })
    if seen != {(family, level) for family in TERRITORY_SERIES for level in ("mun", "com")}:
        raise ValueError("The selected expansion needs its five municipal and five county sources")
    payloads[inventory["metadata_input"]] = csv_bytes(TERRITORY_METADATA_FIELDS, metadata)
    inventory["metadata_rows"] = len(metadata)
    payloads["materials-offline-host.json"] = (json.dumps(inventory, ensure_ascii=False, indent=2) + "\n").encode()
    provenance = {
        "kind": "tigit-host-expanded-territory-inputs", "not_native_receipt": True,
        "origin_case": case.relative_to(workspace).as_posix(),
        "acquisition": acquisition.relative_to(workspace).as_posix(),
        "acquisition_sha256": sha256(acquisition_raw),
        "preparation_source": (source_root / "preparar.py").relative_to(workspace).as_posix(),
        "preparation_source_sha256": sha256((source_root / "preparar.py").read_bytes()),
        "coverage": coverage, "no_migration_flows_inferred": True,
        "native_application_or_workbook_run": False,
    }
    payloads["ampliacio-host.json"] = (json.dumps(provenance, ensure_ascii=False, indent=2) + "\n").encode()
    payloads["LLEGIU-ME-dades.md"] = (
        "# Dades del projecte territorial\n\n"
        + territory["official_county_name"] + " — " + territory["official_municipality_name"] + "\n\n"
        "Les carpetes `dades/municipal`, `dades/municipis-comarca` i `dades/comarcal` "
        "separen municipi de referència, tots els municipis de la comarca i dades comarcals publicades. "
        "Els originals i les metadades oficials es conserven a `originals`. "
        "El CSV de fonts alimenta el llibre editable, però no el substitueix.\n\n"
        "Cal importar els CSV en UTF-8, separador coma, amb les claus textuals i sense detectar dates "
        "o fórmules als camps originals. Els CSVT declaren els tipus per a QGIS. "
        "Un valor buit amb estat no és un zero. `coverage_status` diferencia territori publicat "
        "d'absència a l'índex geogràfic de la font. Els codis i les etiquetes de cada dimensió "
        "permeten separar totals, subtotals i categories.\n\n"
        "El fitxer `ampliacio-host.json` registra cobertura, anys i absències. "
        "Lloc de naixement i nacionalitat són estocs, no fluxos migratoris. "
        "Activitat econòmica, sectors i renda mantenen les seves definicions i cobertures: "
        "no s'omplen municipis sense dades amb valors comarcals. "
        "L'índex de renda té referència Catalunya=100 dins del mateix any i revisió.\n\n"
        "Les capes ICGC són les originals completes de Catalunya a escala 1:250.000, "
        "EPSG:25831, edició 20/01/2026. Cal mantenir junts SHP i auxiliars, filtrar "
        "`CODICOMAR` com a text i comprovar `CODIMUNI` abans d'unir. No són retalls GIS validats. "
        "Aquests inputs HOST no acrediten reobertura nativa, gràfics, PDF ni un ZIP final.\n"
    ).encode()
    write_new_tree(root, payloads)
    checked = read_territory_case(root)
    return {"ok": True, "case": root.relative_to(workspace).as_posix(),
            "tables": len(checked["tables"]), "metadata_rows": len(metadata),
            "all_county_municipalities_retained": len(names), "expanded_sources": len(seen)}


def source_number(value: str) -> int | float | None:
    """Parse selected source numbers, without turning absences into zeros."""
    if value in {"", "..", ":", "-"}:
        return None
    if not re.fullmatch(r"-?\d+(?:[.,]\d+)?", value):
        raise ValueError("Review the original numeric notation explicitly: " + value)
    number = float(value.replace(",", "."))
    if not math.isfinite(number):
        raise ValueError("Non-finite source number")
    return int(number) if number.is_integer() else number


def share_per_100(numerator, denominator):
    if numerator is None or denominator is None or denominator <= 0:
        return None
    return numerator / denominator * 100


def spreadsheet_column(number: int) -> str:
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def prepare_class_inputs(workspace: Path, source_root: Path, root: Path, case: Path) -> dict:
    """Prepare numeric CSV inputs only. Calc/QGIS/Inkscape remain native producers."""
    if root.exists() or root.is_symlink():
        raise FileExistsError("Class input packet already exists: " + str(root))
    inspected = read_territory_case(case)
    territory = inspected["territory"]
    if (territory["role"], territory["county_code"], territory["municipality_code"]) != (
            "teacher-demo", "36", "431711"):
        raise ValueError("The class demonstration must remain Tarragonès–Vila-seca, separate from students")
    if not json.loads(inspected["files"]["materials-offline-host.json"]).get("jsonstat_sources"):
        raise ValueError("Select the expanded official case, with explicit source coverage")
    payloads = {"case/" + value: data for value, data in inspected["files"].items()}
    dictionary, tables = [], []

    def table(prefix, scope="municipis-comarca"):
        candidates = [item for item in inspected["tables"]
                      if Path(item["path"]).parts[1] == scope
                      and Path(item["path"]).name.startswith(prefix)]
        if len(candidates) != 1:
            raise ValueError("Expected one selected class input: " + scope + "/" + prefix)
        return candidates[0]

    def observation(selected, code, field, **categories):
        rows = [row for row in selected["rows"] if row[selected["key"]] == code
                and all(row.get(dimension) == value for dimension, value in categories.items())]
        if len(rows) != 1:
            raise ValueError("Class observation is not unique: " + selected["path"])
        return source_number(rows[0][field])

    housing, population = table("t30mun"), table("poblacio-edat-municipis-")
    birth, nationality = table("censph-293-296-"), table("censph-5992-5987-")
    activity, sectors, income = table("censph-270-20184-"), table("censph-408-21491-"), table("rfdbc-21181-25017-")
    surface = table("t396mun")
    offers = [
        ("hotel", "Establiments hotelers", table("t6030mun"), table("t6031mun"), "Total", "Total"),
        ("camp", "Càmpings", table("t6035mun"), table("t6036mun"), "Total", "Total"),
        ("rural", "Turisme rural", table("t6038mun"), table("t6039mun"), "Total", "Total"),
        ("apartments", "Apartaments turístics", table("t16721mun"), table("t16721mun"), "Establiments", "Places"),
        ("hut", "Habitatges d'ús turístic", table("t16722mun"), table("t16722mun"), "Establiments", "Places"),
    ]
    codes = table("municipis-comarca", "codis")["rows"]
    rows, offer_rows = [], []
    for code_row in sorted(codes, key=lambda row: row["Codi"]):
        code = code_row["Codi"]
        row = {"mun_code": code, "municipality_name": code_row["Nom"],
               "county_code": territory["county_code"], "population_year": population["period"]}
        row["population_total"] = observation(population, code, "value", AGE="TOTAL", SEX="TOTAL", CONCEPT="POP")
        for field, ages in (("population_0_14", [f"Y{age:03d}" for age in range(15)]),
                            ("population_15_64", [f"Y{age:03d}" for age in range(15, 65)]),
                            ("population_65_plus", [f"Y{age:03d}" for age in range(65, 100)] + ["Y_GE100"])):
            components = [observation(population, code, "value", AGE=age, SEX="TOTAL", CONCEPT="POP") for age in ages]
            row[field] = None if any(value is None for value in components) else sum(components)
        row.update({
            "housing_year": housing["period"],
            "housing_total": observation(housing, code, "Total habitatges familiars"),
            "housing_main": observation(housing, code, "Habitatges familiars convencionals principals"),
            "housing_non_main": observation(housing, code, "Habitatges familiars convencionals no principals"),
            "birthplace_year": birth["period"],
            "birthplace_total": observation(birth, code, "value", PBIRTH="TOTAL", CONCEPT="POP"),
            "born_abroad": observation(birth, code, "value", PBIRTH="ESTR", CONCEPT="POP"),
            "nationality_year": nationality["period"],
            "nationality_total": observation(nationality, code, "value", NATION="TOTAL", SEX="TOTAL", CONCEPT="POP"),
            "foreign_national": observation(nationality, code, "value", NATION="ESTR", SEX="TOTAL", CONCEPT="POP"),
            "surface_year": surface["period"], "surface_km2": observation(surface, code, "Superfície (km²)"),
            "activity_year": activity["period"],
            "population_16_plus": observation(activity, code, "value", R_ECON_ACT="TOTAL", CONCEPT="POP_YGE16T"),
            "population_active": observation(activity, code, "value", R_ECON_ACT="PO_ACTT", CONCEPT="POP_YGE16T"),
            "population_employed": observation(activity, code, "value", R_ECON_ACT="PO_EMP", CONCEPT="POP_YGE16T"),
            "population_unemployed": observation(activity, code, "value", R_ECON_ACT="PO_UNE", CONCEPT="POP_YGE16T"),
            "sector_year": sectors["period"],
            "employed_services": observation(sectors, code, "value", SEC_ACTIV_G="G-U", CONCEPT="POP_EMP"),
            "sector_employed_total": observation(sectors, code, "value", SEC_ACTIV_G="TOTAL", CONCEPT="POP_EMP"),
            "income_year": income["period"],
            "income_thousand_eur": observation(income, code, "value", CONCEPT="GROSS_INCOME", INDICATOR="VALUE_EK"),
            "income_per_capita_eur": observation(income, code, "value", CONCEPT="GROSS_INCOME", INDICATOR="PER_CAPITA_EUR"),
            "income_per_capita_index": observation(income, code, "value", CONCEPT="GROSS_INCOME", INDICATOR="PER_CAPITA_INDEX"),
        })
        row["housing_non_main_pct"] = share_per_100(row["housing_non_main"], row["housing_total"])
        row["born_abroad_pct"] = share_per_100(row["born_abroad"], row["birthplace_total"])
        row["foreign_national_pct"] = share_per_100(row["foreign_national"], row["nationality_total"])
        offer_row = {"mun_code": code, "municipality_name": code_row["Nom"]}
        periods = set()
        for key, label, establishments, places, count_field, places_field in offers:
            periods.update((establishments["period"], places["period"]))
            offer_row["establishments_" + key] = observation(establishments, code, count_field)
            offer_row["places_" + key] = observation(places, code, places_field)
        if len(periods) != 1:
            raise ValueError("Do not merge tourist accommodation categories from different periods")
        row["tourism_year"] = offer_row["tourism_year"] = next(iter(periods))
        row.update({field: value for field, value in offer_row.items() if field.startswith("places_")})
        rows.append(row)
        offer_rows.append(offer_row)

    def add_csv(path, sheet, selected_rows, *, chart=None):
        fields = list(selected_rows[0])
        payloads[path] = csv_bytes(fields, selected_rows)
        types = []
        for field in fields:
            values = [row[field] for row in selected_rows if row[field] is not None]
            types.append("Integer64" if values and all(isinstance(value, int) for value in values)
                         else "Real" if values and all(isinstance(value, (int, float)) for value in values)
                         else "String")
        payloads[path + "t"] = (",".join('"' + value + '"' for value in types) + "\n").encode()
        tables.append({
            "path": path, "requested_sheet_after_native_import": sheet,
            "range": f"A1:{spreadsheet_column(len(fields))}{len(selected_rows) + 1}",
            "data_rows": len(selected_rows), "cells": (len(selected_rows) + 1) * len(fields),
            "sha256": sha256(payloads[path]), "chart_proposal": chart,
        })

    housing_sorted = sorted(rows, key=lambda row: (row["housing_non_main_pct"] is None,
                                                  -(row["housing_non_main_pct"] or 0),
                                                  row["municipality_name"]))
    add_csv("taules/habitatge.csv", "habitatge", [
        {"Municipi": row["municipality_name"], "Habitatge no principal (%)": row["housing_non_main_pct"]}
        for row in housing_sorted
    ], chart={"type": "horizontal bars", "year": housing["period"], "unit": "%",
              "axis_min": 0, "axis_max": 100, "title": "Habitatge no principal als municipis del Tarragonès",
              "note": "No identifica habitatge turístic. Escala numèrica 0–100; no aplicar format percentual que multipliqui per 100."})
    focus_offer = next(row for row in offer_rows if row["mun_code"] == territory["municipality_code"])
    add_csv("taules/places-vila-seca.csv", "places_vila_seca", [
        {"Tipus": label, "Places registrades": focus_offer["places_" + key]}
        for key, label, *_ in offers
    ], chart={"type": "horizontal bars", "year": focus_offer["tourism_year"], "unit": "places",
              "axis_min": 0, "title": "Places d'allotjament turístic registrades a Vila-seca",
              "note": "Cinc tipus; no sumar establiments i places. No mesura ocupació ni pernoctacions. Es conserva el zero de turisme rural."})
    origin_sorted = sorted(rows, key=lambda row: (row["born_abroad_pct"] is None,
                                                 -(row["born_abroad_pct"] or 0),
                                                 row["municipality_name"]))
    add_csv("taules/origen.csv", "origen", [
        {"Municipi": row["municipality_name"], "Nascuts a l'estranger (%)": row["born_abroad_pct"],
         "Nacionalitat estrangera (%)": row["foreign_national_pct"]}
        for row in origin_sorted
    ], chart={"type": "grouped horizontal bars", "year": birth["period"], "unit": "%",
              "axis_min": 0, "axis_max": 100, "title": "Lloc de naixement i nacionalitat als municipis del Tarragonès",
              "note": "Dues definicions i denominadors publicats propis; no sumar sèries, no són fluxos migratoris."})
    add_csv("taules/turisme-tots-municipis.csv", "turisme_municipal", offer_rows)
    add_csv("mapa/municipal-tarragones.csv", "municipal", rows)
    for selected in inspected["tables"]:
        for source in (row for row in inspected["metadata"] if row["fitxer_local"] == selected["path"]):
            dictionary.append({
                "sheet": selected["sheet"], "source_table": "case/" + selected["path"],
                "variable": source["variable"], "unit": source["unitat"], "year": source["periode_dades"],
                "geographic_level": source["nivell_geografic"], "source_page": source["url_pagina_oficial"],
                "download": source["url_descarrega_real"], "original": "case/" + source["original_local_staging"],
            })
    add_csv("taules/fonts.csv", "fonts", dictionary)
    focus = next(row for row in rows if row["mun_code"] == territory["municipality_code"])
    origin = {
        "kind": "tigit-host-class-data-inputs", "not_native_receipt": True,
        "territory": territory, "origin_case": case.relative_to(workspace).as_posix(),
        "source_hashes": {(source_root / "preparar.py").relative_to(workspace).as_posix():
                          sha256((source_root / "preparar.py").read_bytes())},
        "tables": tables, "control_vila_seca": focus,
        "municipality_rows": len(rows), "municipality_unique_keys": len({row["mun_code"] for row in rows}),
        "housing_sum_control": {field: sum(row[field] for row in rows)
                                for field in ("housing_total", "housing_non_main")},
        "map_join": {"geometry_key": "CODIMUNI", "table_key": "mun_code", "key_type": "String(6)",
                     "county_filter": "\"CODICOMAR\" = '36'", "crs": "EPSG:25831",
                     "geometry_date": inspected["geometry_date"], "geometry_source_scale": "1:250000",
                     "preferred_field": "housing_non_main_pct"},
        "calculations": {
            "housing_non_main_pct": "housing_non_main / housing_total * 100",
            "born_abroad_pct": "born_abroad / birthplace_total * 100",
            "foreign_national_pct": "foreign_national / nationality_total * 100",
        },
        "absence_policy": "Blank values stay absent; consult exact source status and coverage in case/dades.",
        "county_series": "Separate published tables under case/dades/comarcal; never inserted among municipalities.",
        "native_application_build_render_capture": False, "graphs_generated": False,
        "original_editable_workbook_replaced": False,
    }
    payloads["class-inputs.json"] = (json.dumps(origin, ensure_ascii=False, indent=2) + "\n").encode()
    payloads["LLEGIU-ME.md"] = (
        "# Inputs de dades per a la demostració docent\n\n"
        "Tarragonès–Vila-seca; preparació HOST, sense gràfics ni productes natius.\n\n"
        "S'han d'importar explícitament els tres CSV de gràfic: `taules/habitatge.csv` "
        "(A1:B23), `taules/places-vila-seca.csv` (A1:B6) i `taules/origen.csv` (A1:C23). "
        "Els noms de full proposats són `habitatge`, `places_vila_seca` i `origen`; "
        "s'han d'assignar durant la importació nativa. UTF-8, coma com a separador i punt decimal. "
        "Els percentatges ja són nombres de 0 a 100: no s'han de multiplicar de nou per 100. "
        "Les categories són text i les sèries són numèriques. Les capçaleres són etiquetes, no dades.\n\n"
        "El CSV `mapa/municipal-tarragones.csv`, amb CSVT, conserva els 22 municipis i els components. "
        "La unió prevista és `CODIMUNI` → `mun_code`, textual de sis caràcters. "
        "Cal filtrar la capa original amb `CODICOMAR = '36'`, comprovar les claus i contrastar valors. "
        "La geometria i tots els auxiliars es troben a `case/originals/icgc/`. "
        "El camp de la coropleta és `housing_non_main_pct`, any 2021, unitat %. "
        "No s'ha calculat una densitat combinant silenciosament població 2021 i superfície 2025.\n\n"
        "`taules/turisme-tots-municipis.csv` permet comparar tots els municipis per establiments "
        "i places dels cinc tipus. Les dades comarcals publicades continuen separades a "
        "`case/dades/comarcal/`. Les absències d'economia no es substitueixen per zero o per la comarca. "
        "Fonts, rangs, hashes, valors de control i propostes de gràfic són a `class-inputs.json` "
        "i `taules/fonts.csv`. El llibre complet de fonts no s'ha d'importar per fer aquests tres gràfics; "
        "els CSV de gràfic tenen, conjuntament, 127 cel·les, incloses les capçaleres.\n\n"
        "Calc ha de crear el gràfic editable i exportar l'SVG; QGIS, crear i exportar el mapa; "
        "Inkscape, importar les peces originals, compondre el màster SVG DIN-A1 i exportar el PDF. "
        "Aquest paquet no acredita cap d'aquestes operacions ni substitueix els seus productors.\n"
    ).encode()
    write_new_tree(root, payloads)
    return {"ok": True, "inputs": root.relative_to(workspace).as_posix(),
            "graphs_generated": False, "chart_tables": tables[:3],
            "map_table": next(item for item in tables if item["path"].startswith("mapa/")),
            "control_vila_seca": focus}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    packet_operations = {"qgis-inputs", "workbook-inputs", "territory-workbook-inputs", "territory-case", "class-inputs"}
    case_operations = {"territory-workbook-inputs", "territory-case", "class-inputs"}
    parser.add_argument("operation", choices=["resources", "check-resources", *sorted(packet_operations)])
    origin = parser.add_mutually_exclusive_group()
    origin.add_argument("--from-local", help="Workspace-relative directory containing the declared data tree")
    origin.add_argument("--fetch", action="store_true", help="Explicitly fetch the immutable, hash-pinned resource bytes")
    parser.add_argument("--output", help="Named sandbox path; required for input-packet operations")
    parser.add_argument("--case", help="Explicit workspace-relative offline territory case; no network acquisition")
    parser.add_argument("--acquisition", help="Explicit retained official acquisition JSON, only for territory-case")
    args = parser.parse_args()
    if Path.cwd().resolve() != WORKSPACE or Path(os.environ.get("MCP_CONSUMER_WORKSPACE", WORKSPACE)).resolve() != WORKSPACE:
        parser.error("Run from the authoritative TIGIT checkout root")
    manifest, digest = load_manifest(SOURCE_ROOT / "recursos.yml")
    if args.operation in packet_operations and (not args.output or args.fetch or args.from_local):
        parser.error(args.operation + " requires --output and already downloaded local inputs")
    if bool(args.case) != (args.operation in case_operations):
        parser.error("--case is required only for explicit territorial or class inputs")
    if bool(args.acquisition) != (args.operation == "territory-case"):
        parser.error("--acquisition is required only for territory-case")
    output = args.output or manifest["snapshot"]
    relative = relative_path(output)
    output_root = {"qgis-inputs": QGIS_INPUT_ROOT, "workbook-inputs": WORKBOOK_ROOT,
                    "territory-workbook-inputs": WORKBOOK_ROOT, "territory-case": CASE_ROOT,
                    "class-inputs": CLASS_INPUT_ROOT}.get(args.operation, RESOURCE_ROOT)
    if not relative.is_relative_to(output_root) or len(relative.parts) != 5:
        parser.error("Output must be one named directory under " + output_root)
    destination = confined(WORKSPACE, output)
    ignored = subprocess.run(["git", "check-ignore", "--quiet", "--no-index", output + "/resources.json"], cwd=WORKSPACE)
    if ignored.returncode != 0:
        parser.error("Generated resource snapshots must be ignored by Git")
    if args.operation == "territory-case":
        result = expand_territory_case(WORKSPACE, SOURCE_ROOT, destination, confined(WORKSPACE, args.case),
                                      confined(WORKSPACE, args.acquisition))
    elif args.operation == "class-inputs":
        result = prepare_class_inputs(WORKSPACE, SOURCE_ROOT, destination, confined(WORKSPACE, args.case))
    elif args.operation == "territory-workbook-inputs":
        result = prepare_territory_workbook_inputs(WORKSPACE, SOURCE_ROOT, destination, confined(WORKSPACE, args.case))
    elif args.operation == "qgis-inputs":
        result = prepare_qgis_inputs(WORKSPACE, SOURCE_ROOT, destination, manifest, digest)
    elif args.operation == "workbook-inputs":
        result = prepare_workbook_inputs(WORKSPACE, SOURCE_ROOT, destination, manifest, digest)
    elif args.operation == "check-resources":
        if args.fetch or args.from_local:
            parser.error("check-resources is read-only and accepts no input mode")
        result = check_snapshot(destination, manifest, digest)
    else:
        source = confined(WORKSPACE, args.from_local) if args.from_local else None
        result = prepare_snapshot(destination, manifest, digest, source=source, fetch=args.fetch)
    print(json.dumps({**result, "snapshot": output, "operation": args.operation}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
