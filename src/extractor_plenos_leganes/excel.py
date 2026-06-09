from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo

from .models import AREAS, PARTIES, VOTE_VALUES, VoteRecord


HEADERS = [
    "id",
    "archivo",
    "fecha_pleno",
    "pagina",
    "punto",
    "referencia",
    "tipo",
    "proponente",
    "area_sugerida",
    "confianza_area",
    "resultado",
    "titulo",
    *PARTIES,
    "partidos_en_contra",
    "requiere_revision",
    "notas_revision",
]


def write_workbook(records: list[VoteRecord], output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    workbook.calculation.calcMode = "auto"
    workbook.calculation.fullCalcOnLoad = True
    workbook.calculation.forceFullCalc = True
    ws = workbook.active
    ws.title = "Votaciones"
    evidence_ws = workbook.create_sheet("Evidencia")
    summary_ws = workbook.create_sheet("Resumen")
    lists_ws = workbook.create_sheet("Listas")

    build_lists_sheet(lists_ws)
    build_votes_sheet(ws, records)
    build_summary_sheet(summary_ws, ws.max_row)
    build_evidence_sheet(evidence_ws, records)

    workbook.save(output)
    return output


def build_votes_sheet(ws, records: list[VoteRecord]) -> None:
    ws.append(HEADERS)
    party_start_col = HEADERS.index(PARTIES[0]) + 1
    party_end_col = party_start_col + len(PARTIES) - 1

    for row_index, record in enumerate(records, start=2):
        row = [
            row_index - 1,
            record.source_file,
            record.session_date,
            record.page_start,
            record.agenda_item,
            record.reference,
            record.item_type,
            record.proposer,
            record.area,
            record.area_confidence,
            record.result,
            record.title,
            *[record.party_votes.get(party, "No consta") for party in PARTIES],
            against_formula(row_index, party_start_col),
            review_formula(row_index, party_start_col, party_end_col),
            "",
        ]
        ws.append(row)

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in ws[1]:
        cell.font = Font(color="FFFFFF", bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False

    widths = {
        "A": 7,
        "B": 24,
        "C": 18,
        "D": 9,
        "E": 8,
        "F": 18,
        "G": 22,
        "H": 18,
        "I": 24,
        "J": 16,
        "K": 26,
        "L": 70,
        "M": 15,
        "N": 15,
        "O": 15,
        "P": 15,
        "Q": 15,
        "R": 15,
        "S": 26,
        "T": 18,
        "U": 38,
    }
    for column, width in widths.items():
        ws.column_dimensions[column].width = width

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    max_row = max(ws.max_row, 200)
    vote_validation = DataValidation(type="list", formula1="=Listas!$A$2:$A$7", allow_blank=False)
    area_validation = DataValidation(type="list", formula1="=Listas!$C$2:$C$14", allow_blank=True)
    review_validation = DataValidation(type="list", formula1='"Si,No"', allow_blank=False)
    ws.add_data_validation(vote_validation)
    ws.add_data_validation(area_validation)
    ws.add_data_validation(review_validation)
    vote_validation.add(f"M2:R{max_row}")
    area_validation.add(f"I2:I{max_row}")
    review_validation.add(f"T2:T{max_row}")

    red = PatternFill("solid", fgColor="F4CCCC")
    green = PatternFill("solid", fgColor="D9EAD3")
    yellow = PatternFill("solid", fgColor="FFF2CC")
    purple = PatternFill("solid", fgColor="D9D2E9")
    ws.conditional_formatting.add(f"M2:R{max_row}", CellIsRule(operator="equal", formula=['"En contra"'], fill=red))
    ws.conditional_formatting.add(f"M2:R{max_row}", CellIsRule(operator="equal", formula=['"A favor"'], fill=green))
    ws.conditional_formatting.add(f"M2:R{max_row}", CellIsRule(operator="equal", formula=['"Abstencion"'], fill=yellow))
    ws.conditional_formatting.add(f"M2:R{max_row}", CellIsRule(operator="equal", formula=['"Dividido"'], fill=purple))

    if ws.max_row >= 2:
        table = Table(displayName="TablaVotaciones", ref=f"A1:U{ws.max_row}")
        style = TableStyleInfo(name="TableStyleMedium2", showFirstColumn=False, showLastColumn=False, showRowStripes=True)
        table.tableStyleInfo = style
        ws.add_table(table)


def against_formula(row_index: int, party_start_col: int) -> str:
    parts = []
    for offset, party in enumerate(PARTIES):
        column_letter = chr(ord("A") + party_start_col + offset - 1)
        parts.append(f'IF({column_letter}{row_index}="En contra","{party}","")')
    return f'=TEXTJOIN(", ",TRUE,{",".join(parts)})'


def review_formula(row_index: int, party_start_col: int, party_end_col: int) -> str:
    start = chr(ord("A") + party_start_col - 1)
    end = chr(ord("A") + party_end_col - 1)
    return f'=IF(COUNTIF({start}{row_index}:{end}{row_index},"No consta")+COUNTIF({start}{row_index}:{end}{row_index},"Dividido")>0,"Si","No")'


def build_evidence_sheet(ws, records: list[VoteRecord]) -> None:
    ws.append(["id", "pagina", "punto", "titulo", "evidencia_voto"])
    for index, record in enumerate(records, start=1):
        ws.append([index, record.page_start, record.agenda_item, record.title, record.evidence])
    ws.freeze_panes = "A2"
    ws.column_dimensions["A"].width = 7
    ws.column_dimensions["B"].width = 9
    ws.column_dimensions["C"].width = 8
    ws.column_dimensions["D"].width = 70
    ws.column_dimensions["E"].width = 120
    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def build_summary_sheet(ws, votes_max_row: int) -> None:
    ws["A1"] = "Resumen automatico"
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([])
    ws.append(["Partido", "A favor", "En contra", "Abstencion", "Dividido", "No consta"])
    for cell in ws[3]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="1F4E78")

    party_columns = {party: chr(ord("M") + index) for index, party in enumerate(PARTIES)}
    for row_index, party in enumerate(PARTIES, start=4):
        column = party_columns[party]
        ws.append(
            [
                party,
                f'=COUNTIF(Votaciones!{column}2:{column}{votes_max_row},"A favor")',
                f'=COUNTIF(Votaciones!{column}2:{column}{votes_max_row},"En contra")',
                f'=COUNTIF(Votaciones!{column}2:{column}{votes_max_row},"Abstencion")',
                f'=COUNTIF(Votaciones!{column}2:{column}{votes_max_row},"Dividido")',
                f'=COUNTIF(Votaciones!{column}2:{column}{votes_max_row},"No consta")',
            ]
        )
    ws.column_dimensions["A"].width = 18
    for column in "BCDEF":
        ws.column_dimensions[column].width = 15


def build_lists_sheet(ws) -> None:
    ws.append(["sentido_voto", "", "areas"])
    for index, value in enumerate(VOTE_VALUES, start=2):
        ws.cell(row=index, column=1, value=value)
    for index, area in enumerate(AREAS, start=2):
        ws.cell(row=index, column=3, value=area)
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.sheet_state = "hidden"
