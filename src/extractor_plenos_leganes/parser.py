from __future__ import annotations

import bisect
import re
from pathlib import Path

from .classifier import classify_area, infer_item_type, infer_proposer
from .models import AgendaItem, PARTIES, PageText, VoteRecord
from .text_utils import compact, normalize_for_match


NUMBERED_HEADER_RE = re.compile(r"(?m)^(?P<number>\d{1,3})\.\s+(?P<label>[^\n]+?)\s*$")
UNNUMBERED_REF_RE = re.compile(
    r"(?m)^(?P<department>[A-Za-z ,()0-9]+\(LA\d+\)\.)\s*\nReferencia:\s*(?P<reference>[^\n]+?)\.\s*\n"
)
RESULT_MARKER_RE = re.compile(r"Los\s+Se.ores\s+reunidos.*?acordaron\s*:\s*[^\n.]*\.?", re.IGNORECASE | re.DOTALL)
URGENCY_MARKER_RE = re.compile(
    r"Se\s+somete\s+a\s+votaci.n\s+la\s+previa\s+DECLARACI.N\s+DE\s+URGENCIA\.\s*"
    r"Siendo\s+el\s+resultado\s+el\s+siguiente\s*:",
    re.IGNORECASE | re.DOTALL,
)
VOTE_ONLY_MARKER_RE = re.compile(r"Con\s+(?:los|el)\s+votos?\s+a\s+favor", re.IGNORECASE)

ACTION_PATTERNS = (
    ("A favor", re.compile(r"(?:con\s+(?:los\s+)?votos?\s+a\s+favor|con\s+el\s+voto\s+a\s+favor)\s+de")),
    ("En contra", re.compile(r"(?:y\s+)?(?:los\s+)?votos?\s+en\s+contra\s+de")),
    ("Abstencion", re.compile(r"(?:y\s+)?(?:las\s+)?abstenciones\s+de")),
)

PARTY_ALIASES = {
    "PP": (r"grupo municipal popular", r"\bpopular\b"),
    "ULEG": (r"union por leganes", r"\buleg\b"),
    "PSOE": (r"grupo municipal socialista", r"\bsocialista\b"),
    "Mas Madrid": (r"mas madrid", r"\bmm-vq\b"),
    "Podemos": (r"podemos", r"izquierda unida", r"alianza verde", r"\biu\s*-\s*av\b"),
    "Vox": (r"\bvox\b",),
}

TITLE_STOP_PREFIXES = (
    "Se dio lectura",
    "De conformidad",
    "Los senores",
    "Los Senores",
    "La Oficina",
    "Dar cuenta",
    "Por parte",
    "En este momento",
    "Intervienen",
    "Se somete",
    "Siendo",
    "La Corporacion",
    "Habiendo",
    "EXPOSICION",
    "ACUERDOS",
)


class DocumentIndex:
    def __init__(self, pages: list[PageText]) -> None:
        self._page_starts: list[int] = []
        self._page_numbers: list[int] = []
        parts: list[str] = []
        offset = 0
        for page in pages:
            marker = f"\n[[PAGE {page.page}]]\n"
            part = marker + page.text.strip() + "\n"
            parts.append(part)
            self._page_starts.append(offset)
            self._page_numbers.append(page.page)
            offset += len(part)
        self.text = "\n".join(parts)

    def page_for_offset(self, offset: int) -> int:
        index = bisect.bisect_right(self._page_starts, offset) - 1
        if index < 0:
            return 1
        return self._page_numbers[index]


def parse_votes_from_pages(pages: list[PageText], source_file: str = "") -> list[VoteRecord]:
    document = DocumentIndex(pages)
    items = find_agenda_items(document.text)
    session_date = extract_session_date(document.text)
    records: list[VoteRecord] = []

    for item in items:
        segment = document.text[item.start : item.end]
        for local_start in find_vote_marker_offsets(segment):
            global_start = item.start + local_start
            evidence = extract_vote_evidence(segment[local_start:])
            if not evidence:
                continue
            vote_title = "DECLARACION DE URGENCIA" if "declaracion de urgencia" in normalize_for_match(evidence[:300]) else item.title
            context = segment[:local_start]
            area, area_confidence = classify_area(vote_title, context)
            party_votes = parse_party_votes(evidence)
            result = infer_result(evidence, segment[local_start : local_start + 2500])
            item_type = infer_item_type(vote_title, item.reference)
            proposer = infer_proposer(vote_title)
            needs_review = any(party_votes.get(party) in {"No consta", "Dividido"} for party in PARTIES)
            records.append(
                VoteRecord(
                    source_file=Path(source_file).name if source_file else "",
                    session_date=session_date,
                    page_start=document.page_for_offset(global_start),
                    agenda_item=item.number,
                    reference=item.reference,
                    item_type=item_type,
                    proposer=proposer,
                    area=area,
                    area_confidence=area_confidence,
                    result=result,
                    title=compact(vote_title),
                    party_votes=party_votes,
                    evidence=compact(evidence),
                    needs_review=needs_review,
                )
            )
    return records


def find_agenda_items(text: str) -> list[AgendaItem]:
    candidates: list[tuple[int, str, str, str, str]] = []
    for match in NUMBERED_HEADER_RE.finditer(text):
        start = match.start()
        number = match.group("number")
        label = compact(match.group("label"))
        lookahead = text[match.end() : match.end() + 500]
        is_urgency_heading = normalize_for_match(label) == "urgencias"
        if "Referencia:" in lookahead or is_urgency_heading:
            reference = extract_reference(lookahead)
            title = extract_title(lookahead, fallback=label)
            candidates.append((start, number, label, reference, title))

    for match in UNNUMBERED_REF_RE.finditer(text):
        start = match.start()
        previous = text[max(0, start - 800) : start]
        if "URGENCIAS" not in previous.upper():
            continue
        department = compact(match.group("department"))
        reference = compact(match.group("reference"))
        title = extract_title(text[match.end() : match.end() + 1200], fallback=department)
        candidates.append((start, "", department, reference, title))

    candidates.sort(key=lambda item: item[0])
    items: list[AgendaItem] = []
    last_number = ""
    unnumbered_counts: dict[str, int] = {}
    for index, candidate in enumerate(candidates):
        start, raw_number, department, reference, title = candidate
        end = candidates[index + 1][0] if index + 1 < len(candidates) else len(text)
        if raw_number:
            number = raw_number
            last_number = raw_number
        else:
            base = last_number or "s/n"
            unnumbered_counts[base] = unnumbered_counts.get(base, 0) + 1
            number = f"{base}.{unnumbered_counts[base]}"
        items.append(
            AgendaItem(
                start=start,
                end=end,
                number=number,
                department=department,
                reference=reference,
                title=title,
            )
        )
    return items


def extract_reference(text: str) -> str:
    match = re.search(r"Referencia:\s*([^\n]+)", text)
    if not match:
        return ""
    return compact(match.group(1)).rstrip(".")


def extract_title(text: str, fallback: str = "") -> str:
    if "Referencia:" in text[:300]:
        text = text.split("Referencia:", 1)[1]
        text = re.sub(r"^[^\n]*\n", "", text, count=1)
    lines: list[str] = []
    for raw_line in text.splitlines():
        line = compact(raw_line)
        if not line or line.startswith("[[PAGE"):
            continue
        normalized = line.replace("Señores", "Senores").replace("señores", "senores")
        if any(normalized.startswith(prefix) for prefix in TITLE_STOP_PREFIXES):
            break
        if line.startswith(("“", '"')):
            break
        lines.append(line)
        if len(" ".join(lines)) > 350:
            break
    return compact(" ".join(lines) or fallback)


def find_vote_marker_offsets(segment: str) -> list[int]:
    markers: list[int] = []
    for regex in (URGENCY_MARKER_RE, RESULT_MARKER_RE):
        markers.extend(match.start() for match in regex.finditer(segment))

    for match in VOTE_ONLY_MARKER_RE.finditer(segment):
        previous = normalize_for_match(segment[max(0, match.start() - 500) : match.start()])
        if "acordaron:" in previous or "siendo el resultado" in previous:
            continue
        markers.append(match.start())

    markers = sorted(set(markers))
    filtered: list[int] = []
    for marker in markers:
        if filtered and marker - filtered[-1] < 120:
            continue
        filtered.append(marker)
    return filtered


def extract_vote_evidence(candidate: str) -> str:
    if not candidate.strip():
        return ""
    normalized = normalize_for_match(candidate)
    party_end = last_party_mention_end(normalized)
    if party_end > 0:
        end = candidate.find(".", party_end)
        if end == -1 or end - party_end > 300:
            end = candidate.find("\n\n", party_end)
        if end != -1:
            return candidate[: end + 1]
    if "por unanimidad" in normalized:
        end = candidate.find(".", 0)
        return candidate[: end + 1] if end != -1 else candidate[:700]
    adopted = normalized.find("se adopto el siguiente acuerdo")
    if adopted != -1:
        return candidate[:adopted]
    return candidate[:2500]


def last_party_mention_end(normalized: str) -> int:
    last_end = -1
    for aliases in PARTY_ALIASES.values():
        for alias in aliases:
            for match in re.finditer(alias, normalized):
                last_end = max(last_end, match.end())
    return last_end


def parse_party_votes(evidence: str) -> dict[str, str]:
    votes = {party: "No consta" for party in PARTIES}
    normalized = normalize_for_match(evidence)
    if "por unanimidad" in normalized:
        return {party: "A favor" for party in PARTIES}

    action_matches: list[tuple[int, int, str]] = []
    for sense, regex in ACTION_PATTERNS:
        for match in regex.finditer(normalized):
            action_matches.append((match.start(), match.end(), sense))
    action_matches.sort(key=lambda item: item[0])

    for index, (_, action_end, sense) in enumerate(action_matches):
        next_start = action_matches[index + 1][0] if index + 1 < len(action_matches) else len(normalized)
        clause = normalized[action_end:next_start]
        for party in parties_in_clause(clause):
            current = votes[party]
            if current == "No consta":
                votes[party] = sense
            elif current != sense:
                votes[party] = "Dividido"
    return votes


def parties_in_clause(clause: str) -> list[str]:
    found: list[str] = []
    for party, aliases in PARTY_ALIASES.items():
        if any(re.search(alias, clause) for alias in aliases):
            found.append(party)
    return found


def infer_result(evidence: str, candidate: str = "") -> str:
    haystack = compact(f"{evidence} {candidate}")
    match = re.search(r"acordaron\s*:\s*([^.]+)", haystack, flags=re.IGNORECASE)
    if match:
        return compact(match.group(1)).upper()
    normalized = normalize_for_match(haystack)
    if "declarada la urgencia" in normalized:
        return "DECLARADA LA URGENCIA"
    if "se adopto el siguiente acuerdo" in normalized and "aprobar" in normalized:
        return "APROBAR LA PROPUESTA"
    if "por unanimidad" in normalized:
        return "APROBADO POR UNANIMIDAD"
    return ""


def extract_session_date(text: str) -> str:
    match = re.search(r"EL DIA\s+(\d{1,2}\s+DE\s+[A-Z]+\s+DE\s+\d{4})", text, flags=re.IGNORECASE)
    if match:
        return compact(match.group(1)).title()
    match = re.search(r"En Leganes,\s*a\s+(\d{1,2}\s+de\s+[a-z]+\s+de\s+\d{4})", text, flags=re.IGNORECASE)
    if match:
        return compact(match.group(1)).title()
    return ""
