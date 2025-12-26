import cv2
import numpy as np
import pytesseract
from pdf2image import convert_from_path
from pathlib import Path
from PIL import Image
from PyPDF2 import PdfReader


class OCRProcessor:
    def __init__(self):
        self.tesseract_config = '--oem 3 --psm 6'

    def extract_text(self, pdf_path: Path) -> str:
        text_from_pdf = self._extract_text_from_pdf(pdf_path)

        if len(text_from_pdf.strip()) > 100:
            return text_from_pdf

        return self._extract_text_with_ocr(pdf_path)

    def _extract_text_from_pdf(self, pdf_path: Path) -> str:
        try:
            reader = PdfReader(str(pdf_path))
            text_parts = []
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text_parts.append(f"[Page {page_num}]\n{page_text}")
            return "\n\n".join(text_parts)
        except Exception:
            return ""

    def _extract_text_with_ocr(self, pdf_path: Path) -> str:
        try:
            images = convert_from_path(str(pdf_path), dpi=300)
        except Exception:
            return ""

        full_text = []
        for page_num, image in enumerate(images, 1):
            img_array = np.array(image)
            processed = self._preprocess_image(img_array)
            text = pytesseract.image_to_string(processed, config=self.tesseract_config)
            if text.strip():
                full_text.append(f"[Page {page_num}]\n{text}")

        return "\n\n".join(full_text)

    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        else:
            gray = image

        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        denoised = cv2.fastNlMeansDenoising(binary, h=10)

        deskewed = self._deskew(denoised)

        scaled = cv2.resize(deskewed, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)

        return scaled

    def _deskew(self, image: np.ndarray) -> np.ndarray:
        try:
            coords = np.column_stack(np.where(image > 0))
            if len(coords) < 10:
                return image

            angle = cv2.minAreaRect(coords)[-1]

            if angle < -45:
                angle = 90 + angle
            elif angle > 45:
                angle = angle - 90

            if abs(angle) < 0.5:
                return image

            h, w = image.shape[:2]
            center = (w // 2, h // 2)
            rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated = cv2.warpAffine(
                image,
                rotation_matrix,
                (w, h),
                flags=cv2.INTER_CUBIC,
                borderMode=cv2.BORDER_REPLICATE
            )
            return rotated
        except Exception:
            return image

    def extract_text_from_image(self, image_path: Path) -> str:
        image = cv2.imread(str(image_path))
        if image is None:
            return ""

        processed = self._preprocess_image(image)
        text = pytesseract.image_to_string(processed, config=self.tesseract_config)
        return text
