"""Top-level configuration for the NLP module.

This module contains only pipeline-level orchestration flags.

Sub-module configs (import directly from these modules):
  - spaCy-specific: app.ml.nlp.spacy.config
  - BERT-specific:  app.ml.nlp.bert.config
"""

# Pipeline-level flags for orchestration
ENABLE_SPACY: bool = True
ENABLE_BERT: bool = True

__all__ = [
    "ENABLE_SPACY",
    "ENABLE_BERT",
]
