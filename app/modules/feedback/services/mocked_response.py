"""
Mocked Response Generator for Feedback Service
Generates realistic sample feedback responses for testing and development
"""

from typing import Dict, Optional, List, Any
import random
from datetime import datetime, timedelta
import uuid


class MockedFeedbackResponse:
    """
    Generates mocked feedback responses
    Useful for testing, demos, and development without database
    """

    # Sample response messages
    SUCCESS_MESSAGES = [
        "Thank you for your feedback! Your input helps us improve our service.",
        "Feedback received successfully. We appreciate your contribution.",
        "Your feedback has been recorded. Thank you for helping us enhance our ML evaluation.",
        "Feedback submitted successfully. We value your opinion.",
        "Thank you! Your feedback will help us refine our evaluation models.",
    ]

    @staticmethod
    def generate_feedback_submission_response(
        project_id: str,
        evaluation_id: Optional[str] = None,
        rating: Optional[int] = None,
        comment: Optional[str] = None,
        feedback_type: str = "general",
    ) -> Dict[str, Any]:
        """
        Generate a mocked feedback submission response

        Args:
            project_id: Project identifier
            evaluation_id: Optional evaluation identifier
            rating: Rating from 1-5
            comment: Optional feedback comment
            feedback_type: Type of feedback (general, accuracy, usefulness, bug)

        Returns:
            Dictionary containing feedback submission response
        """
        feedback_id = f"FB-{uuid.uuid4().hex[:12].upper()}"

        return {
            "feedback_id": feedback_id,
            "project_id": project_id,
            "status": "submitted",
            "message": random.choice(MockedFeedbackResponse.SUCCESS_MESSAGES),
            "timestamp": datetime.utcnow().isoformat(),
        }

    @staticmethod
    def generate_feedback_stats(project_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate mocked feedback statistics

        Args:
            project_id: Optional project identifier to get stats for specific project

        Returns:
            Dictionary containing feedback statistics
        """
        # Generate realistic stats
        total_feedbacks = random.randint(50, 500)

        # Generate feedback counts by type
        general_count = random.randint(20, total_feedbacks // 2)
        accuracy_count = random.randint(10, total_feedbacks // 3)
        usefulness_count = random.randint(10, total_feedbacks // 3)
        bug_count = random.randint(0, 20)

        # Normalize to match total
        total_by_type = general_count + accuracy_count + usefulness_count + bug_count
        if total_by_type != total_feedbacks:
            general_count += total_feedbacks - total_by_type

        # Generate average rating (tend towards positive)
        average_rating = round(random.uniform(3.5, 4.8), 2)

        return {
            "total_feedbacks": total_feedbacks,
            "average_rating": average_rating,
            "feedback_by_type": {
                "general": general_count,
                "accuracy": accuracy_count,
                "usefulness": usefulness_count,
                "bug": bug_count,
            },
        }

    @staticmethod
    def generate_recent_feedbacks(limit: int = 10) -> List[Dict[str, Any]]:
        """
        Generate mocked recent feedback entries

        Args:
            limit: Number of feedback entries to generate

        Returns:
            List of recent feedback entries
        """
        feedbacks = []
        feedback_types = ["general", "accuracy", "usefulness", "bug"]

        sample_comments = [
            "The evaluation was very helpful and accurate.",
            "Some sections seem to be evaluated too harshly.",
            "Great tool! Saved us a lot of time in the review process.",
            "The recommendations are practical and actionable.",
            "Would be nice to have more detailed explanations.",
            "Found a bug in the Budget Justification section scoring.",
            "Very satisfied with the evaluation quality.",
            "The technical viability assessment was spot on.",
            "Could improve the market potential analysis.",
            "Excellent service overall!",
        ]

        for i in range(limit):
            days_ago = random.randint(0, 30)
            timestamp = datetime.utcnow() - timedelta(
                days=days_ago, hours=random.randint(0, 23)
            )

            feedback = {
                "feedback_id": f"FB-{uuid.uuid4().hex[:12].upper()}",
                "project_id": f"PROJ-{random.randint(1000, 9999)}",
                "evaluation_id": f"EVAL-{uuid.uuid4().hex[:12].upper()}"
                if random.random() > 0.3
                else None,
                "rating": random.randint(1, 5),
                "comment": random.choice(sample_comments)
                if random.random() > 0.2
                else None,
                "feedback_type": random.choice(feedback_types),
                "status": "submitted",
                "timestamp": timestamp.isoformat(),
            }
            feedbacks.append(feedback)

        # Sort by timestamp descending (most recent first)
        feedbacks.sort(key=lambda x: str(x["timestamp"]), reverse=True)

        return feedbacks

    @staticmethod
    def generate_feedback_summary(project_id: str) -> Dict[str, Any]:
        """
        Generate mocked feedback summary for a specific project

        Args:
            project_id: Project identifier

        Returns:
            Dictionary containing feedback summary for the project
        """
        feedback_count = random.randint(1, 10)
        ratings = [random.randint(1, 5) for _ in range(feedback_count)]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0.0

        return {
            "project_id": project_id,
            "feedback_count": feedback_count,
            "average_rating": round(avg_rating, 2),
            "latest_feedback": {
                "feedback_id": f"FB-{uuid.uuid4().hex[:12].upper()}",
                "rating": ratings[-1] if ratings else None,
                "feedback_type": random.choice(
                    ["general", "accuracy", "usefulness", "bug"]
                ),
                "timestamp": (
                    datetime.utcnow() - timedelta(days=random.randint(0, 7))
                ).isoformat(),
            }
            if feedback_count > 0
            else None,
            "sentiment": "positive"
            if avg_rating >= 4
            else "neutral"
            if avg_rating >= 3
            else "negative",
        }


# Convenience functions for quick access
def generate_mocked_feedback_submission(
    project_id: str,
    evaluation_id: Optional[str] = None,
    rating: Optional[int] = None,
    comment: Optional[str] = None,
    feedback_type: str = "general",
) -> Dict[str, Any]:
    """
    Quick function to generate mocked feedback submission response

    Args:
        project_id: Project identifier
        evaluation_id: Optional evaluation identifier
        rating: Rating from 1-5
        comment: Optional feedback comment
        feedback_type: Type of feedback

    Returns:
        Dictionary with mocked feedback submission response
    """
    return MockedFeedbackResponse.generate_feedback_submission_response(
        project_id, evaluation_id, rating, comment, feedback_type
    )


def generate_mocked_feedback_stats(project_id: Optional[str] = None) -> Dict[str, Any]:
    """
    Quick function to generate mocked feedback statistics

    Args:
        project_id: Optional project identifier

    Returns:
        Dictionary with mocked feedback statistics
    """
    return MockedFeedbackResponse.generate_feedback_stats(project_id)


def generate_mocked_recent_feedbacks(limit: int = 10) -> List[Dict[str, Any]]:
    """
    Quick function to generate mocked recent feedbacks

    Args:
        limit: Number of feedback entries to generate

    Returns:
        List of recent feedback entries
    """
    return MockedFeedbackResponse.generate_recent_feedbacks(limit)


def generate_mocked_feedback_summary(project_id: str) -> Dict[str, Any]:
    """
    Quick function to generate mocked feedback summary

    Args:
        project_id: Project identifier

    Returns:
        Dictionary with feedback summary
    """
    return MockedFeedbackResponse.generate_feedback_summary(project_id)
