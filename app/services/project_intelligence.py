
from app.services.project_analyzer import project_analyzer
from app.services.skill_matcher import skill_matcher
from app.services.scoring_service import scoring_service


class ProjectIntelligence:

    def analyze(
        self,
        project_title: str,
        project_description: str,
        budget: str = "Not specified"
    ) -> dict:

        # Step 1: Analyze incoming project.
        project_result = project_analyzer.analyze_project(
            project_title=project_title,
            project_description=project_description,
            budget=budget
        )

        analysis = project_result["analysis"]
        portfolio_projects = project_result["retrieved_projects"]

        # Step 2: Compare required skills with portfolio.
        skill_result = skill_matcher.match_skills(
            required_skills=analysis["required_skills"],
            portfolio_projects=portfolio_projects
        )

        # Step 3: Calculate suitability score.
        score_result = scoring_service.calculate_score(
            skill_match=skill_result,
            portfolio_projects=portfolio_projects,
            analysis=analysis
        )

        return {
            "project": {
                "title": project_title,
                "description": project_description,
                "budget": budget
            },
            "analysis": analysis,
            "skill_matching": skill_result,
            "portfolio_projects": portfolio_projects,
            "suitability": score_result
        }


project_intelligence = ProjectIntelligence()
