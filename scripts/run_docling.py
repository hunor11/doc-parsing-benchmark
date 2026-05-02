"""
Run the basic Docling pipeline over all PDFs in pdfs/ and write markdown
outputs to outputs/docling/, mirroring the source directory structure.

Usage:
    uv run python scripts/run_docling.py
"""

from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption

PDFS_DIR = Path(__file__).parent.parent / "pdfs"
OUT_DIR = Path(__file__).parent.parent / "outputs" / "docling"


def convert_all() -> None:
    pdf_paths = sorted(PDFS_DIR.rglob("*.pdf"))
    if not pdf_paths:
        print(f"No PDFs found under {PDFS_DIR}")
        return

    pipeline_options = PdfPipelineOptions()
    pipeline_options.do_formula_enrichment = True

    converter = DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(pipeline_options=pipeline_options)
        }
    )

    for pdf_path in pdf_paths:
        rel = pdf_path.relative_to(PDFS_DIR)
        out_path = OUT_DIR / rel.with_suffix(".md")
        out_path.parent.mkdir(parents=True, exist_ok=True)

        print(f"Converting {rel} ...", end=" ", flush=True)
        try:
            result = converter.convert(str(pdf_path))
            markdown = result.document.export_to_markdown()
            out_path.write_text(markdown, encoding="utf-8")
            print("done")
        except Exception as exc:
            print(f"FAILED — {exc}")


if __name__ == "__main__":
    convert_all()