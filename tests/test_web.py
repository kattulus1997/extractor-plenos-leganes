from io import BytesIO

from openpyxl import load_workbook

from extractor_plenos_leganes import web
from extractor_plenos_leganes.models import PARTIES, PageText, VoteRecord


def test_index_contains_multiple_pdf_input(tmp_path) -> None:
    app = web.create_app(tmp_path)
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "multiple" in html
    assert "Arrastra PDFs" in html
    assert "[hidden] { display: none !important; }" in html


def test_extract_multiple_pdfs_returns_download(tmp_path, monkeypatch) -> None:
    def fake_extract_pdf_pages(path):
        return [PageText(page=1, text="texto")]

    def fake_parse_votes_from_pages(pages, source_file=""):
        return [
            VoteRecord(
                source_file=source_file,
                session_date="30 De Abril De 2026",
                page_start=1,
                agenda_item="1",
                reference="2026/1/MOC",
                item_type="Mocion",
                proposer="PSOE",
                area="Sanidad",
                area_confidence="Alta",
                result="APROBAR LA MOCION",
                title="Mocion de prueba",
                party_votes={party: "A favor" for party in PARTIES},
                evidence="Con los votos a favor de todos los grupos.",
            )
        ]

    monkeypatch.setattr(web, "extract_pdf_pages", fake_extract_pdf_pages)
    monkeypatch.setattr(web, "parse_votes_from_pages", fake_parse_votes_from_pages)

    app = web.create_app(tmp_path)
    client = app.test_client()
    response = client.post(
        "/api/extract",
        data={
            "pdfs": [
                (BytesIO(b"%PDF-1.7"), "uno.pdf"),
                (BytesIO(b"%PDF-1.7"), "dos.pdf"),
            ]
        },
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["fileCount"] == 2
    assert payload["recordCount"] == 2
    assert payload["downloadUrl"].startswith("/download/")

    download = client.get(payload["downloadUrl"])
    assert download.status_code == 200
    workbook = load_workbook(BytesIO(download.data), data_only=False)
    assert workbook["Votaciones"].max_row == 3
