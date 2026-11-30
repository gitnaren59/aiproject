
import logging
from pathlib import Path
from string import Template

from app.ai.ollama_client import ollama_client

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]

PROMPT_FILE = BASE_DIR / "prompts" / "proposal_generation.txt"

MAX_PROPOSAL_LENGTH = 1500


class ProposalGenerator:

    def load_prompt_template(self) -> str:
        if not PROMPT_FILE.exists():
            raise FileNotFoundError(
                f"Proposal prompt not found: {PROMPT_FILE}"
            )

        return PROMPT_FILE.read_text(encoding="utf-8")

    def validate_proposal(self, proposal: str) -> str:
        if not proposal or not proposal.strip():
            raise ValueError("Generated proposal is empty.")

        proposal = proposal.strip()

        if proposal.startswith("```"):
            lines = proposal.splitlines()

            if lines[-1].strip().startswith("```"):
                proposal = "\n".join(lines[1:-1]).strip()

        if len(proposal) > MAX_PROPOSAL_LENGTH:
            proposal = proposal[:MAX_PROPOSAL_LENGTH].rsplit(
                " ", 1
            )[0].rstrip()

        if len(proposal) < 100:
            raise ValueError(
                "Generated proposal is too short. "
                "Please review the model response."
            )

        return proposal

    def generate_proposal(
        self,
        project_title: str,
        project_description: str,
        analysis_result: dict,
        budget: str = "Not specified"
    ) -> dict:
        """
        Generate proposal using previously saved AI analysis.

        IMPORTANT:
        This method does not call project_intelligence.analyze().
        It reuses the analysis provided by the persistence service.
        """

        if not analysis_result:
            raise ValueError(
                "Saved project analysis is required to generate proposal."
            )

        required_keys = [
            "analysis",
            "skill_matching",
            "suitability",
            "portfolio_projects"
        ]

        missing_keys = [
            key for key in required_keys
            if key not in analysis_result
        ]

        if missing_keys:
            raise ValueError(
                f"Saved analysis is missing fields: {missing_keys}"
            )

        project_details = (
            f"Title: {project_title}\n"
            f"Description: {project_description}\n"
            f"Budget: {budget}"
        )

        analysis = analysis_result["analysis"]
        skill_matching = analysis_result["skill_matching"]
        suitability = analysis_result["suitability"]
        portfolio_projects = analysis_result["portfolio_projects"]

        template = self.load_prompt_template()

        prompt = Template(
            template.replace("{", "${").replace("}", "}")
        ).safe_substitute(
            project_details=project_details,
            project_analysis=str(analysis),
            skill_matching=str(skill_matching),
            suitability=str(suitability),
            portfolio_context=str(portfolio_projects)
        )

        raw_proposal = ollama_client.generate_response(
            prompt=prompt,
            system_prompt=(
                "You are a professional freelance proposal writer. "
                "Follow the supplied instructions and portfolio facts. "
                "Never invent experience."
            ),
            temperature=0.3,
            max_tokens=700
        )

        proposal = self.validate_proposal(raw_proposal)

        logger.info(
            "Proposal generated using saved analysis for: %s",
            project_title
        )

        return {
            "project_title": project_title,
            "budget": budget,
            "suitability": suitability,
            "proposal": proposal,
            "character_count": len(proposal),
            "maximum_characters": MAX_PROPOSAL_LENGTH,
            "status": "draft",
            "requires_user_approval": True
        }


proposal_generator = ProposalGenerator()
