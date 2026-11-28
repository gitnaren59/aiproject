
from unittest.mock import patch

import pytest

from app.services.proposal_generator import ProposalGenerator


def test_proposal_validation():
    generator = ProposalGenerator()

    proposal = (
        "Hello, I would be happy to help you build "
        "your inventory management application. "
        "I can use Python, FastAPI and PostgreSQL "
        "to develop the required functionality."
    )

    result = generator.validate_proposal(proposal)

    assert result == proposal


def test_empty_proposal_rejected():
    generator = ProposalGenerator()

    with pytest.raises(ValueError):
        generator.validate_proposal("")


def test_proposal_length_limit():
    generator = ProposalGenerator()

    proposal = "This is a proposal sentence. " * 100

    result = generator.validate_proposal(proposal)

    assert len(result) <= 1500


@patch(
    "app.services.proposal_generator.ollama_client.generate_response"
)
@patch(
    "app.services.proposal_generator.project_intelligence.analyze"
)
def test_generate_proposal(
    mock_analyze,
    mock_generate
):
    generator = ProposalGenerator()

    mock_analyze.return_value = {
        "analysis": {"project_category": "Inventory"},
        "skill_matching": {"coverage_percentage": 100},
        "suitability": {"score": 90},
        "portfolio_projects": [
            {"project_name": "Inventory Management"}
        ]
    }

    mock_generate.return_value = (
        "Hello, I would be happy to help you build "
        "your inventory management application using "
        "Python, FastAPI and PostgreSQL. I can help "
        "implement product management, stock tracking, "
        "inventory reports and REST APIs. I would first "
        "review your requirements and then develop "
        "the application in clear, manageable stages. "
        "I look forward to discussing your project."
    )

    result = generator.generate_proposal(
        project_title="Inventory Management",
        project_description="Build an inventory application.",
        budget="$500 - $1000"
    )

    assert result["status"] == "draft"
    assert result["requires_user_approval"] is True
    assert result["character_count"] <= 1500
    assert result["proposal"]
