"""Top-level configuration for the NLP module — backward-compatibility shim.

All NLP settings are now consolidated in ``app.core.config.Settings``.
Import flags from here if needed; they delegate to the global settings instance.

Sub-module configs (import directly from these modules):
  - spaCy-specific: app.ml.nlp.spacy.config
  - BERT-specific:  app.ml.nlp.bert.config
"""

from app.core.config import settings

# Backward-compatible aliases
ENABLE_SPACY: bool = settings.enable_spacy
ENABLE_BERT: bool = settings.enable_bert

__all__ = [
    "ENABLE_SPACY",
    "ENABLE_BERT",
]
