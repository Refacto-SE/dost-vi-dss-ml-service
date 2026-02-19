"""
Text Extractor
Extracts text from PDF and DOCX files
"""

import pymupdf
import logging

logger = logging.getLogger(__name__)


class TextExtractor:
    """Extract text from various document formats"""

    def extract_from_pdf(self, file_bytes: bytes) -> str:
        """
        Extract text from PDF file

        Args:
            file_bytes: PDF file as bytes

        Returns:
            Extracted text content

        Raises:
            Exception: If extraction fails
        """
        try:
            doc = pymupdf.open(stream=file_bytes)
            text_parts = []

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text_parts.append(page.get_text("text"))

            doc.close()
            return "\n".join(text_parts)

        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {e}", exc_info=True)
            raise

    def extract(self, file_bytes: bytes) -> str:
        """
        Extract text from document

        Args:
            file_bytes: File content as bytes
            file_type: Type of file (PDF or DOCX)

        Returns:
            Extracted text content

        Raises:
            ValueError: If file type is not supported
        """
        return self.extract_from_pdf(file_bytes)
