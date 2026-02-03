"""
AI Summary Generator
Generates AI analysis summaries from evaluation results
"""

import logging
from typing import List
from app.modules.evaluation.dto import SectionEvaluationDto, AnalysisSummaryDto

logger = logging.getLogger(__name__)


class AiSummaryGenerator:
    """Generate AI analysis summaries from evaluation results"""

    def generate(
        self, sections: List[SectionEvaluationDto], overall_score: float
    ) -> AnalysisSummaryDto:
        """
        Generate AI analysis summary from section evaluations

        Args:
            sections: List of section evaluations
            overall_score: Overall project score

        Returns:
            AnalysisSummaryDto with strengths, areas for attention, and market assessment
        """
        strengths = self._identify_strengths(sections, overall_score)
        areas_for_attention = self._identify_areas_for_attention(
            sections, overall_score
        )
        market_assessment = self._generate_market_assessment(sections, overall_score)

        return AnalysisSummaryDto(
            strengths=strengths,
            areas_for_attention=areas_for_attention,
            market_assessment=market_assessment,
        )

    def _identify_strengths(
        self, sections: List[SectionEvaluationDto], overall_score: float
    ) -> str:
        """
        Identify project strengths from high-scoring sections

        Args:
            sections: List of section evaluations
            overall_score: Overall project score

        Returns:
            Summary of project strengths
        """
        strengths = []

        # Overall assessment
        if overall_score >= 80:
            strengths.append("This project demonstrates exceptional overall quality")
        elif overall_score >= 70:
            strengths.append("The project shows strong potential across multiple areas")
        elif overall_score >= 60:
            strengths.append(
                "The project has a solid foundation with several strong aspects"
            )

        # Identify high-scoring sections (>= 75)
        high_performers = [s for s in sections if s.success_score >= 75]

        for section in high_performers:
            # Use key_insights from explanation
            key_insight = section.explanation.key_insights
            if key_insight:
                section_desc = f"{section.section_name}: {key_insight}"
                strengths.append(section_desc)

        if not strengths:
            strengths.append("The project has potential that can be developed further")

        return ". ".join(strengths) + "."

    def _identify_areas_for_attention(
        self, sections: List[SectionEvaluationDto], overall_score: float
    ) -> str:
        """
        Identify areas needing attention from low-scoring sections

        Args:
            sections: List of section evaluations
            overall_score: Overall project score

        Returns:
            Summary of areas needing improvement
        """
        areas = []

        # Overall assessment
        if overall_score < 60:
            areas.append(
                "The project requires significant improvements to meet success criteria"
            )
        elif overall_score < 70:
            areas.append("Several aspects of the project need strengthening")

        # Identify low-scoring sections (< 65)
        low_performers = sorted(
            [s for s in sections if s.success_score < 65], key=lambda x: x.success_score
        )

        for section in low_performers:
            # Get top recommendations
            if section.recommendations:
                top_rec = section.recommendations[0]
                top_actions = [item.description for item in top_rec.action_items[:2]]
                if top_actions:
                    section_desc = f"{section.section_name}: {', '.join(top_actions)}"
                    areas.append(section_desc)

        if not areas:
            areas.append(
                "The project maintains good standards across all evaluated areas. Continue monitoring and refining as needed"
            )

        return ". ".join(areas) + "."

    def _generate_market_assessment(
        self, sections: List[SectionEvaluationDto], overall_score: float
    ) -> str:
        """
        Generate market assessment based on marketing and financial sections

        Args:
            sections: List of section evaluations
            overall_score: Overall project score

        Returns:
            Market assessment summary
        """
        marketing_section = next(
            (s for s in sections if s.section_id == "SEC-MARKETING"), None
        )
        financial_section = next(
            (s for s in sections if s.section_id == "SEC-FINANCIAL"), None
        )

        assessment_parts = []

        # Marketing analysis
        if marketing_section:
            if marketing_section.success_score >= 75:
                assessment_parts.append(
                    "Market analysis demonstrates strong understanding of target segments and competitive landscape"
                )
            elif marketing_section.success_score >= 60:
                assessment_parts.append(
                    "Market strategy is outlined but requires more comprehensive competitive analysis and customer segmentation"
                )
            else:
                assessment_parts.append(
                    "Market analysis needs substantial development to demonstrate clear understanding of target market and competition"
                )

        # Financial market readiness
        if financial_section:
            if financial_section.success_score >= 75:
                assessment_parts.append(
                    "Financial structure indicates strong market readiness with appropriate funding balance"
                )
            elif financial_section.success_score >= 60:
                assessment_parts.append(
                    "Financial planning is acceptable but could be optimized for better market positioning"
                )
            else:
                assessment_parts.append(
                    "Financial structure requires adjustments to ensure market competitiveness"
                )

        # Overall market outlook
        if overall_score >= 75:
            assessment_parts.append(
                "Overall market outlook is positive with good potential for success"
            )
        elif overall_score >= 60:
            assessment_parts.append(
                "Market potential exists but depends on addressing identified gaps"
            )
        else:
            assessment_parts.append(
                "Market success will require significant improvements in strategic planning"
            )

        if not assessment_parts:
            assessment_parts.append(
                "Insufficient data for comprehensive market assessment. Recommend providing detailed market analysis"
            )

        return ". ".join(assessment_parts) + "."

    def _is_positive_factor(self, factor: str) -> bool:
        """
        Determine if a factor is positive

        Args:
            factor: Factor description

        Returns:
            True if factor is positive, False otherwise
        """
        positive_keywords = [
            "strong",
            "comprehensive",
            "detailed",
            "optimal",
            "extensive",
            "good",
            "adequate",
            "clear",
            "well",
            "solid",
            "large",
            "medium",
        ]

        factor_lower = factor.lower()
        return any(keyword in factor_lower for keyword in positive_keywords)
