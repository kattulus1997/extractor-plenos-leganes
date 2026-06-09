from __future__ import annotations

from dataclasses import dataclass, field


PARTIES = ("PP", "ULEG", "PSOE", "Mas Madrid", "Podemos", "Vox")
VOTE_VALUES = ("A favor", "En contra", "Abstencion", "Dividido", "No consta", "Ausente")
AREAS = (
    "Actas y procedimiento",
    "Participacion ciudadana",
    "Educacion e infancia",
    "Medio ambiente",
    "Sanidad",
    "Seguridad ciudadana",
    "Movilidad",
    "Festejos",
    "Migracion",
    "Hacienda",
    "Servicios sociales",
    "Cultura",
    "Otro",
)


@dataclass(frozen=True)
class PageText:
    page: int
    text: str


@dataclass
class AgendaItem:
    start: int
    end: int
    number: str
    department: str
    reference: str
    title: str


@dataclass
class VoteRecord:
    source_file: str
    session_date: str
    page_start: int
    agenda_item: str
    reference: str
    item_type: str
    proposer: str
    area: str
    area_confidence: str
    result: str
    title: str
    party_votes: dict[str, str] = field(default_factory=dict)
    evidence: str = ""
    needs_review: bool = False

    def parties_against(self) -> list[str]:
        return [party for party in PARTIES if self.party_votes.get(party) == "En contra"]
