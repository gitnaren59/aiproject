
from unittest.mock import patch

import pytest

from app.services.proposal_generator import ProposalGenerator


@pytest.fixture
def saved_analysis():
    return {
        "analysis": {
            "project_category": "Inventory",
            "required_skills": ["Python", "FastAPI", "PostgreSQL"]
        },
        "skill_matching": {
            "coverage_percentage": 100
        },
        "suitability": {
            "score": 90,
            "recommendation": "Strong Match"
        },
        "portfolio_projects": [
            {
                "project_name": "Inventory Management",
                "technologies": ["Python", "FastAPI", "PostgreSQL"]
            }
        ]
    }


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
def test_generate_proposal_uses_saved_analysis(
    mock_generate,
    saved_analysis
):
    generator = ProposalGenerator()

    generator.load_prompt_template = lambda: (
        "Project: ${project_details}\n"
        "Analysis: ${project_analysis}\n"
        "Skills: ${skill_matching}\n"
        "Suitability: ${suitability}\n"
        "Portfolio: ${portfolio_context}"
    )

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
        budget="$500 - $1000",
        analysis_result=saved_analysis
    )

    assert result["status"] == "draft"
    assert result["requires_user_approval"] is True
    assert result["character_count"] <= 1500
    assert result["proposal"]

    mock_generate.assert_called_once()


def test_missing_saved_analysis_rejected():
    generator = ProposalGenerator()

    with pytest.raises(ValueError):
        generator.generate_proposal(
            project_title="Inventory Management",
            project_description="Build an inventory application.",
            analysis_result=None
        )


def test_incomplete_saved_analysis_rejected():
    generator = ProposalGenerator()

    with pytest.raises(ValueError):
        generator.generate_proposal(
            project_title="Inventory Management",
            project_description="Build an inventory application.",
            analysis_result={
                "analysis": {}
            }
        )
