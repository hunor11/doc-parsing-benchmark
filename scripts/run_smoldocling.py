"""
Run the SmolDocling/Granite-Docling VLM pipeline over all PDFs in pdfs/ and
write markdown outputs to outputs/smoldocling/, mirroring the source structure.

On Apple Silicon, install mlx-vlm first for MLX-accelerated inference:
    uv add mlx-vlm

Preset options: "granite_docling" (default, recommended) or "smoldocling"

Usage:
    uv run python scripts/run_smoldocling.py
"""

from pathlib import Path

from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import VlmConvertOptions, VlmPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.pipeline.vlm_pipeline import VlmPipeline

PDFS_DIR = Path(__file__).parent.parent / "pdfs"
OUT_DIR = Path(__file__).parent.parent / "outputs" / "smoldocling"
PRESET = "granite_docling"  # or "smoldocling"


def build_converter() -> DocumentConverter:
    pipeline_options = VlmPipelineOptions(
        vlm_options=VlmConvertOptions.from_preset(PRESET),
    )
    return DocumentConverter(
        format_options={
            InputFormat.PDF: PdfFormatOption(
                pipeline_cls=VlmPipeline,
                pipeline_options=pipeline_options,
            )
        }
    )


def convert_all() -> None:
    pdf_paths = sorted(PDFS_DIR.rglob("*.pdf"))
    if not pdf_paths:
        print(f"No PDFs found under {PDFS_DIR}")
        return

    converter = build_converter()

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
