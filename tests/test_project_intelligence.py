from app.services.skill_matcher import SkillMatcher
from app.services.scoring_service import ScoringService


def test_skill_matching():
    matcher = SkillMatcher()
    result = matcher.match_skills(
        required_skills=["Python", "FastAPI", "PostgreSQL"],
        portfolio_projects=[{
            "project_name": "Inventory",
            "skills": ["Inventory Management"],
            "technologies": ["Python", "FastAPI", "PostgreSQL"],
        }],
    )
    assert result["total_matched"] == 3
    assert result["skill_coverage"] == 100.0
    assert result["missing_skills"] == []


def test_missing_skill():
    matcher = SkillMatcher()
    result = matcher.match_skills(
        required_skills=["Python", "React"],
        portfolio_projects=[{
            "project_name": "Inventory",
            "skills": [],
            "technologies": ["Python"],
        }],
    )
    assert result["total_matched"] == 1
    assert result["missing_skills"] == ["React"]


def test_scoring():
    scorer = ScoringService()
    result = scorer.calculate_score(
        skill_match={"skill_coverage": 100},
        portfolio_projects=[{"score": 0.80}],
        analysis={
            "required_skills": ["Python"],
            "programming_languages": ["Python"],
            "frameworks": ["FastAPI"],
            "databases": ["PostgreSQL"],
            "main_features": ["Stock Tracking"],
        },
    )
    assert result["final_score"] == 94.0
    assert result["recommendation"] == "Strong Match"
