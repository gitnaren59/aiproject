
import json
import logging
import re

from app.ai.ollama_client import ollama_client
from app.rag.search_service import portfolio_search_service

logger = logging.getLogger(__name__)


class ProjectAnalyzer:

    def _parse_json(self, response: str) -> dict:
        """Parse JSON returned by the local LLM."""

        cleaned = response.strip()

        # Remove optional Markdown code fences.
        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            cleaned,
            flags=re.IGNORECASE
        )

        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError as error:
            logger.error("Invalid LLM JSON response: %s", response)
            raise ValueError("LLM returned invalid JSON.") from error

        if not isinstance(result, dict):
            raise ValueError("AI analysis must be a JSON object.")

        required_keys = [
            "project_category",
            "project_summary",
            "required_skills",
            "programming_languages",
            "frameworks",
            "databases",
            "main_features"
        ]

        for key in required_keys:
            if key not in result:
                raise ValueError(f"AI response is missing: {key}")

        list_keys = [
            "required_skills",
            "programming_languages",
            "frameworks",
            "databases",
            "main_features"
        ]

        for key in list_keys:
            if not isinstance(result[key], list):
                raise ValueError(f"'{key}' must be a list.")

        return result

    def analyze_project(
        self,
        project_title: str,
        project_description: str,
        budget: str = "Not specified"
    ) -> dict:

        if not project_title or not project_title.strip():
            raise ValueError("Project title cannot be empty.")

        if not project_description or not project_description.strip():
            raise ValueError("Project description cannot be empty.")

        # Retrieve portfolio context.
        search_query = (
            f"{project_title}\n{project_description}"
        )

        portfolio_projects = (
            portfolio_search_service.search_portfolio(
                query=search_query,
                limit=5
            )
        )

        portfolio_context = json.dumps(
            portfolio_projects,
            ensure_ascii=False,
            indent=2
        )

        system_prompt = """
You are a professional freelance software project analyst.

Analyze the supplied freelance project.

Return ONLY a valid JSON object with this structure:

{
  "project_category": "string",
  "project_summary": "string",
  "required_skills": ["string"],
  "programming_languages": ["string"],
  "frameworks": ["string"],
  "databases": ["string"],
  "main_features": ["string"],
  "other_requirements": ["string"],
  "analysis_notes": "string"
}

Rules:
1. Extract requirements from the project description only.
2. Do not invent technologies or requirements.
3. Keep skill names concise.
4. Return empty arrays when information is unavailable.
5. Do not claim that the user has a skill just because
   the project requires that skill.
6. Portfolio context is reference information only.
7. Return JSON, without Markdown fences.
"""

        user_prompt = f"""
PROJECT TITLE:
{project_title}

PROJECT DESCRIPTION:
{project_description}

BUDGET:
{budget}

RELATED PORTFOLIO PROJECTS:
{portfolio_context}

Analyze the project requirements.
"""

        response = ollama_client.generate_response(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.1,
            max_tokens=1200
        )

        analysis = self._parse_json(response)

        return {
            "project_title": project_title,
            "project_description": project_description,
            "budget": budget,
            "analysis": analysis,
            "retrieved_projects": portfolio_projects
        }


project_analyzer = ProjectAnalyzer()
