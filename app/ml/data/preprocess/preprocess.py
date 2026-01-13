import pymupdf
import logging.config
from typing import Optional
import tomllib
from utils import RawFolderFilesPath
from extractors.years_operated_extractor import YearsOperatedExtractor
from extractors.total_workers_extractor import TotalWorkersExtractor
from extractors.ifund_extractor import IfundExtractor
from extractors.project_cost_extractor import ProjectCostExtractor
from extractors.choices_extractor import ChoicesExtractor
from extractors.aspect_extractor import AspectExtractor
from schemas.project import ProjectDetails
import pandas as pd
import os

logger = logging.getLogger(__name__)


class PDFPreprocessor:
    """Main preprocessor for PDF documents"""

    def __init__(self, pdf_path: str, filename: str):
        self.pdf_path = pdf_path
        self.filename = filename
        self.doc = pymupdf.open(pdf_path)

        self.years_extractor = YearsOperatedExtractor()
        self.workers_extractor = TotalWorkersExtractor()
        self.ifund_extractor = IfundExtractor()
        self.cost_extractor = ProjectCostExtractor()
        self.choices_extractor = ChoicesExtractor()
        self.aspects_extractor = AspectExtractor()

    def extract_project_details(self, page_index: int = 2) -> Optional[ProjectDetails]:
        """Extract all project details from PDF"""
        logger.info(f"Extracting project details from {self.filename}")

        try:
            # Extract from first page
            page1_text = self._get_page_text(0)
            ifund = self.ifund_extractor.extract(page1_text)
            total_project_cost = self.cost_extractor.extract(page1_text)
            proponent_equity = total_project_cost - ifund

            # Extract from second page
            page2_text = self._get_page_text(page_index - 1)
            choices = self.choices_extractor.extract(page2_text)
            years_operated = self.years_extractor.extract(page2_text)
            total_workers = self.workers_extractor.extract(page2_text)

            # Extract text from the remaining pages to get aspects
            remaining_text = self._get_all_text(page_index)

            marketing_aspect, technological_aspect, financial_aspect = (
                self.aspects_extractor.extract(remaining_text)
            )
            return ProjectDetails(
                choices=choices,
                years_operated=years_operated,
                total_workers=total_workers,
                ifund=ifund,
                total_project_cost=total_project_cost,
                proponent_equity=proponent_equity,
                marketing_aspect=marketing_aspect,
                technological_aspect=technological_aspect,
                financial_aspect=financial_aspect,
            )

        except FileNotFoundError:
            logger.error(f"File not found: {self.pdf_path}")
            return None
        except Exception as e:
            logger.error(f"Extraction failed for {self.filename}: {e}", exc_info=True)
            return None

    def _get_page_text(self, page_index: int) -> str:
        """Get text from a specific page"""
        page = self.doc.load_page(page_index)
        return str(page.get_text("text")).lower()

    def _get_all_text(self, starting_page_index: int) -> str:
        """Get the remaining text from starting page to end of document."""
        all_text = []
        for page_num in range(starting_page_index, len(self.doc)):
            page = self.doc.load_page(page_num)
            all_text.append(page.get_text("text"))
        return "".join(all_text).lower()

    def close(self) -> None:
        """Close the PDF document"""
        if not self.doc.is_closed:
            self.doc.close()

    def write_to_csv(self, details: ProjectDetails, filepath: str = "data.csv") -> None:
        """Write project details to CSV file"""
        df = pd.DataFrame([details.to_dict()])
        df.to_csv(filepath, mode="a", header=not os.path.exists(filepath), index=False)

    def write_to_failed_extraction_csv(self) -> None:
        with open("failed_extraction.csv", "a") as f:
            f.write(self.filename)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


def main():
    with open("logging.toml", "rb") as f:
        logging.config.dictConfig(tomllib.load(f))

    raw_folder = RawFolderFilesPath

    for filepath in raw_folder.iterdir():
        if filepath.suffix != ".pdf":
            continue

        try:
            with PDFPreprocessor(str(filepath), filepath.name) as preprocessor:
                details = preprocessor.extract_project_details()

                if details and details.is_valid:
                    preprocessor.write_to_csv(details)
                    logger.info(f"Successfully extracted: {filepath.name}")
                else:
                    preprocessor.write_to_failed_extraction_csv()
                    logger.warning(f"Invalid data extracted from {filepath.name}")

        except Exception as e:
            logger.error(f"Failed to process {filepath.name}: {e}", exc_info=True)


if __name__ == "__main__":
    main()
