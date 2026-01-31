"""
Mocked Response Generator for Evaluation Service
Generates realistic sample evaluation outputs for testing and development
"""

from typing import List, Dict
import random
from datetime import datetime
from app.modules.evaluation.dto import (
    ExtractedProponent,
    ExtractedMetadata,
    SectionEvaluation,
    Explanation,
    Recommendation,
    AiAnalysisSummary,
)


class MockedEvaluationResponse:
    """
    Generates mocked evaluation responses
    Useful for testing, demos, and development without ML model
    """

    # Sample data pools
    SECTORS = [
        "Food processing",
        "Furniture",
        "Gifts, decors, handicrafts",
        "Agriculture/Marine/Aquaculture/Forestry/Livestock",
        "Metals and engineering",
        "Information and communication technology (ICT)",
        "Health and wellness products",
        "Halal products and services",
        "Other",
    ]

    SECTION_NAMES = [
        "Technical Viability",
        "Market Potential",
        "Financial Viability",
        "Management Capability",
        "Socio-Economic Impact",
        "Environmental and Health Impact & Gender Sensitivity",
    ]

    PROPONENT_NAMES = [
        "Juan Dela Cruz",
        "Maria Santos",
        "Jose Rizal",
        "Anna Reyes",
        "Pedro Martinez",
    ]

    @staticmethod
    def generate_mocked_response(project_id: str) -> Dict:
        """
        Generate a complete mocked evaluation response

        Args:
            project_id: Project identifier to use in response

        Returns:
            Dictionary containing all evaluation data
        """
        # Generate random but realistic scores
        section_scores = [
            float(random.randint(60, 95))
            for _ in range(len(MockedEvaluationResponse.SECTION_NAMES))
        ]
        overall_score = sum(section_scores) / len(section_scores)

        return {
            "extracted_proponent": MockedEvaluationResponse._generate_proponent(),
            "extracted_metadata": MockedEvaluationResponse._generate_metadata(),
            "overall_success_score": round(overall_score, 2),
            "analysis_status": MockedEvaluationResponse._generate_analysis_status(
                overall_score
            ),
            "section_evaluations": MockedEvaluationResponse._generate_section_evaluations(
                section_scores
            ),
            "submitted_at": datetime.utcnow(),
            "ai_analysis_summary": MockedEvaluationResponse._generate_ai_analysis_summary(
                overall_score
            ),
        }

    @staticmethod
    def _generate_proponent() -> ExtractedProponent:
        """Generate mocked proponent information"""
        name = random.choice(MockedEvaluationResponse.PROPONENT_NAMES)
        email_name = name.lower().replace(" ", ".")

        return ExtractedProponent(
            name=name,
            email=f"{email_name}@example.com",
            contact_number=f"+63 9{random.randint(100000000, 999999999)}",
            address=f"{random.randint(1, 999)} Sample Street, Iloilo City, Philippines",
        )

    @staticmethod
    def _generate_metadata() -> ExtractedMetadata:
        """Generate mocked project metadata"""
        sector = random.choice(MockedEvaluationResponse.SECTORS)

        return ExtractedMetadata(
            project_title=f"Sample {sector} Development Project",
            budget=round(random.uniform(500000, 5000000), 2),
            duration_months=random.choice([6, 12, 18, 24, 36]),
            sector=sector,
        )

    @staticmethod
    def _generate_analysis_status(overall_score: float) -> str:
        """Generate analysis status based on overall score"""
        if overall_score >= 85:
            return "HIGH"
        elif overall_score >= 70:
            return "MEDIUM"
        else:
            return "LOW"

    @staticmethod
    def _generate_section_evaluations(scores: List[float]) -> List[SectionEvaluation]:
        """Generate mocked section evaluations"""
        evaluations = []

        for idx, (section_name, score) in enumerate(
            zip(MockedEvaluationResponse.SECTION_NAMES, scores)
        ):
            section_id = f"section_{idx + 1}"

            evaluation = SectionEvaluation(
                section_id=section_id,
                section_name=section_name,
                success_score=score,
                explanation=MockedEvaluationResponse._generate_explanation(
                    section_name, score
                ),
                recommendation=MockedEvaluationResponse._generate_recommendation(
                    section_name, score
                ),
            )
            evaluations.append(evaluation)

        return evaluations

    @staticmethod
    def _generate_explanation(section_name: str, score: float) -> Explanation:
        """Generate explanation for a section"""
        if score >= 85:
            summary = f"The {section_name} section is exceptionally well-developed."
            reasoning = "Demonstrates comprehensive understanding with clear, actionable content."
            factors = [
                "Clear and specific objectives",
                "Well-documented approach",
                "Strong evidence and justification",
                "Alignment with best practices",
            ]
        elif score >= 70:
            summary = f"The {section_name} section is adequately addressed."
            reasoning = "Contains essential elements but could benefit from more detail in certain areas."
            factors = [
                "Objectives are stated but could be more specific",
                "Approach is reasonable but lacks some detail",
                "Evidence provided but could be stronger",
                "Generally follows expected standards",
            ]
        else:
            summary = f"The {section_name} section needs significant improvement."
            reasoning = "Lacks critical details and does not meet minimum requirements."
            factors = [
                "Objectives are unclear or missing",
                "Insufficient detail in methodology",
                "Weak or missing evidence",
                "Does not align with requirements",
            ]

        return Explanation(summary=summary, reasoning=reasoning, factors=factors)

    @staticmethod
    def _generate_recommendation(section_name: str, score: float) -> Recommendation:
        """Generate recommendations for improvement"""
        if score >= 85:
            summary = f"The {section_name} is strong. Minor refinements suggested."
            action_items = [
                "Consider adding more specific metrics for success measurement",
                "Include additional stakeholder perspectives if available",
            ]
        elif score >= 70:
            summary = f"The {section_name} requires moderate improvements."
            action_items = [
                "Provide more detailed explanations and justifications",
                "Include specific data and evidence to support claims",
                "Clarify timelines and resource allocations",
                "Add risk mitigation strategies",
            ]
        else:
            summary = (
                f"The {section_name} requires critical improvements before approval."
            )
            action_items = [
                "Completely revise and expand this section",
                "Consult with subject matter experts",
                "Provide comprehensive data and evidence",
                "Ensure alignment with organizational standards",
                "Include detailed risk assessment and mitigation plans",
            ]

        return Recommendation(summary=summary, action_items=action_items)

    @staticmethod
    def _generate_ai_analysis_summary(overall_score: float) -> AiAnalysisSummary:
        """Generate AI analysis summary based on overall score"""
        if overall_score >= 85:
            strengths = (
                "Exceptional project proposal with comprehensive technical approach and well-defined objectives. "
                "Strong team credentials and clear implementation strategy. Budget allocation is realistic and well-justified."
            )
            areas_for_attention = (
                "Consider expanding risk mitigation strategies for potential market fluctuations. "
                "Include more detailed contingency planning for resource constraints."
            )
            market_assessment = (
                "Excellent market potential with strong demand indicators. Competitive advantage is clearly articulated. "
                "Target market analysis is thorough and supported by data."
            )
        elif overall_score >= 70:
            strengths = (
                "Solid project foundation with clear objectives and reasonable approach. "
                "Team has relevant experience and project scope is well-defined."
            )
            areas_for_attention = (
                "Budget justification needs more detailed breakdown. Timeline assumptions should be validated. "
                "Risk assessment could be more comprehensive. Stakeholder engagement plan requires expansion."
            )
            market_assessment = (
                "Good market opportunity with moderate competition. Target market is identified but needs deeper analysis. "
                "Revenue projections should include more conservative scenarios."
            )
        else:
            strengths = (
                "Basic project concept shows potential in addressing market needs. "
                "Initial team formation demonstrates commitment."
            )
            areas_for_attention = (
                "Significant gaps in technical approach and implementation strategy. Budget planning lacks detail and justification. "
                "Risk management framework is insufficient. Project timeline appears unrealistic for stated deliverables."
            )
            market_assessment = (
                "Market potential is unclear with limited competitive analysis. "
                "Target market definition needs significant refinement. Revenue model requires complete revision with supporting data."
            )

        return AiAnalysisSummary(
            strengths_identified=strengths,
            areas_for_attention=areas_for_attention,
            market_assessment=market_assessment,
        )


# Convenience function for quick access
def generate_mocked_evaluation(project_id: str) -> Dict:
    """
    Quick function to generate mocked evaluation response

    Args:
        project_id: Project identifier

    Returns:
        Dictionary with complete mocked evaluation data
    """
    return MockedEvaluationResponse.generate_mocked_response(project_id)
