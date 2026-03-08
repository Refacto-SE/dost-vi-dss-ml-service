"""
Extractors Module
Contains all extractor classes for document preprocessing
"""

# Base extractor
from .base_extractor import BaseExtractor

# Financial and organizational extractors
from .organizational.years_operated_extractor import YearsOperatedExtractor
from .organizational.total_workers_extractor import TotalWorkersExtractor
from .organizational.ifund_extractor import IFundExtractor
from .organizational.project_cost_extractor import ProjectCostExtractor
from .organizational.organization_type_extractor import OrganizationTypeExtractor
from .organizational.profit_status_extractor import ProfitStatusExtractor
from .organizational.enterprise_status_extractor import EnterpriseTypeExtractor
from .organizational.sector_extractor import SectorExtractor

# Aspect extractor
from .aspects.aspect_extractor import AspectExtractor

# Proponent information extractors
from .proponent_informtion.proponent_name_extractor import ProponentNameExtractor
from .proponent_informtion.email_extractor import EmailExtractor
from .proponent_informtion.phone_number_extractor import PhoneNumberExtractor
from .proponent_informtion.address_extractor import AddressExtractor

# Project metadata extractors
from .project_metadata.project_title_extractor import ProjectTitleExtractor

__all__ = [
    # Base
    "BaseExtractor",
    # Financial and organizational
    "YearsOperatedExtractor",
    "TotalWorkersExtractor",
    "IFundExtractor",
    "ProjectCostExtractor",
    "OrganizationTypeExtractor",
    "ProfitStatusExtractor",
    "EnterpriseTypeExtractor",
    "SectorExtractor",
    # Aspects
    "AspectExtractor",
    # Proponent information
    "ProponentNameExtractor",
    "EmailExtractor",
    "PhoneNumberExtractor",
    "AddressExtractor",
    # Project metadata
    "ProjectTitleExtractor",
]
