"""Resource preparation must preserve inputs and refuse ambiguous/changed trees."""

import importlib.util
import ast
import argparse
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from types import SimpleNamespace
import sys


spec = importlib.util.spec_from_file_location("tigit_prepare", Path(__file__).resolve().parents[1] / "preparar.py")
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


class ClassroomPresentationTests(unittest.TestCase):
    """HOST logic only: no XLSX save, application, or native qualification."""

    def functions(self, *names, **namespace):
        path = Path(__file__).resolve().parents[1] / "scripts/create_chapter_01_workbook.py"
        tree = ast.parse(path.read_text())
        nodes = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
        self.assertEqual({node.name for node in nodes}, set(names))
        scope = {"Path": Path, **namespace}
        exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)
        return scope

    def fixture(self):
        fields = list(prepare.TERRITORY_METADATA_FIELDS)
        fonts = MagicMock()
        fonts.__getitem__.return_value = [SimpleNamespace(value=value) for value in fields]
        fonts.max_row = 2
        cells = {
            (2, col): SimpleNamespace(value=f"unchanged-{field}", hyperlink=None, data_type="s")
            for col, field in enumerate(fields, 1)
        }
        cells[2, 7].value = "2021"
        cells[2, 16].value = "../raw/territory/originals/idescat/example.csv"
        cells[2, 13].value = "https://www.idescat.cat/"
        fonts.cell.side_effect = lambda row, col: cells[row, col]
        fonts.column_dimensions = {col: SimpleNamespace(hidden=False) for col in ("P", "Q")}
        view = MagicMock()
        view_cells = {}

        def cell(row, col, value=None):
            current = view_cells.setdefault((row, col), SimpleNamespace(value=None, hyperlink=None, style=None))
            if value is not None:
                current.value = value
            return current

        view.cell.side_effect = cell
        view.column_dimensions = {col: SimpleNamespace(width=0) for col in "ABCDEFGH"}
        view.iter_rows.return_value = []
        book = MagicMock()
        book.__getitem__.return_value = fonts
        book.sheetnames = ["Fonts", "municipal"]
        book.index.return_value = 2
        add_sheet = MagicMock(return_value=view)
        scope = self.functions(
            "add_classroom_source_view", TERRITORY_METADATA_FIELDS=prepare.TERRITORY_METADATA_FIELDS,
            add_sheet=add_sheet, Alignment=lambda **kwargs: SimpleNamespace(**kwargs),
        )
        return scope, book, fonts, cells, view, view_cells, add_sheet

    def test_compact_view_has_eight_columns_and_readable_links(self):
        scope, book, fonts, cells, view, view_cells, add_sheet = self.fixture()
        scope["add_classroom_source_view"](book)
        self.assertEqual(add_sheet.call_args.args[2], [
            "Què conté", "Font", "Territori", "Any", "Unitat",
            "Pàgina oficial", "Obre l'original", "Notes",
        ])
        row = view.append.call_args.args[0]
        self.assertEqual(len(row), 8)
        self.assertEqual(row[3], "=Fonts!G2")
        self.assertEqual(row[5:7], ["Obre", "Obre"])
        self.assertEqual(view_cells[2, 7].hyperlink, "../raw/territory/originals/idescat/example.csv")
        self.assertEqual(view_cells[2, 6].hyperlink, "https://www.idescat.cat/")
        self.assertEqual(view_cells[2, 1].hyperlink, "#'Fonts'!A2")
        self.assertNotIn("sha256", " ".join(row))

    def test_full_metadata_cells_are_unchanged_and_administrative_columns_hidden(self):
        scope, book, fonts, cells, view, view_cells, add_sheet = self.fixture()
        before = {key: vars(value).copy() for key, value in cells.items()}
        scope["add_classroom_source_view"](book)
        self.assertEqual(before, {key: vars(value).copy() for key, value in cells.items()})
        self.assertTrue(fonts.column_dimensions["P"].hidden)
        self.assertTrue(fonts.column_dimensions["Q"].hidden)
        self.assertEqual(view.freeze_panes, "A2")
        self.assertEqual(view.auto_filter.ref, "A1:H2")
        self.assertEqual(book.active, 0)
        book.move_sheet.assert_called_once_with(view, offset=-2)

    def test_wrong_fonts_contract_is_refused_before_view_creation(self):
        scope, book, fonts, cells, view, view_cells, add_sheet = self.fixture()
        fonts.__getitem__.return_value = [SimpleNamespace(value="not-the-contract")]
        with self.assertRaisesRegex(ValueError, "Fonts contract"):
            scope["add_classroom_source_view"](book)
        add_sheet.assert_not_called()

    def test_duplicate_view_is_not_silently_overwritten(self):
        scope, book, fonts, cells, view, view_cells, add_sheet = self.fixture()
        book.sheetnames = ["Fonts", "Fonts de consulta"]
        with self.assertRaisesRegex(ValueError, "already exists"):
            scope["add_classroom_source_view"](book)
        add_sheet.assert_not_called()

    def test_option_is_off_by_default_and_explicitly_selectable(self):
        scope = self.functions("parse_args", argparse=argparse, DEFAULT_OUTPUT=Path("unused.xlsx"))
        for argv, expected in [(["--territory"], False), (["--territory", "--classroom-presentation"], True)]:
            with self.subTest(argv=argv), patch.object(sys, "argv", ["create_chapter_01_workbook.py", *argv]):
                self.assertEqual(scope["parse_args"]().classroom_presentation, expected)

    def test_nonterritorial_option_is_refused_before_reading_or_writing(self):
        scope = self.functions("build_workbook")
        with self.assertRaisesRegex(ValueError, "territorial inputs"):
            scope["build_workbook"](Path("must-not-exist.xlsx"), False, classroom_presentation=True)


class ResourceFixture:
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tigit-contract-", dir="/tmp/opencode")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source"
        self.input = self.source / "data/raw/example.csv"
        self.input.parent.mkdir(parents=True)
        self.data = b"code,value\n001,4\n"
        self.input.write_bytes(self.data)
        self.destination = self.root / "snapshot"
        self.manifest = {"source_commit": "a" * 40, "files": [{"path": "data/raw/example.csv", "sha256": prepare.sha256(self.data), "bytes": len(self.data)}]}
        self.digest = "b" * 64


class ResourceContractTests(ResourceFixture, unittest.TestCase):
    def create(self):
        return prepare.prepare_snapshot(self.destination, self.manifest, self.digest, source=self.source)

    def test_copy_and_independent_readonly_check(self):
        self.assertTrue(self.create()["ok"])
        self.assertEqual(self.input.read_bytes(), self.data)
        copied = self.destination / "data/raw/example.csv"
        self.assertEqual(copied.read_bytes(), self.data)
        before = {p: p.read_bytes() for p in self.destination.rglob("*") if p.is_file()}
        self.assertTrue(prepare.check_snapshot(self.destination, self.manifest, self.digest)["ok"])
        self.assertEqual(before, {p: p.read_bytes() for p in before})

    def test_existing_snapshot_is_never_overwritten(self):
        self.create()
        with self.assertRaises(FileExistsError):
            self.create()

    def test_changed_input_fails_before_output_is_created(self):
        self.input.write_bytes(b"code,value\n001,9\n")
        with self.assertRaisesRegex(ValueError, "differs"):
            self.create()
        self.assertFalse(self.destination.exists())

    def test_traversal_and_alias_paths_are_refused(self):
        for value in ("../escape", "/absolute", "data/../escape", "data//raw/x", "data/./raw/x", "data\\x"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                prepare.relative_path(value)

    def test_symlink_input_is_refused(self):
        self.input.unlink()
        original = self.root / "elsewhere.csv"
        original.write_bytes(self.data)
        self.input.symlink_to(original)
        with self.assertRaisesRegex(ValueError, "Symlink"):
            self.create()
        self.assertFalse(self.destination.exists())

    def test_missing_or_extra_snapshot_file_is_refused(self):
        self.create()
        extra = self.destination / "unexpected.csv"
        extra.write_bytes(b"unexpected")
        with self.assertRaisesRegex(ValueError, "undeclared"):
            prepare.check_snapshot(self.destination, self.manifest, self.digest)
        extra.unlink()
        (self.destination / "data/raw/example.csv").unlink()
        with self.assertRaisesRegex(ValueError, "missing"):
            prepare.check_snapshot(self.destination, self.manifest, self.digest)

    def test_altered_snapshot_and_manifest_are_refused(self):
        self.create()
        (self.destination / "data/raw/example.csv").write_bytes(b"different")
        with self.assertRaisesRegex(ValueError, "differs"):
            prepare.check_snapshot(self.destination, self.manifest, self.digest)
        with self.assertRaisesRegex(ValueError, "different resource manifest"):
            prepare.check_snapshot(self.destination, self.manifest, "c" * 64)

    def test_repository_manifest_preserves_twenty_data_inputs_and_one_audit_pdf(self):
        manifest, digest = prepare.load_manifest(Path(__file__).resolve().parents[1] / "recursos.yml")
        self.assertEqual(sum(row["path"].startswith("data/") for row in manifest["files"]), 20)
        self.assertEqual([row["path"] for row in manifest["files"] if not row["path"].startswith("data/")], ["outputs/figures/non-principal-housing-tarragones-2021.pdf"])
        self.assertEqual(len(digest), 64)


class QgisInputTests(ResourceFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        prepare.prepare_snapshot(self.destination, self.manifest, self.digest, source=self.source)
        self.manifest["snapshot"] = "snapshot"
        self.authored = self.root / "authored"
        (self.authored / "activities").mkdir(parents=True)
        self.model = b"raise RuntimeError('The preparation must never execute this model')\n"
        (self.authored / "activities/model.py").write_bytes(self.model)
        self.request = {
            "schema_version": 2,
            "kind": "qgis-practice-request-v2",
            "script": "activities/model.py",
            "inputs": [{"id": "table", "path": "data/raw/example.csv", "sha256": prepare.sha256(self.data)}],
        }
        self.write_request()
        self.packet = self.root / "packet"

    def write_request(self):
        (self.authored / "activity-qgis.json").write_text(json.dumps(self.request), encoding="utf-8")

    def prepare_packet(self):
        return prepare.prepare_qgis_inputs(self.root, self.authored, self.packet, self.manifest, self.digest)

    def test_packet_preserves_source_bytes_and_only_declared_inputs(self):
        result = self.prepare_packet()
        self.assertTrue(result["ok"])
        self.assertEqual((self.packet / "activity-qgis.json").read_bytes(), (self.authored / "activity-qgis.json").read_bytes())
        self.assertEqual((self.packet / "activities/model.py").read_bytes(), self.model)
        self.assertEqual((self.packet / "data/raw/example.csv").read_bytes(), self.data)
        self.assertEqual({p.relative_to(self.packet).as_posix() for p in self.packet.rglob("*") if p.is_file()},
                         {"activity-qgis.json", "activities/model.py", "data/raw/example.csv", "origin.json"})
        with self.assertRaises(FileExistsError):
            self.prepare_packet()

    def test_request_cannot_silently_select_a_different_input_hash(self):
        self.request["inputs"][0]["sha256"] = "f" * 64
        self.write_request()
        with self.assertRaisesRegex(ValueError, "not bound"):
            self.prepare_packet()
        self.assertFalse(self.packet.exists())

    def test_request_cannot_escape_the_authored_source_root(self):
        self.request["script"] = "../outside.py"
        self.write_request()
        with self.assertRaises(ValueError):
            self.prepare_packet()
        self.assertFalse(self.packet.exists())

    def test_modified_resource_snapshot_prevents_packet_creation(self):
        (self.destination / "data/raw/example.csv").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "differs"):
            self.prepare_packet()
        self.assertFalse(self.packet.exists())


class WorkbookInputTests(ResourceFixture, unittest.TestCase):
    def setUp(self):
        super().setUp()
        processed = self.source / "data/processed/derived.csv"
        processed.parent.mkdir(parents=True)
        processed.write_bytes(b"derived\n")
        self.manifest["files"].append({"path": "data/processed/derived.csv", "sha256": prepare.sha256(b"derived\n"), "bytes": 8})
        prepare.prepare_snapshot(self.destination, self.manifest, self.digest, source=self.source)
        self.manifest["snapshot"] = "snapshot"
        self.authored = self.root / "authored"
        (self.authored / "scripts").mkdir(parents=True)
        (self.authored / "preparar.py").write_bytes(b"# source only\n")
        (self.authored / "scripts/requirements.txt").write_bytes(b"openpyxl==3.1.5\n")
        (self.authored / "scripts/model.py").write_bytes(b"raise RuntimeError('must not execute')\n")
        self.run = self.root / prepare.WORKBOOK_ROOT / "run01"
        module_spec = importlib.util.spec_from_file_location("tigit_paths", Path(__file__).resolve().parents[1] / "scripts/practice_paths.py")
        self.paths = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(self.paths)

    def create(self):
        return prepare.prepare_workbook_inputs(self.root, self.authored, self.run, self.manifest, self.digest)

    def selected_run(self):
        return patch.dict(self.paths.os.environ, {"TIGIT_PRACTICE_RUN": self.run.relative_to(self.root).as_posix(), "MCP_CONSUMER_WORKSPACE": str(self.root)})

    def test_copies_only_raw_inputs_and_keeps_the_resource_snapshot_immutable(self):
        self.assertEqual(self.create()["inputs"], 1)
        self.assertEqual({p.relative_to(self.run).as_posix() for p in self.run.rglob("*") if p.is_file()}, {"data/raw/example.csv", "run-inputs.json"})
        (self.run / "data/raw/example.csv").write_bytes(b"run-only edit")
        self.assertTrue(prepare.check_snapshot(self.destination, self.manifest, self.digest)["ok"])
        with self.assertRaises(FileExistsError):
            self.create()

    def test_source_changes_require_a_new_run(self):
        self.create()
        with self.selected_run(), patch.object(self.paths, "WORKSPACE", self.root), patch.object(self.paths.subprocess, "run", return_value=SimpleNamespace(returncode=0)):
            self.assertEqual(self.paths.project_root(), self.run)
            (self.authored / "scripts/model.py").write_bytes(b"changed source")
            with self.assertRaisesRegex(ValueError, "sources changed"):
                self.paths.project_root()

    def test_run_and_explicit_output_cannot_escape_sandbox(self):
        self.create()
        with self.selected_run(), patch.object(self.paths, "WORKSPACE", self.root), patch.object(self.paths.subprocess, "run", return_value=SimpleNamespace(returncode=0)):
            with self.assertRaises(ValueError):
                self.paths.run_path(self.authored / "outside.xlsx")
            with self.assertRaises(FileExistsError):
                self.paths.require_new_output(self.run / "data/raw/example.csv")
            for value in ("_practices/old/run", self.manifest["snapshot"], str(self.run), prepare.WORKBOOK_ROOT + "/../escape"):
                with self.subTest(value=value), patch.dict(self.paths.os.environ, {"TIGIT_PRACTICE_RUN": value}), self.assertRaises(ValueError):
                    self.paths.project_root()

    def test_altered_raw_copy_cannot_be_used_for_pinned_reproduction(self):
        self.create()
        (self.run / "data/raw/example.csv").write_bytes(b"changed observations")
        with self.selected_run(), patch.object(self.paths, "WORKSPACE", self.root):
            with self.assertRaisesRegex(ValueError, "input changed"):
                self.paths.project_root()

    def test_symlinks_and_unignored_runs_are_refused(self):
        self.create()
        with self.selected_run(), patch.object(self.paths, "WORKSPACE", self.root), patch.object(self.paths.subprocess, "run", return_value=SimpleNamespace(returncode=1)):
            with self.assertRaisesRegex(ValueError, "ignored"):
                self.paths.project_root()
            (self.run / "escape").symlink_to(self.source, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "Symlink"):
                self.paths.project_root()

    def test_live_acquisition_requires_explicit_opt_in(self):
        with patch.dict(self.paths.os.environ, {"TIGIT_FETCH_TEACHING_DATA": "0"}):
            with self.assertRaisesRegex(ValueError, "opt-in"):
                self.paths.require_network()


class TerritoryInputTests(ResourceFixture, unittest.TestCase):
    """Bounded synthetic contract fixtures; never student delivery data or GIS runs."""

    def setUp(self):
        super().setUp()
        self.authored = self.root / "authored"
        (self.authored / "scripts").mkdir(parents=True)
        (self.authored / "preparar.py").write_bytes(b"# author-owned source fixture\n")
        (self.authored / "scripts/requirements.txt").write_bytes(b"openpyxl==3.1.5\n")
        (self.authored / "scripts/model.py").write_bytes(b"raise RuntimeError('must not execute')\n")
        self.case = self.root / "sandbox/practiques/tigit-projecte-territorial/cases-fixture/example"
        self.case.mkdir(parents=True)
        self.run = self.root / prepare.WORKBOOK_ROOT / "territory-fixture"
        self.originals = []
        self.metadata = []
        self.jsonstat_sources = {}
        self.territory = {
            "county_code": "13", "municipality_code": "081017", "municipality_count": 1,
            "official_county_name": "Barcelonès", "official_municipality_name": "Hospitalet de Llobregat, l'",
            "role": "student-territory", "directory": "contract-fixture-not-real-county-coverage",
        }
        self.original("originals/idescat/mpiscatalunya.csv",
                      "Municipis\nCodi;Nom;Codi comarca;Nom comarca;\n081017;Hospitalet de Llobregat, l';13;Barcelonès;\n")
        for extension in (".shp", ".shx", ".dbf", ".prj", ".cpg", ".sbn", ".sbx"):
            self.original("originals/icgc/fixture" + extension,
                          "Non-geometric bytes for copy/sidecar contract only\n")
        self.table("dades/codis/municipis-comarca.csv",
                   ["Codi", "Nom", "Codi comarca", "Nom comarca"],
                   [["081017", "Hospitalet de Llobregat, l'", "13", "Barcelonès"]], "vigent")
        self.table("dades/municipis-comarca/t30mun202100.csv",
                   ["Codi", "Nom", "Habitatges"], [["081017", "Hospitalet de Llobregat, l'", ".."]], "2021")
        self.table("dades/comarcal/t30com202100.csv",
                   ["Codi", "Nom", "Habitatges"], [["13", "Barcelonès", ".."]], "2021")
        self.table("dades/municipis-comarca/t396mun202500.csv",
                   ["Codi", "Nom", "Superfície"], [["081017", "Hospitalet de Llobregat, l'", "12,40"]], "2025")
        self.write_case()

    def put(self, value, data):
        path = self.case / value
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)
        return path

    def original(self, value, data):
        path = self.put(value, data)
        self.originals.append({"path": value, "sha256": prepare.sha256(path.read_bytes()), "bytes": path.stat().st_size})

    def table(self, value, headers, rows, period):
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)
        self.put(value, stream.getvalue())
        self.put(str(Path(value).with_suffix(".csvt")), ",".join('"String"' for _ in headers) + "\n")
        original = "originals/idescat/" + Path(value).name
        if original == "originals/idescat/municipis-comarca.csv":
            original = "originals/idescat/mpiscatalunya.csv"
        else:
            official = io.StringIO()
            official.write("Synthetic contract fixture, not course data\n")
            raw_writer = csv.writer(official, delimiter=";")
            raw_writer.writerow(headers)
            raw_writer.writerows(rows)
            self.original(original, official.getvalue())
        raw = (self.case / original).read_bytes()
        level = "comarcal" if "/comarcal/" in value else "municipal"
        url = ("https://www.idescat.cat/codis/?id=50&n=9&lang=ca" if period == "vigent" else
               "https://www.idescat.cat/pub/?id=" + ("inddt" if period == "2025" else "censph")
               + "&n=" + ("396" if period == "2025" else "30")
               + "&geo=" + ("com" if level == "comarcal" else "mun") + "&t=" + period + "00&lang=ca")
        record = dict.fromkeys(prepare.TERRITORY_METADATA_FIELDS, "Contract fixture, not a deliverable")
        record.update({
            "organisme": "Idescat", "dataset": "Fixture", "variable": headers[-1], "unitat": "fixture",
            "ambit": "Barcelonès", "nivell_geografic": level, "periode_dades": period,
            "any_geometria": "2026-01-20", "data_acces": "2026-11-27",
            "url_pagina_oficial": url, "url_descarrega_real": url + "&f=ssv",
            "fitxer_local": value, "original_local_staging": original,
            "sha256_original": prepare.sha256(raw), "clau_unio": "Codi", "tipus_clau": "text",
        })
        self.metadata.append(record)

    def write_case(self):
        self.put("territori.json", json.dumps(self.territory))
        self.put("materials-offline-host.json", json.dumps({
            "kind": "tigit-host-offline-material-inputs", "original_copies": self.originals,
            "metadata_input": "fonts-offline-per-al-llibre.csv",
            "jsonstat_sources": self.jsonstat_sources,
        }))
        stream = io.StringIO()
        writer = csv.DictWriter(stream, fieldnames=prepare.TERRITORY_METADATA_FIELDS)
        writer.writeheader()
        writer.writerows(self.metadata)
        self.put("fonts-offline-per-al-llibre.csv", stream.getvalue())

    def create(self):
        return prepare.prepare_territory_workbook_inputs(self.root, self.authored, self.run, self.case)

    def test_create_only_snapshot_preserves_zeros_absences_and_all_auxiliaries(self):
        original = {p.relative_to(self.case).as_posix(): p.read_bytes() for p in self.case.rglob("*") if p.is_file()}
        result = self.create()
        self.assertTrue(result["ok"])
        copied = self.run / "data/raw/territory"
        for value, data in original.items():
            self.assertEqual((copied / value).read_bytes(), data)
        selected = prepare.read_territory_case(copied)
        self.assertEqual(selected["territory"]["municipality_code"], "081017")
        table = next(t for t in selected["tables"] if t["path"].endswith("t30mun202100.csv"))
        self.assertEqual(table["rows"][0]["Habitatges"], "..")
        self.assertFalse(any(self.run.rglob("*.xlsx")))
        with self.assertRaises(FileExistsError):
            self.create()

    def test_original_hash_mismatch_stops_before_creating_output(self):
        self.put("originals/icgc/fixture.dbf", "changed")
        with self.assertRaisesRegex(ValueError, "Original input differs"):
            self.create()
        self.assertFalse(self.run.exists())

    def test_duplicate_selected_keys_are_not_first_match_accepted(self):
        path = self.case / "dades/municipis-comarca/t30mun202100.csv"
        with path.open("a", encoding="utf-8") as handle:
            handle.write("081017,Hospitalet,..\n")
        with self.assertRaisesRegex(ValueError, "Duplicate keys"):
            self.create()
        self.assertFalse(self.run.exists())

    def test_selected_absence_cannot_be_silently_imputed_as_zero(self):
        path = self.case / "dades/municipis-comarca/t30mun202100.csv"
        path.write_text(path.read_text().replace("..", "0"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "differs from original"):
            self.create()
        self.assertFalse(self.run.exists())

    def test_wrong_official_county_or_numeric_key_is_refused(self):
        for county in ("11", 13):
            with self.subTest(county=county):
                self.territory["county_code"] = county
                self.write_case()
                with self.assertRaises(ValueError):
                    self.create()
                self.assertFalse(self.run.exists())

    def test_missing_offline_sidecar_is_not_replaced_by_a_url(self):
        (self.case / "originals/icgc/fixture.cpg").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.create()
        self.assertFalse(self.run.exists())

    def test_undeclared_period_change_is_refused(self):
        for row in self.metadata:
            if row["fitxer_local"].endswith("t30com202100.csv"):
                row["periode_dades"] = "2022"
        self.write_case()
        with self.assertRaisesRegex(ValueError, "period disagree"):
            self.create()
        self.assertFalse(self.run.exists())

    def test_table_levels_and_path_escape_are_refused(self):
        self.metadata[1]["nivell_geografic"] = "comarcal"
        self.write_case()
        with self.assertRaisesRegex(ValueError, "level disagrees"):
            self.create()
        self.metadata[1]["nivell_geografic"] = "municipal"
        self.metadata[1]["fitxer_local"] = "../outside.csv"
        self.write_case()
        with self.assertRaises(ValueError):
            self.create()
        self.assertFalse(self.run.exists())

    def add_birthplace(self, *, published=True):
        original = {
            "class": "dataset", "id": ["YEAR", "MUN", "PBIRTH", "CONCEPT"],
            "size": [1, 1, 2, 1], "value": [0, None], "status": {"1": ".."},
            "dimension": {
                "YEAR": {"category": {"index": ["2022"], "label": {"2022": "2022"}}},
                "MUN": {"category": {"index": ["081017" if published else "080193"]}},
                "PBIRTH": {"category": {"index": ["ESTR", "TOTAL"], "label": {"ESTR": "estranger", "TOTAL": "total"}}},
                "CONCEPT": {"category": {"index": ["POP"]}},
            },
        }
        raw_path = "originals/idescat/birthplace-2022.json"
        metadata_path = "originals/idescat/birthplace-2022.metadata.json"
        self.original(raw_path, json.dumps(original))
        self.original(metadata_path, json.dumps(original))
        self.jsonstat_sources[raw_path] = {
            "metadata_original": metadata_path,
            "metadata_sha256": prepare.sha256((self.case / metadata_path).read_bytes()),
        }
        url = "https://api.idescat.cat/taules/v2/censph/293/296/mun/data?YEAR=2022"
        fields, rows = prepare.select_jsonstat_rows(
            original, original, {"081017": "Hospitalet de Llobregat, l'"}, "MUN", url,
        )
        path = "dades/municipis-comarca/birthplace-2022.csv"
        self.put(path, prepare.csv_bytes(fields, rows))
        self.put(path + "t", ",".join('"String"' for _ in fields) + "\n")
        metadata = dict(self.metadata[1])
        metadata.update({
            "dataset": "Synthetic birthplace fixture", "variable": "Birthplace", "periode_dades": "2022",
            "url_pagina_oficial": "https://www.idescat.cat/pub/?id=censph&n=293&geo=mun&t=202200&lang=ca",
            "url_descarrega_real": url, "fitxer_local": path, "original_local_staging": raw_path,
            "sha256_original": prepare.sha256((self.case / raw_path).read_bytes()), "clau_unio": "MUN",
        })
        self.metadata.append(metadata)
        self.write_case()
        return path

    def test_new_dimensions_and_source_year_do_not_change_the_base_period(self):
        self.add_birthplace()
        selected = prepare.read_territory_case(self.case)
        self.assertEqual(selected["period"], "2021")
        table = next(table for table in selected["tables"] if "birthplace" in table["path"])
        self.assertEqual(table["key_fields"], ["YEAR", "MUN", "PBIRTH", "CONCEPT"])
        self.assertEqual(table["period"], "2022")
        self.assertEqual([row["value"] for row in table["rows"]], ["0", ""])
        self.assertEqual([row["value_status"] for row in table["rows"]], ["", ".."])

    def test_geography_absent_from_source_keeps_a_separate_explicit_absence(self):
        self.add_birthplace(published=False)
        selected = prepare.read_territory_case(self.case)
        table = next(table for table in selected["tables"] if "birthplace" in table["path"])
        self.assertEqual({row["MUN"] for row in table["rows"]}, {"081017"})
        self.assertTrue(all(row["value"] == "" for row in table["rows"]))
        self.assertTrue(all(row["coverage_status"] == "not_in_published_index" for row in table["rows"]))

    def test_jsonstat_coverage_and_labels_cannot_be_changed_silently(self):
        path = self.add_birthplace(published=False)
        data = (self.case / path).read_text()
        self.put(path, data.replace("not_in_published_index", "published"))
        with self.assertRaisesRegex(ValueError, "coverage differs"):
            self.create()
        self.assertFalse(self.run.exists())

    def test_metadata_drift_is_not_a_new_coverage_authority(self):
        self.add_birthplace()
        self.put("originals/idescat/birthplace-2022.metadata.json", '{"changed": true}')
        with self.assertRaisesRegex(ValueError, "Original input differs"):
            self.create()
        self.assertFalse(self.run.exists())


class SelectedNumberTests(unittest.TestCase):
    def test_absences_are_not_zero_and_percentage_has_no_cross_year_denominator(self):
        self.assertEqual(prepare.source_number("0"), 0)
        self.assertEqual(prepare.source_number("4260.0"), 4260)
        self.assertEqual(prepare.source_number("12,40"), 12.4)
        for value in ("", "..", ":", "-"):
            self.assertIsNone(prepare.source_number(value))
        self.assertIsNone(prepare.share_per_100(None, 10))
        self.assertIsNone(prepare.share_per_100(3, 0))
        self.assertAlmostEqual(prepare.share_per_100(8692, 17417), 49.9052649710053)

    def test_unknown_numeric_notation_is_not_guessed(self):
        for value in ("1.234,50", "=1+2", "NaN", "1e12", "nd"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                prepare.source_number(value)

    def test_csv_schema_and_ranges_preserve_text_keys(self):
        self.assertEqual(prepare.csv_bytes(["key", "value"], [{"key": "081017", "value": None}]),
                         b"key,value\n081017,\n")
        self.assertEqual([prepare.spreadsheet_column(number) for number in (1, 26, 27, 44)], ["A", "Z", "AA", "AR"])
        self.assertEqual(len(prepare.TERRITORY_INDICATORS), 6)
        self.assertGreater(len(prepare.TERRITORY_EXTRA_INDICATORS), 0)


if __name__ == "__main__":
    unittest.main()
