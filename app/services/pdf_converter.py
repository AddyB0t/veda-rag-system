import subprocess
import tempfile
from pathlib import Path
import img2pdf
import pandas as pd
from docx import Document

from core.config import PROCESSED_DIR


class PDFConverter:
    def __init__(self):
        self.processed_dir = PROCESSED_DIR

    def convert_to_pdf(self, file_path: Path, original_filename: str) -> Path:
        suffix = file_path.suffix.lower()
        output_path = self.processed_dir / f"{file_path.stem}.pdf"

        if suffix == ".pdf":
            return file_path

        if suffix in [".doc", ".docx"]:
            return self._convert_docx_to_pdf(file_path, output_path)

        if suffix in [".csv", ".xlsx", ".xls"]:
            return self._convert_spreadsheet_to_pdf(file_path, output_path)

        if suffix == ".txt":
            return self._convert_text_to_pdf(file_path, output_path)

        if suffix in [".png", ".jpg", ".jpeg", ".tiff", ".bmp"]:
            return self._convert_image_to_pdf(file_path, output_path)

        raise ValueError(f"Unsupported file format: {suffix}")

    def _convert_docx_to_pdf(self, input_path: Path, output_path: Path) -> Path:
        try:
            subprocess.run(
                [
                    "libreoffice",
                    "--headless",
                    "--convert-to", "pdf",
                    "--outdir", str(output_path.parent),
                    str(input_path)
                ],
                check=True,
                capture_output=True
            )
            expected_output = output_path.parent / f"{input_path.stem}.pdf"
            if expected_output.exists():
                return expected_output
        except subprocess.CalledProcessError:
            pass

        if input_path.suffix.lower() == ".docx":
            return self._docx_to_pdf_fallback(input_path, output_path)

        raise RuntimeError("Failed to convert document to PDF")

    def _docx_to_pdf_fallback(self, input_path: Path, output_path: Path) -> Path:
        doc = Document(input_path)
        text_content = []
        for para in doc.paragraphs:
            text_content.append(para.text)

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("\n".join(text_content))
            temp_txt = Path(f.name)

        return self._convert_text_to_pdf(temp_txt, output_path)

    def _convert_spreadsheet_to_pdf(self, input_path: Path, output_path: Path) -> Path:
        if input_path.suffix.lower() == ".csv":
            df = pd.read_csv(input_path)
        else:
            df = pd.read_excel(input_path)

        html_content = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <h1>{input_path.name}</h1>
            {df.to_html(index=False)}
        </body>
        </html>
        """

        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False) as f:
            f.write(html_content)
            temp_html = Path(f.name)

        try:
            subprocess.run(
                [
                    "libreoffice",
                    "--headless",
                    "--convert-to", "pdf",
                    "--outdir", str(output_path.parent),
                    str(temp_html)
                ],
                check=True,
                capture_output=True
            )
            expected_output = output_path.parent / f"{temp_html.stem}.pdf"
            if expected_output.exists():
                final_output = output_path.parent / f"{input_path.stem}.pdf"
                expected_output.rename(final_output)
                return final_output
        except subprocess.CalledProcessError:
            pass

        text_content = df.to_string()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(f"{input_path.name}\n\n{text_content}")
            temp_txt = Path(f.name)

        return self._convert_text_to_pdf(temp_txt, output_path)

    def _convert_text_to_pdf(self, input_path: Path, output_path: Path) -> Path:
        try:
            subprocess.run(
                [
                    "libreoffice",
                    "--headless",
                    "--convert-to", "pdf",
                    "--outdir", str(output_path.parent),
                    str(input_path)
                ],
                check=True,
                capture_output=True
            )
            expected_output = output_path.parent / f"{input_path.stem}.pdf"
            if expected_output.exists():
                final_output = output_path.parent / f"{output_path.stem}.pdf"
                if expected_output != final_output:
                    expected_output.rename(final_output)
                    return final_output
                return expected_output
        except subprocess.CalledProcessError:
            pass

        with open(input_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()

        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        c = canvas.Canvas(str(output_path), pagesize=letter)
        width, height = letter
        y = height - 40
        for line in text.split('\n'):
            if y < 40:
                c.showPage()
                y = height - 40
            c.drawString(40, y, line[:100])
            y -= 14
        c.save()
        return output_path

    def _convert_image_to_pdf(self, input_path: Path, output_path: Path) -> Path:
        with open(input_path, "rb") as image_file:
            pdf_bytes = img2pdf.convert(image_file)

        with open(output_path, "wb") as pdf_file:
            pdf_file.write(pdf_bytes)

        return output_path
