
import re
from typing import Any


class SkillMatcher:

    # Normalize common technology naming variations.
    ALIASES = {
        "postgres": "postgresql",
        "postgresql database": "postgresql",
        "fast api": "fastapi",
        "python3": "python",
        "js": "javascript",
        "node": "node.js",
        "nodejs": "node.js",
        "ml": "machine learning"
    }

    def normalize(self, value: str) -> str:
        value = value.lower().strip()
        value = re.sub(r"\s+", " ", value)
        return self.ALIASES.get(value, value)

    def match_skills(
        self,
        required_skills: list[str],
        portfolio_projects: list[dict[str, Any]]
    ) -> dict:

        portfolio_skills = set()
        skill_sources = {}

        for project in portfolio_projects:
            values = (
                project.get("skills", [])
                + project.get("technologies", [])
            )

            for value in values:
                normalized = self.normalize(value)
                portfolio_skills.add(normalized)

                skill_sources.setdefault(
                    normalized, []
                ).append(project.get("project_name", "Unknown"))

        matched = []
        missing = []

        for skill in required_skills:
            normalized = self.normalize(skill)

            if normalized in portfolio_skills:
                matched.append({
                    "skill": skill,
                    "portfolio_projects": skill_sources[normalized]
                })
            else:
                missing.append(skill)

        total = len(required_skills)

        coverage = (
            len(matched) / total * 100
            if total else 0.0
        )

        return {
            "required_skills": required_skills,
            "matched_skills": matched,
            "missing_skills": missing,
            "total_required": total,
            "total_matched": len(matched),
            "skill_coverage": round(coverage, 2)
        }


skill_matcher = SkillMatcher()
