"""
Extractors for evaluation module
"""

from .text_extractor import TextExtractor
from .proponent_extractor import ProponentExtractor
from .metadata_extractor import MetadataExtractor

__all__ = [
    "TextExtractor",
    "ProponentExtractor",
    "MetadataExtractor",
]
