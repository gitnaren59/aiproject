
import logging

from app.rag.search_service import portfolio_search_service
from app.ai.ollama_client import ollama_client

logger = logging.getLogger(__name__)


class RAGService:

    def generate_answer(
        self,
        question: str,
        limit: int = 3
    ) -> dict:
        """
        Retrieve relevant portfolio projects and
        generate an answer using the local LLM.
        """

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Retrieve relevant portfolio projects
        retrieved_projects = (
            portfolio_search_service.search_portfolio(
                query=question,
                limit=limit
            )
        )

        # Step 2: Prepare portfolio context
        if retrieved_projects:
            context_parts = []

            for index, project in enumerate(
                retrieved_projects, start=1
            ):
                context_parts.append(
                    f"""
Project {index}:
Name: {project['project_name']}
Description: {project['description']}
Similarity Score: {project['score']:.4f}
"""
                )

            portfolio_context = "\n".join(context_parts)

        else:
            portfolio_context = (
                "No relevant portfolio projects were found."
            )

        # Step 3: Prepare the LLM prompt
        system_prompt = """
You are an AI project analysis assistant.

Answer using only the supplied portfolio context.

Important rules:
1. Do not invent projects or experience.
2. Do not claim technologies that are not mentioned.
3. If the portfolio has no relevant experience, say so.
4. Clearly distinguish matching experience from missing skills.
5. Give a useful and honest answer.
"""

        user_prompt = f"""
USER QUESTION:
{question}

RETRIEVED PORTFOLIO CONTEXT:
{portfolio_context}

Analyze the available portfolio information and
answer the user's question honestly.
"""

        # Step 4: Generate response using local LLM
        answer = ollama_client.generate_response(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.2,
            max_tokens=1000
        )

        return {
            "question": question,
            "retrieved_projects": retrieved_projects,
            "answer": answer
        }


rag_service = RAGService()
