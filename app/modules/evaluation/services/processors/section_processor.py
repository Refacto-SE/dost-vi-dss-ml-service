"""
Section Processor
Handles evaluation of different proposal sections
"""

import asyncio
import logging
from typing import Dict, Any, List

import numpy as np

from app.modules.evaluation.constants import get_bert_embedding_dim
from app.modules.evaluation.dto import SectionEvaluationDto
from app.modules.evaluation.evaluators import (
    FinancialEvaluator,
    OrganizationalEvaluator,
    TechnicalEvaluator,
    ManagementEvaluator,
    SocioEconomicEvaluator,
    EnvironmentalEvaluator,
)
from app.modules.evaluation.evaluators.marketing import MarketingPredictor

logger = logging.getLogger(__name__)


class SectionProcessor:
    """Processor for evaluating proposal sections"""

    def __init__(self):
        self.financial_evaluator = FinancialEvaluator()
        self.organizational_evaluator = OrganizationalEvaluator()
        self.technical_evaluator = TechnicalEvaluator()
        self.management_evaluator = ManagementEvaluator()
        self.socioeconomic_evaluator = SocioEconomicEvaluator()
        self.environmental_evaluator = EnvironmentalEvaluator()
        self._marketing_predictor = MarketingPredictor()

    async def evaluate_sections(
        self,
        proposal_extracted_details: Dict[str, Any],
        tna_extracted_details: Dict[str, Any] | None = None,
    ) -> List[SectionEvaluationDto]:
        """
        Evaluate each section of the proposal using specialized evaluators.

        All section evaluators run concurrently via ``asyncio.gather``.  The
        LLM availability check is performed once before the fan-out so that
        every section shares the same cached result, avoiding N separate
        pre-flight pings to Ollama.

        Args:
            extracted_details: Dictionary with extracted project details
            tna_extracted_details: Optional dictionary with TNA aspect texts.


        Returns:
            List of section evaluations (order preserved)
        """
        from app.modules.evaluation.services.llm_client import get_llm_client

        logger.info("Starting concurrent section evaluations")

        # Reset the availability cache so each evaluation request gets a fresh
        # check
        llm_client = get_llm_client()
        llm_client.reset_availability()

        # All concurrent section evaluators will then read the cached value
        available = await llm_client.check_available()
        logger.info("Ollama LLM available for this request: %s", available)

        # Define evaluators with their names
        evaluators = [
            ("Technical", self.technical_evaluator),
            ("Financial", self.financial_evaluator),
            ("Organizational", self.organizational_evaluator),
            ("Management", self.management_evaluator),
            ("Socio-economic", self.socioeconomic_evaluator),
            ("Environmental", self.environmental_evaluator),
        ]

        async def _run(name: str, evaluator: Any) -> SectionEvaluationDto | None:
            try:
                result = await evaluator.evaluate(
                    proposal_extracted_details, tna_extracted_details
                )
                logger.info("%s evaluation completed", name)
                return result
            except Exception as e:
                logger.error("%s evaluation failed: %s", name, e, exc_info=True)
                return None

        results = await asyncio.gather(*[_run(name, ev) for name, ev in evaluators])

        sections = [r for r in results if r is not None]
        logger.info(
            "Completed %d/%d section evaluations", len(sections), len(evaluators)
        )
        return sections

    def get_marketing_probas(
        self, extracted_details: Dict[str, Any]
    ) -> np.ndarray | None:
        """
        Run the marketing predictor to obtain its class probabilities.

        These are consumed by the DecisionService when building the
        meta-feature vector for the final decision model.

        Args:
            extracted_details: Dictionary with extracted project details

        Returns:
            1-D probability array, or None on failure.
        """
        try:
            bert_dim = get_bert_embedding_dim()
            feature_vector: np.ndarray = extracted_details.get(
                "marketing_bert_embeddings",
                extracted_details.get(
                    "bert_embeddings", np.zeros(bert_dim, dtype=np.float32)
                ),
            )
            model = self._marketing_predictor.load_model()
            vec = feature_vector.reshape(1, -1)
            proba: np.ndarray = model.predict_proba(vec)[0]
            return proba
        except Exception as e:
            logger.warning("Marketing probability extraction failed: %s", e)
            return None
