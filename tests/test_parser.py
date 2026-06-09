from extractor_plenos_leganes.models import PageText
from extractor_plenos_leganes.parser import DocumentIndex, find_agenda_items, parse_party_votes, parse_votes_from_pages


def test_parse_group_votes_with_abstention() -> None:
    evidence = """
    Con los votos a favor de los/as ocho Sres./as. Concejales/as asistentes
    del Grupo Municipal Popular, los/as siete Sres./as. Concejales/as asistentes
    del Grupo Municipal Socialista y los/as tres Sres./as. Concejales/as del
    Grupo Municipal Mas Madrid Leganes.
    Y las abstenciones de las dos Sras. Concejalas del Grupo Municipal Vox Leganes.
    """
    votes = parse_party_votes(evidence)
    assert votes["PP"] == "A favor"
    assert votes["PSOE"] == "A favor"
    assert votes["Mas Madrid"] == "A favor"
    assert votes["Vox"] == "Abstencion"
    assert votes["ULEG"] == "No consta"


def test_parse_split_group_vote() -> None:
    evidence = """
    Con los votos a favor de la Sra. Tejero Oller Concejala del Grupo Municipal Vox Leganes
    y la Sra. Pulido Ocana Concejala del Grupo Municipal Podemos - Izquierda Unida-Alianza Verde.
    Los votos en contra de los/as dos Sres./as. Concejales/as asistentes
    del Grupo Municipal Union por Leganes-ULEG y el Sr. Garcia Muga Concejal
    del Grupo Municipal Podemos - Izquierda Unida-Alianza Verde.
    """
    votes = parse_party_votes(evidence)
    assert votes["Vox"] == "A favor"
    assert votes["ULEG"] == "En contra"
    assert votes["Podemos"] == "Dividido"


def test_parse_vote_record_from_agenda_item() -> None:
    pages = [
        PageText(
            page=1,
            text="""
            7. Secretaria (LA0011795).
            Referencia: 2026/33A/MOC.
            MOCION PRESENTADA POR EL GRUPO MUNICIPAL PODEMOS - IZQUIERDA UNIDA-ALIANZA VERDE
            POR UNA SANIDAD PUBLICA Y DE CALIDAD PARA LEGANES.
            Los Senores reunidos, en votacion y por mayoria de los asistentes,
            acordaron: APROBAR LA MOCION.
            Con los votos a favor de los/as siete Sres./as. Concejales/as asistentes
            del Grupo Municipal Socialista y los/as tres Sres./as. Concejales/as
            del Grupo Municipal Mas Madrid Leganes.
            Los votos en contra de los/as ocho Sres/as. Concejales/as asistentes
            del Grupo Municipal Popular.
            Y las abstenciones de los/as dos Sres./as. Concejales/as asistentes
            del Grupo Municipal Union por Leganes-ULEG y la Sra. Tejero Oller
            Concejala del Grupo Municipal Vox Leganes.
            """,
        )
    ]
    records = parse_votes_from_pages(pages, source_file="pleno.pdf")
    assert len(records) == 1
    record = records[0]
    assert record.agenda_item == "7"
    assert record.item_type == "Mocion"
    assert record.proposer == "Podemos"
    assert record.area == "Sanidad"
    assert record.party_votes["PP"] == "En contra"
    assert record.party_votes["ULEG"] == "Abstencion"


def test_internal_urgencias_word_is_not_agenda_header() -> None:
    pages = [
        PageText(
            page=1,
            text="""
            10. Secretaria (LA0011795).
            Referencia: 2026/36Y/MOC.
            MOCION PRESENTADA POR EL GRUPO MUNICIPAL SOCIALISTA PARA LA RECUPERACION
            DE LAS URGENCIAS DE ATENCION PRIMARIA.
            ACUERDOS
            2. Exigir la reapertura efectiva de los dispositivos de urgencias en los centros
            de salud Marie Curie.
            Los Senores reunidos, en votacion y por mayoria de los asistentes,
            acordaron: APROBAR LA MOCION.
            Con los votos a favor del Grupo Municipal Socialista.
            """,
        )
    ]
    items = find_agenda_items(DocumentIndex(pages).text)
    assert [item.number for item in items] == ["10"]


def test_propuesta_with_promocion_is_not_mocion() -> None:
    pages = [
        PageText(
            page=1,
            text="""
            2. Participacion Ciudadana (LA0004597).
            Referencia: 2026/12M/PARCD_RMA.
            PROPUESTA DE LA CONCEJA-DELEGADA DE PROMOCION DE LA SALUD.
            Con los votos a favor del Grupo Municipal Popular.
            Y las abstenciones del Grupo Municipal Vox Leganes.
            """,
        )
    ]
    records = parse_votes_from_pages(pages, source_file="pleno.pdf")
    assert records[0].item_type == "Propuesta"
