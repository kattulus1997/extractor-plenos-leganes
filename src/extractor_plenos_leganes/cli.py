from __future__ import annotations

import argparse
from pathlib import Path

from .excel import write_workbook
from .parser import parse_votes_from_pages
from .pdf_text import extract_pdf_pages


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="extractor-plenos",
        description="Extrae votaciones de PDFs de actas de plenos de Leganes y genera un Excel revisable.",
    )
    parser.add_argument("pdfs", nargs="+", help="Ruta de uno o mas PDFs de actas.")
    parser.add_argument("-o", "--output", required=True, help="Ruta del .xlsx de salida.")
    return parser


def run(pdfs: list[str], output: str) -> Path:
    records = []
    for pdf in pdfs:
        pages = extract_pdf_pages(pdf)
        records.extend(parse_votes_from_pages(pages, source_file=pdf))
    if not records:
        raise SystemExit("No se detectaron votaciones en los PDFs indicados.")
    return write_workbook(records, output)


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    output = run(args.pdfs, args.output)
    print(f"Excel generado: {output}")


if __name__ == "__main__":
    main()
