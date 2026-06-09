from pathlib import Path

from openpyxl import load_workbook

from extractor_plenos_leganes.excel import write_workbook
from extractor_plenos_leganes.models import PARTIES, VoteRecord


def test_write_workbook_with_dropdowns(tmp_path: Path) -> None:
    record = VoteRecord(
        source_file="pleno.pdf",
        session_date="30 De Abril De 2026",
        page_start=4,
        agenda_item="1",
        reference="2026/4R/PLE",
        item_type="Acta",
        proposer="Secretaria",
        area="Actas y procedimiento",
        area_confidence="Media",
        result="APROBAR EL ACTA",
        title="APROBACION DEL ACTA",
        party_votes={party: "A favor" for party in PARTIES},
        evidence="Los senores reunidos por unanimidad acordaron aprobar el acta.",
    )
    output = write_workbook([record], tmp_path / "salida.xlsx")
    workbook = load_workbook(output, data_only=False)
    assert {"Votaciones", "Evidencia", "Resumen", "Listas"} <= set(workbook.sheetnames)
    ws = workbook["Votaciones"]
    assert ws["M2"].value == "A favor"
    assert ws["S2"].value.startswith("=TEXTJOIN")
    assert len(ws.data_validations.dataValidation) >= 3
