
import json
import logging

from app.services.proposal_generator import proposal_generator
from app.rag.qdrant_service import qdrant_service

logging.basicConfig(level=logging.INFO)


def main():

    try:

        # Generate sample freelance proposal
        result = proposal_generator.generate_proposal(

            project_title="Build Inventory Management Software",

            project_description=(
                "We need a Python developer to build an "
                "inventory management application using "
                "FastAPI and PostgreSQL. The application "
                "should support product management, stock "
                "tracking, inventory reports and REST APIs."
            ),

            budget="$500 - $1000"
        )

        # Print complete result
        print("\n========== AI PROPOSAL RESULT ==========\n")

        print(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            )
        )

        # Print generated proposal separately
        print("\n========== GENERATED PROPOSAL ==========\n")

        print(result["proposal"])

        print("\nCharacter count:", result["character_count"])

        print(
            "Approval required:",
            result["requires_user_approval"]
        )

    except Exception:

        logging.exception("Proposal generation failed")

    finally:

        # Close local Qdrant connection
        qdrant_service.close()


if __name__ == "__main__":
    main()
