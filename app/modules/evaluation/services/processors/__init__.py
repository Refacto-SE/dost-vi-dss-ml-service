"""
Processors for evaluation service
Contains specialized processors for different stages of evaluation
"""

from .file_processor import FileProcessor
from .extraction_processor import ExtractionProcessor
from .section_processor import SectionProcessor
from .meta_processor import MetaProcessor

__all__ = [
    "FileProcessor",
    "ExtractionProcessor",
    "SectionProcessor",
    "MetaProcessor",
]
