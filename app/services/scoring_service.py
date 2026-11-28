
class ScoringService:

    def calculate_score(
        self,
        skill_match: dict,
        portfolio_projects: list[dict],
        analysis: dict
    ) -> dict:

        # 1. Skill coverage: 50 points maximum.
        skill_coverage = skill_match.get(
            "skill_coverage", 0
        )

        skill_score = skill_coverage * 0.50

        # 2. Portfolio relevance: 30 points maximum.
        best_similarity = max(
            (
                float(project.get("score", 0))
                for project in portfolio_projects
            ),
            default=0.0
        )

        # Convert cosine similarity to a bounded 0-100 scale.
        semantic_percentage = max(
            0.0,
            min(100.0, best_similarity * 100)
        )

        portfolio_score = semantic_percentage * 0.30

        # 3. Requirement clarity: 20 points maximum.
        clarity_fields = [
            "required_skills",
            "programming_languages",
            "frameworks",
            "databases",
            "main_features"
        ]

        populated_fields = sum(
            bool(analysis.get(field))
            for field in clarity_fields
        )

        clarity_percentage = (
            populated_fields / len(clarity_fields) * 100
        )

        clarity_score = clarity_percentage * 0.20

        final_score = round(
            skill_score + portfolio_score + clarity_score,
            2
        )

        if final_score >= 80:
            recommendation = "Strong Match"
        elif final_score >= 60:
            recommendation = "Potential Match"
        elif final_score >= 40:
            recommendation = "Low Match"
        else:
            recommendation = "Not Recommended"

        return {
            "final_score": final_score,
            "skill_score": round(skill_score, 2),
            "portfolio_score": round(portfolio_score, 2),
            "clarity_score": round(clarity_score, 2),
            "skill_coverage": round(skill_coverage, 2),
            "best_portfolio_similarity": round(
                best_similarity, 4
            ),
            "recommendation": recommendation,
            "scoring_weights": {
                "skills": 50,
                "portfolio_relevance": 30,
                "requirement_clarity": 20
            }
        }


scoring_service = ScoringService()
