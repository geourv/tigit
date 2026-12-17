"""Build the standalone residential demonstration from the territorial input XLSX."""

import argparse
from contextlib import closing
import hashlib
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


def reference_totals(reference: Path):
    """Read the independent control totals from the unchanged edition workbook."""
    digest = hashlib.sha256(reference.read_bytes()).hexdigest()
    if digest != "2b01f8ef6a59843fab8722464a567bb285b7580ca79480ea4a05393f62312f62":
        raise ValueError("Provide the original 2021 territorial workbook with --reference")
    with closing(load_workbook(reference, read_only=True, data_only=True)) as book:
        rows = book["mc_t30mun202100"].values
        columns = next(rows)
        total_column = columns.index("Habitatges familiars convencionals")
        non_main_column = columns.index("Habitatges familiars convencionals no principals")
        total = 0
        non_main = 0
        for row in rows:
            total += int(row[total_column])
            non_main += int(row[non_main_column])
    return total, non_main


def build(source: Path, output: Path, reference: Path = None):
    if output.exists():
        raise FileExistsError(output)
    expected_total, expected_non_main = reference_totals(reference or source)
    original = load_workbook(source, read_only=True, data_only=True)
    housing_sheet = "mc_t30mun202100"
    hut_sheet = "mc_t16722mun202100"
    housing = list(original[housing_sheet].values)
    huts = list(original[hut_sheet].values)
    metadata = dict((r[0], r[1]) for r in list(original["Metadades"].values)[1:])
    if str(metadata["municipality_code"]) != "431711" or len(housing) != 23:
        raise ValueError("Expected the Vila-seca 2021 input, including all 22 municipalities")
    if list(huts[0]) != ["Codi", "Nom", "Establiments", "Places"]:
        raise ValueError("Unexpected tourist capacity schema")
    codes = {r[0] for r in housing[1:]}
    if len(codes) != 22 or codes != {r[0] for r in huts[1:]}:
        raise ValueError("Municipality coverage differs between sources")
    book = Workbook()
    data = book.active
    data.title = "Dades"
    controls = book.create_sheet("Controls")
    census = book.create_sheet("Habitatge2021")
    hut = book.create_sheet("HUT2021")
    sources = book.create_sheet("Fonts")
    for sheet, rows in ((census, housing), (hut, huts)):
        sheet.append(rows[0])
        for code, name, *counts in rows[1:]:
            sheet.append([str(code), name, *map(int, counts)])
    fields = list(housing[0])
    total = get_column_letter(1 + fields.index("Habitatges familiars convencionals"))
    non_main = get_column_letter(1 + fields.index("Habitatges familiars convencionals no principals"))
    data.append(["CODIMUNI", "NOMMUNI", "CODICOMAR", "HAB_ANY", "HAB_TOT", "HAB_NPR", "HAB_NP_PCT", "Files amb el mateix codi"])
    for n in range(2, 24):
        data.append([f"=Habitatge2021!A{n}", f"=Habitatge2021!B{n}", "36", 2021,
                     f"=Habitatge2021!{total}{n}", f"=Habitatge2021!{non_main}{n}",
                     f'=IF(E{n}>0,100*F{n}/E{n},NA())', f"=COUNTIF(A$2:A$23,A{n})"])
        data[f"G{n}"].number_format = "0.00"
    controls.append(["Comprovació", "Resultat", "Esperat"])
    tests = [
        ("Municipis", "=COUNTA(Dades!A2:A23)", 22),
        ("Codis buits", "=COUNTBLANK(Dades!A2:A23)", 0),
        ("Files amb codi repetit", '=COUNTIF(Dades!H2:H23,">1")', 0),
        ("Totals numèrics", "=COUNT(Dades!E2:E23)", 22),
        ("No principals numèrics", "=COUNT(Dades!F2:F23)", 22),
        ("Total convencional", "=SUM(Dades!E2:E23)", expected_total),
        ("No principals", "=SUM(Dades!F2:F23)", expected_non_main),
        ("Percentatge comarcal", "=100*B8/B7", 100*expected_non_main/expected_total),
    ]
    for test in tests:
        controls.append(test)
    for address in ("B9", "C9"):
        controls[address].number_format = "0.00"
    sources.append(["Full", "Taula d’Idescat", "Any", "Territori i unitat", "Font"])
    for sheet, table, dataset, unit in [(census, 30, "censph", "habitatges"), (hut, 16722, "turall", "establiments i places")]:
        sources.append([sheet.title, table, 2021, f"22 municipis del Tarragonès; {unit}",
                        f"https://www.idescat.cat/pub/?id={dataset}&n={table}&geo=mun&t=202100&lang=ca"])
    for sheet in book:
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="185960")
        for column in sheet.columns:
            widths = [len(str(c.value)) for c in column if c.data_type != "f"]
            sheet.column_dimensions[column[0].column_letter].width = min(74, max([15, *widths]) + 3)
    data.column_dimensions["B"].width = 28
    output.parent.mkdir(parents=True, exist_ok=True)
    book.save(output)
    original.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reference", type=Path,
                        help="Original territorial input for the controls (defaults to source)")
    args = parser.parse_args()
    build(args.source, args.output, args.reference)
