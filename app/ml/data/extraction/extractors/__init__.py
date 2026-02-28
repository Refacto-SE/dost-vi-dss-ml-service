"""
Extractors Module
Contains all extractor classes for document preprocessing
"""

# Base extractor
from .base_extractor import BaseExtractor

# Financial and organizational extractors
from .years_operated_extractor import YearsOperatedExtractor
from .total_workers_extractor import TotalWorkersExtractor
from .ifund_extractor import IFundExtractor
from .project_cost_extractor import ProjectCostExtractor
from .organization_type_extractor import OrganizationTypeExtractor
from .profit_status_extractor import ProfitStatusExtractor
from .enterprise_status_extractor import EnterpriseTypeExtractor
from .sector_extractor import SectorExtractor

# Aspect extractor
from .aspect_extractor import AspectExtractor

# Proponent information extractors
from .proponent_name_extractor import ProponentNameExtractor
from .email_extractor import EmailExtractor
from .phone_number_extractor import PhoneNumberExtractor
from .address_extractor import AddressExtractor

# Project metadata extractors
from .project_title_extractor import ProjectTitleExtractor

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
