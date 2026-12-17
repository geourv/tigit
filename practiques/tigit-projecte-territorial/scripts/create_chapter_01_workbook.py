#!/usr/bin/env python3
"""Create the chapter 1 cumulative workbook scaffold."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


from practice_paths import project_root, run_path
from preparar import (
    confined, read_territory_case, TERRITORY_INDICATORS,
    TERRITORY_EXTRA_INDICATORS, TERRITORY_METADATA_FIELDS,
)

PROJECT_ROOT = project_root()
DEFAULT_OUTPUT = PROJECT_ROOT / "data" / "processed" / "tigit-01-preparacio-dades.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
SECTION_FILL = PatternFill("solid", fgColor="D9EAF7")


def add_sheet(workbook, title, headers, rows=()):
    sheet = workbook.create_sheet(title)
    sheet.append(headers)
    for row in rows:
        sheet.append(row)

    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(vertical="top", wrap_text=True)

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{max(sheet.max_row, 2)}"

    for column, header in enumerate(headers, start=1):
        values = [str(header)] + [str(sheet.cell(row, column).value or "") for row in range(2, sheet.max_row + 1)]
        width = min(max(max(map(len, values)) + 2, 12), 42)
        sheet.column_dimensions[get_column_letter(column)].width = width

    return sheet


def add_territory_inputs(workbook, output: Path) -> None:
    """Add selected offline sources to the same scaffold, not a solved workbook."""
    metadata = json.loads((PROJECT_ROOT / "run-inputs.json").read_bytes())
    if metadata.get("territory_inputs") != "data/raw/territory":
        raise ValueError("--territory requires an explicit territory-inputs run")
    case_root = confined(PROJECT_ROOT, metadata["territory_inputs"])
    case = read_territory_case(case_root)
    territory = case["territory"]

    def local_link(value: str) -> str:
        return Path(os.path.relpath(confined(case_root, value), output.parent)).as_posix()

    def refresh_filter(sheet):
        sheet.auto_filter.ref = f"A1:{get_column_letter(sheet.max_column)}{max(sheet.max_row, 2)}"

    def text_rows(sheet, fields, rows):
        for row in rows:
            sheet.append([row[field] for field in fields])
            for cell in sheet[sheet.max_row]:
                cell.data_type = "s"
        for column, field in enumerate(fields, 1):
            if field in {"Codi", "Codi comarca", "MUN", "COM", "CODIMUNI", "CODICOMAR"}:
                for cells in sheet.iter_rows(min_col=column, max_col=column):
                    cells[0].number_format = "@"
        refresh_filter(sheet)

    for table in case["tables"]:
        sheet = add_sheet(workbook, table["sheet"], table["fields"])
        text_rows(sheet, table["fields"], table["rows"])

    fonts = add_sheet(workbook, "Fonts", list(TERRITORY_METADATA_FIELDS))
    for source in case["metadata"]:
        row = dict(source)
        for field in ("fitxer_local", "original_local_staging"):
            row[field] = local_link(source[field])
        fonts.append([row[field] for field in TERRITORY_METADATA_FIELDS])
        for column, field in enumerate(TERRITORY_METADATA_FIELDS, 1):
            cell = fonts.cell(fonts.max_row, column)
            cell.data_type = "s"
            if field in {"url_pagina_oficial", "url_descarrega_real", "url_llicencia",
                         "fitxer_local", "original_local_staging"}:
                cell.hyperlink = row[field]
                cell.style = "Hyperlink"
    refresh_filter(fonts)

    add_sheet(workbook, "Metadades", ["property", "value", "notes"], [
        ["municipality_code", territory["municipality_code"], "Text de sis caràcters"],
        ["municipality_name", territory["official_municipality_name"], "Nomenclàtor oficial descarregat"],
        ["county_code", territory["county_code"], "Text de dos caràcters"],
        ["county_name", territory["official_county_name"], "Pertinença oficial comprovada"],
        ["county_municipalities", territory["municipality_count"], "Unitat municipal, no files comarcals"],
        ["recipient", territory["role"], "Material inicial; la demostració es manté separada"],
        ["statistical_period", case["period"], "Habitatge, població i allotjament turístic"],
        ["source_period_policy", "Cada taula conserva el seu període", "No imposar l'any base a origen, activitat, sectors o renda"],
        ["surface_period", case["surface_period"], "C07/C14: compatibilitat temporal no resolta automàticament"],
        ["geometry_date", case["geometry_date"], "No reetiquetar l'any de geometria com el període estadístic"],
        ["crs", "EPSG:25831", "ETRS89 / UTM 31N, producte ICGC seleccionat"],
        ["missing_values", "Conservar absències i símbols originals", "No imputar zeros"],
        ["workbook_stage", "Entrades inicials editables", "Sense indicadors ni totals calculats"],
        ["portability", "Reobertura nativa pendent", "No acredita Calc/Excel/QGIS ni un offlinePASS"],
    ])
    for row in (2, 4):
        workbook["Metadades"].cell(row, 2).number_format = "@"
    add_sheet(workbook, "Indicadors", ["field", "definition", "unit", "conditions"],
               [(*item, "Conservar components i absències; denominador positiu; C07/C14 per a densitat")
                for item in (*TERRITORY_INDICATORS, *TERRITORY_EXTRA_INDICATORS)])
    periods = add_sheet(workbook, "Periodes", ["table", "geographic_level", "period", "units"])
    coverage = add_sheet(workbook, "Cobertura", [
        "table", "expected_geographies", "published_geographies", "unpublished_keys", "published_null_cells",
    ])
    for table in case["tables"]:
        units = sorted({row["unitat"] for row in case["metadata"] if row["fitxer_local"] == table["path"]})
        periods.append([table["sheet"], table["level"], table["period"], "; ".join(units)])
        if "coverage_status" in table["fields"]:
            keys = {row[table["key"]] for row in table["rows"]}
            missing = {row[table["key"]] for row in table["rows"] if row["coverage_status"] != "published"}
            coverage.append([
                table["sheet"], len(keys), len(keys - missing), "; ".join(sorted(missing)),
                sum(row["value"] == "" and row["coverage_status"] == "published" for row in table["rows"]),
            ])
    refresh_filter(periods)
    refresh_filter(coverage)

    project = workbook["project"]
    properties = {project.cell(row, 1).value: row for row in range(2, project.max_row + 1)}
    project.cell(properties["case_territory"], 2,
                 territory["official_county_name"] + " — " + territory["official_municipality_name"])
    project.cell(properties["reference_period"], 2, case["period"])
    project.append(["municipality_code", territory["municipality_code"], "Clau textual oficial"])
    project.cell(project.max_row, 2).number_format = "@"
    project.append(["county_code", territory["county_code"], "Clau textual oficial"])
    project.cell(project.max_row, 2).number_format = "@"

    # Preserve the chapter-01 interfaces; preparation/calculation remains students' work.
    for original, scope, prefix in (
        ("source_codes", "codis", "municipis-comarca"),
        ("source_housing", "municipis-comarca", "t30mun"),
        ("source_surface", "municipis-comarca", "t396mun"),
    ):
        table = next(table for table in case["tables"]
                     if Path(table["path"]).parts[1] == scope and Path(table["path"]).name.startswith(prefix))
        text_rows(workbook[original], table["fields"], table["rows"])
    codes = workbook["source_codes"]
    for row in codes.iter_rows(min_row=2, values_only=True):
        workbook["municipal"].append([row[0], row[1], row[2], row[3]] + [None] * 9)
    for row in workbook["municipal"].iter_rows(min_row=2):
        row[0].number_format = row[2].number_format = "@"
    refresh_filter(workbook["municipal"])

    sources = workbook["sources"]
    sources.delete_rows(2, sources.max_row)
    seen = set()
    for row in case["metadata"]:
        raw_file = row["original_local_staging"]
        if raw_file in seen:
            continue
        seen.add(raw_file)
        filename = Path(raw_file).name
        identity = ("idescat_codes" if filename == "mpiscatalunya.csv"
                    else "idescat_housing_2021" if filename.startswith("t30mun")
                    else "idescat_surface" if filename.startswith("t396mun")
                    else "idescat_population_2021" if filename.startswith("poblacio-edat-municipis-")
                    else filename)
        sources.append([identity, row["organisme"], row["dataset"], row["url_pagina_oficial"],
                        row["periode_dades"], row["data_acces"], row["llicencia"],
                        Path(raw_file).suffix.lstrip("."), row["ambit"], local_link(raw_file), row["notes"]])
        for cell in sources[sources.max_row]:
            cell.data_type = "s"
        for column in (4, 10):
            cell = sources.cell(sources.max_row, column)
            cell.hyperlink = cell.value
            cell.style = "Hyperlink"
    refresh_filter(sources)
    for identity in ("C07", "C14"):
        workbook["checks"].append([identity, "Fonts/Metadades", "Compatibilitat temporal",
                                   "Justificació explícita",
                                   "Superfície " + case["surface_period"] + "; estadística " + case["period"]
                                   + "; geometria " + case["geometry_date"],
                                   "REVISAR", "No es calcula ni s'aprova la densitat amb aquest scaffold"])
    refresh_filter(workbook["checks"])


def add_classroom_source_view(workbook) -> None:
    """Add a compact reading view without changing the full source metadata."""
    fonts = workbook["Fonts"]
    if [cell.value for cell in fonts[1]] != list(TERRITORY_METADATA_FIELDS):
        raise ValueError("Classroom presentation requires the original Fonts contract")
    if "Fonts de consulta" in workbook.sheetnames:
        raise ValueError("Classroom source view already exists")
    view = add_sheet(workbook, "Fonts de consulta", [
        "Què conté", "Font", "Territori", "Any", "Unitat",
        "Pàgina oficial", "Obre l'original", "Notes",
    ])
    for row in range(2, fonts.max_row + 1):
        view.append([
            f'=Fonts!B{row}&" — "&Fonts!C{row}',
            f"=Fonts!A{row}", f"=Fonts!E{row}", f"=Fonts!G{row}",
            f"=Fonts!D{row}", "Obre", "Obre", f"=Fonts!T{row}",
        ])
        for destination, original in ((6, 13), (7, 16)):
            source = fonts.cell(row, original)
            target = source.hyperlink.target if source.hyperlink else source.value
            if not target:
                view.cell(row, destination, "")
                continue
            cell = view.cell(row, destination)
            cell.hyperlink = target
            cell.style = "Hyperlink"
        view.cell(row, 1).hyperlink = f"#'Fonts'!A{row}"
        view.cell(row, 1).style = "Hyperlink"
    view.freeze_panes = "A2"
    view.auto_filter.ref = f"A1:H{max(fonts.max_row, 2)}"
    for column, width in zip("ABCDEFGH", (40, 28, 22, 14, 18, 16, 20, 55)):
        view.column_dimensions[column].width = width
    for row in view.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    fonts.column_dimensions["P"].hidden = True
    fonts.column_dimensions["Q"].hidden = True
    workbook.move_sheet(view, offset=-workbook.index(view))
    workbook.active = 0


def build_workbook(
    output: Path, force: bool, *, territory: bool = False,
    classroom_presentation: bool = False,
) -> None:
    if classroom_presentation and not territory:
        raise ValueError("Classroom presentation requires territorial inputs")
    selected = json.loads((PROJECT_ROOT / "run-inputs.json").read_bytes())
    if bool(selected.get("territory_inputs")) != territory:
        raise ValueError("Select the workbook mode matching the explicit input run")
    if output.exists() and not force:
        raise SystemExit(f"Refusing to overwrite existing workbook: {output}")

    output.parent.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    workbook.remove(workbook.active)

    project = add_sheet(
        workbook,
        "project",
        ["property", "value", "notes"],
        [
            ["project_name", "tigit-projecte-territorial", "Identitat estable del projecte"],
            ["chapter_snapshot", "01", "Fita de preparació de dades"],
            ["case_territory", "Tarragonès", "Cas de demostració; contrastar l'ortografia amb la font oficial"],
            ["territorial_unit", "municipi", "Una fila analítica per municipi"],
            ["reference_period", "2021", "Període representat per les dades de població i habitatge"],
            ["working_language", "ca", "El català és la llengua de treball"],
            ["spreadsheet_application", "", "Anotar Calc o Excel i la versió utilitzada"],
            ["regional_configuration", "", "Anotar els separadors decimals i de fórmules"],
            ["author", "", "Cal indicar l'autoria per poder produir captures docents"],
            ["question", "Com es distribueixen la població i el parc d'habitatges entre els municipis?", "Pregunta descriptiva inicial"],
        ],
    )
    project.column_dimensions["B"].width = 68
    project.column_dimensions["C"].width = 52

    source_headers = [
        "source_id",
        "producer",
        "title",
        "url",
        "reference_period",
        "access_date",
        "license",
        "format",
        "selection",
        "raw_file",
        "notes",
    ]
    add_sheet(
        workbook,
        "sources",
        source_headers,
        [
            [
                "idescat_population_2021",
                "Idescat",
                "Població. Per sexe i edat any a any",
                "https://www.idescat.cat/pub/?id=censph&n=10&lang=ca",
                "2021",
                "",
                "",
                "",
                "Municipis del Tarragonès; 2021; edats simples; total de tots els sexes",
                "",
                "La versió docent conserva també la consulta reproduïble de l'API",
            ],
            [
                "idescat_housing_2021",
                "Idescat",
                "Habitatges. Per tipus d'habitatge",
                "https://www.idescat.cat/pub/?id=censph&n=30&lang=ca",
                "2021",
                "",
                "",
                "",
                "Tots els municipis; total; principals; no principals",
                "",
                "Revisar les notes de confidencialitat i arrodoniment",
            ],
            [
                "idescat_codes",
                "Idescat",
                "Codis de municipis i comarques",
                "https://www.idescat.cat/codis/?id=50&n=9&lang=ca",
                "",
                "",
                "",
                "",
                "Municipis i comarca corresponent",
                "",
                "Els codis municipals s'han d'importar com a text",
            ],
            [
                "idescat_surface",
                "Idescat",
                "Superfície, densitat i entitats singulars",
                "https://www.idescat.cat/pub/?id=inddt&n=396&lang=ca",
                "",
                "",
                "",
                "",
                "Superfície municipal",
                "",
                "Registrar el període o la data d'actualització de la taula",
            ],
        ],
    )

    dictionary_rows = [
        ["municipality_code", "municipal", "Codi de municipi", "text", "", "idescat_codes", "No substituir per zero", "Clau oficial de sis caràcters per a les unions"],
        ["municipality_name", "municipal", "Municipi", "text", "", "idescat_codes", "No substituir", "Nom oficial del municipi"],
        ["county_code", "municipal", "Codi de comarca", "text", "", "idescat_codes", "No substituir", "Clau utilitzada per filtrar el territori d'estudi"],
        ["county_name", "municipal", "Comarca", "text", "", "idescat_codes", "No substituir", "Nom oficial de la comarca"],
        ["population_total", "municipal", "Població total", "integer", "persones", "idescat_population_2021", "Preservar absent", "Població resident durant el període de referència"],
        ["population_0_14", "municipal", "Població de 0 a 14 anys", "integer", "persones", "idescat_population_2021", "Preservar absent", "Població d'edats joves"],
        ["population_15_64", "municipal", "Població de 15 a 64 anys", "integer", "persones", "idescat_population_2021", "Preservar absent", "Interval d'edat central de la demostració"],
        ["population_65_plus", "municipal", "Població de 65 anys o més", "integer", "persones", "idescat_population_2021", "Preservar absent", "Població d'edats avançades"],
        ["housing_total", "municipal", "Habitatges totals", "integer", "habitatges", "idescat_housing_2021", "Preservar absent", "Parc total d'habitatges"],
        ["housing_main", "municipal", "Habitatges principals", "integer", "habitatges", "idescat_housing_2021", "Preservar absent", "Habitatges principals"],
        ["housing_non_main", "municipal", "Habitatges no principals", "integer", "habitatges", "idescat_housing_2021", "Preservar absent", "Habitatges d'ús ocasional i buits; no equivalen a habitatges turístics"],
        ["surface_km2", "municipal", "Superfície", "decimal", "km²", "idescat_surface", "Preservar absent", "Superfície municipal que després actuarà com a denominador"],
    ]
    add_sheet(
        workbook,
        "dictionary",
        ["field", "sheet", "label", "type", "unit", "source_id", "missing_treatment", "definition"],
        dictionary_rows,
    )

    add_sheet(
        workbook,
        "source_codes",
        ["Codi", "Nom", "Codi comarca", "Nom comarca"],
    )
    add_sheet(
        workbook,
        "source_surface",
        ["Codi", "Nom", "Superfície (km²)", "Densitat (hab./km²)", "Entitats singulars població (nombre)"],
    )
    add_sheet(
        workbook,
        "source_population",
        ["YEAR", "MUN", "AGE", "SEX", "CONCEPT", "value", "status"],
    )
    add_sheet(
        workbook,
        "source_housing",
        ["Codi", "Nom", "Habitatges familiars convencionals principals", "Habitatges familiars convencionals no principals", "Habitatges familiars convencionals", "Habitatges familiars no convencionals (allotjaments)", "Total habitatges familiars", "Establiments col·lectius"],
    )
    add_sheet(
        workbook,
        "prepared_codes",
        ["raw_municipality", "municipality_code", "municipality_name", "county_code", "county_name", "import_notes"],
    )
    add_sheet(
        workbook,
        "prepared_surface",
        ["raw_municipality", "municipality_code", "municipality_name", "surface_km2", "value_status", "import_notes"],
    )
    add_sheet(
        workbook,
        "prepared_population",
        [
            "year",
            "municipality_code",
            "municipality_name",
            "age_code",
            "age_label",
            "age_years",
            "population_total_sex",
            "value_status",
            "import_notes",
        ],
    )
    add_sheet(
        workbook,
        "prepared_housing",
        [
            "raw_municipality",
            "municipality_code",
            "municipality_name",
            "housing_total",
            "housing_main",
            "housing_non_main",
            "value_status",
            "import_notes",
        ],
    )

    checks = add_sheet(
        workbook,
        "checks",
        ["check_id", "scope", "test", "expected", "observed", "status", "notes"],
        [
            ["C01", "source_codes", "Files de dades importades", "> 0", "", "PENDENT", "Completar després de la importació"],
            ["C02", "prepared_codes", "Codis municipals únics", "Un codi per municipi", "", "PENDENT", "Utilitzar un filtre o una taula dinàmica"],
            ["C03", "municipal", "Files de la comarca seleccionada", "Contrastar amb la font oficial", "", "PENDENT", "Filtrar pel codi de comarca, no només pel nom"],
            ["C04", "municipal", "Codis municipals duplicats", "0", "", "PENDENT", "No eliminar duplicats sense diagnosticar-los"],
            ["C05", "municipal", "Valors obligatoris absents", "0 o documentats", "", "PENDENT", "Distingir una dada no disponible d'un zero observat"],
            ["C06", "municipal", "Grups d'edat respecte del total publicat", "Explicar les diferències", "", "PENDENT", "No forçar la coincidència de components arrodonits"],
        ],
    )
    for cell in checks[2]:
        cell.fill = SECTION_FILL

    add_sheet(
        workbook,
        "municipal",
        [
            "municipality_code",
            "municipality_name",
            "county_code",
            "county_name",
            "population_total",
            "population_0_14",
            "population_15_64",
            "population_65_plus",
            "housing_total",
            "housing_main",
            "housing_non_main",
            "surface_km2",
            "preparation_notes",
        ],
    )
    if territory:
        add_territory_inputs(workbook, output)
    if classroom_presentation:
        add_classroom_source_view(workbook)
    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True
    workbook.calculation.calcMode = "auto"
    workbook.save(output)


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--territory", action="store_true", help="Use a create-only offline territorial input run")
    parser.add_argument(
        "--classroom-presentation", action="store_true",
        help="Add a compact Fonts de consulta view; keep full metadata and hide administrative columns",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if args.territory and args.force:
        raise SystemExit("Territorial workbooks are create-only; choose a new run")
    build_workbook(
        run_path(args.output), args.force, territory=args.territory,
        classroom_presentation=args.classroom_presentation,
    )
    print(args.output)
