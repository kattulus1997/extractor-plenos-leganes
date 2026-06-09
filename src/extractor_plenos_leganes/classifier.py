from __future__ import annotations

import re

from .text_utils import normalize_for_match


AREA_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Actas y procedimiento", ("acta", "declaracion de urgencia")),
    ("Participacion ciudadana", ("participacion ciudadana", "asociaciones", "registro municipal")),
    ("Educacion e infancia", ("educacion", "escuelas infantiles", "infancia", "0-3", "aula")),
    ("Medio ambiente", ("medio ambiente", "vertidos", "renaturalizacion", "biodiversidad", "residuos", "sostenibilidad")),
    ("Sanidad", ("sanidad", "hospital", "urgencias de atencion primaria", "salud", "pac")),
    ("Seguridad ciudadana", ("seguridad", "policia", "altercados", "eventos publicos")),
    ("Movilidad", ("movilidad", "trafico", "bolardos", "circulacion")),
    ("Festejos", ("fiestas", "san nicasio", "feria")),
    ("Migracion", ("inmigrantes", "extranjeros", "regularizacion", "migratoria", "prioridad nacional")),
    ("Hacienda", ("hacienda", "rrhh", "presupuesto", "tesoreria", "remanente")),
    ("Servicios sociales", ("servicios sociales", "familia", "vivienda")),
    ("Cultura", ("cultura", "bibliotecas", "turismo")),
)


def classify_area(title: str, context: str = "") -> tuple[str, str]:
    haystack = normalize_for_match(f"{title} {context[:1200]}")
    best_area = "Otro"
    best_score = 0
    for area, keywords in AREA_RULES:
        score = sum(1 for keyword in keywords if keyword in haystack)
        if score > best_score:
            best_area = area
            best_score = score
    if best_score >= 2:
        return best_area, "Alta"
    if best_score == 1:
        return best_area, "Media"
    return "Otro", "Baja"


def infer_item_type(title: str, reference: str = "") -> str:
    title_text = normalize_for_match(title)
    reference_text = normalize_for_match(reference)
    if re.search(r"\bmocion\b", title_text) or re.search(r"(?:^|/)moc(?:$|[/.])", reference_text):
        return "Mocion"
    haystack = f"{title_text} {reference_text}"
    if "propuesta" in haystack:
        return "Propuesta"
    if "acta" in haystack:
        return "Acta"
    if "declaracion de urgencia" in haystack or "urgencias" in haystack:
        return "Declaracion de urgencia"
    if "dar cuenta" in haystack:
        return "Dar cuenta"
    return "Otro"


def infer_proposer(title: str) -> str:
    haystack = normalize_for_match(title)
    if "grupo municipal popular" in haystack:
        return "PP"
    if "union por leganes" in haystack or "grupo municipal uleg" in haystack:
        return "ULEG"
    if "grupo municipal socialista" in haystack:
        return "PSOE"
    if "mas madrid" in haystack:
        return "Mas Madrid"
    if "podemos" in haystack or "izquierda unida" in haystack or "iu - av" in haystack:
        return "Podemos"
    if re.search(r"\bvox\b", haystack):
        return "Vox"
    if "propuesta de la conceja" in haystack or "conceja-delegada" in haystack:
        return "Gobierno municipal"
    if "acta" in haystack:
        return "Secretaria"
    return ""
