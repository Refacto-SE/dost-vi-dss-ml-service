import pymupdf
import logging.config
from typing import Optional
from .extractors import (
    YearsOperatedExtractor,
    TotalWorkersExtractor,
    IFundExtractor,
    ProjectCostExtractor,
    AspectExtractor,
    OrganizationTypeExtractor,
    ProfitStatusExtractor,
    EnterpriseTypeExtractor,
    SectorExtractor,
    ProponentNameExtractor,
    EmailExtractor,
    PhoneNumberExtractor,
    AddressExtractor,
    ProjectTitleExtractor,
)
from .schemas.project import ProjectDetails
from app.ml.config import ml_settings
import pandas as pd
import os

logger = logging.getLogger(__name__)


class DocumentExtractor:
    """Main extractor for documents - handles all extraction logic"""

    def __init__(self, pdf_path: str, filename: str = "No Filename Provided"):
        self.pdf_path = pdf_path
        self.filename = filename
        self.doc = pymupdf.open(pdf_path)

        # Financial and organizational extractors
        self.years_extractor = YearsOperatedExtractor()
        self.workers_extractor = TotalWorkersExtractor()
        self.ifund_extractor = IFundExtractor()
        self.cost_extractor = ProjectCostExtractor()
        self.org_type_extractor = OrganizationTypeExtractor()
        self.profit_status_extractor = ProfitStatusExtractor()
        self.enterprise_type_extractor = EnterpriseTypeExtractor()
        self.sector_extractor = SectorExtractor()
        self.aspects_extractor = AspectExtractor()

        # Proponent and project metadata extractors
        self.proponent_name_extractor = ProponentNameExtractor()
        self.email_extractor = EmailExtractor()
        self.phone_extractor = PhoneNumberExtractor()
        self.address_extractor = AddressExtractor()
        self.title_extractor = ProjectTitleExtractor()

    def extract_project_details(self, page_index: int = 2) -> Optional[ProjectDetails]:
        """
        Extract all project details from the document

        This method handles ALL extraction logic including:
        - Financial details (costs, funding)
        - Organizational details (type, status, workers)
        - Project aspects (marketing, technical, etc.)
        - Proponent information (name, email, phone, address)
        - Project metadata (title)

        Args:
            page_index: Page to start extracting aspects from (default: 2)

        Returns:
            ProjectDetails object with all extracted information or None on failure
        """
        logger.info(f"Extracting all project details from {self.filename}")

        try:
            # Extract from first page - financial and cost data
            page1_text = self._get_page_text(0)
            ifund = self.ifund_extractor.extract(page1_text)
            total_project_cost = self.cost_extractor.extract(page1_text)
            proponent_equity = (
                (total_project_cost - ifund)
                if total_project_cost is not None and ifund is not None
                else None
            )

            # Extract from all text - for comprehensive extraction
            all_text = self._get_all_text(0)

            profit_status = self.profit_status_extractor.extract(all_text)
            organization_type = self.org_type_extractor.extract(all_text)
            enterprise_type = self.enterprise_type_extractor.extract(all_text)
            sector = self.sector_extractor.extract(all_text)
            years_operated = self.years_extractor.extract(all_text)
            total_workers = self.workers_extractor.extract(all_text)

            # Extract proponent information
            proponent_name = self.proponent_name_extractor.extract(all_text)
            proponent_email = self.email_extractor.extract(all_text)
            proponent_phone = self.phone_extractor.extract(all_text)
            proponent_address = self.address_extractor.extract(all_text)

            # Extract project metadata
            project_title = self.title_extractor.extract(all_text)

            # Extract text from the remaining pages to get aspects
            remaining_text = self._get_all_text(page_index)
            (
                marketing_aspect,
                technological_aspect,
                financial_aspect,
                socio_economic_aspect,
                management_aspect,
            ) = self.aspects_extractor.extract(remaining_text)

            return ProjectDetails(
                filename=self.filename,
                # Proponent information
                proponent_name=proponent_name,
                proponent_address=proponent_address,
                proponent_email=proponent_email,
                proponent_contact_number=proponent_phone,
                # Project metadata
                project_title=project_title,
                # Financial and organizational
                profit_status=profit_status,
                enterprise_type=enterprise_type,
                sector=sector,
                organization_type=organization_type,
                years_operated=years_operated,
                total_workers=total_workers,
                ifund=ifund,
                total_project_cost=total_project_cost,
                proponent_equity=proponent_equity,
                # Aspects
                marketing_aspect=marketing_aspect,
                technological_aspect=technological_aspect,
                financial_aspect=financial_aspect,
                socio_economic_aspect=socio_economic_aspect,
                management_aspect=management_aspect,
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
        """Close the document"""
        if not self.doc.is_closed:
            self.doc.close()

    def write_to_csv(
        self, details: ProjectDetails, filepath: str | None = None
    ) -> None:
        """Write project details to CSV file"""

        if filepath is None:
            csv_dir = ml_settings.csv_dir
            csv_dir.mkdir(parents=True, exist_ok=True)
            filepath = str(csv_dir / "data.csv")

        df = pd.DataFrame([details.to_dict()])
        df.to_csv(filepath, mode="a", header=not os.path.exists(filepath), index=False)

    def write_to_failed_extraction_csv(self, errors) -> None:
        csv_dir = ml_settings.csv_dir
        csv_dir.mkdir(parents=True, exist_ok=True)
        failed_csv = csv_dir / "failed_extraction.csv"

        with open(failed_csv, "a") as f:
            f.write(f"{self.filename} {errors}")
            f.write("\n")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
