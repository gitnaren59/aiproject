
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database import repository
from app.schemas.project import ProjectCreateRequest
from app.services.project_persistence_service import (
    project_persistence_service
)

router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


@router.post("/analyze")
def analyze_and_save_project(
    request: ProjectCreateRequest,
    db: Session = Depends(get_db)
):
    try:
        return project_persistence_service.analyze_and_save(
            db,
            request.model_dump()
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Project analysis or database saving failed."
        )


@router.post("/{project_id}/proposals/generate")
def generate_and_save_proposal(
    project_id: int,
    db: Session = Depends(get_db)
):
    try:
        return project_persistence_service.generate_and_save_proposal(
            db,
            project_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Proposal generation or database saving failed."
        )


@router.get("/")
def list_projects(
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    projects = repository.get_all_projects(db, limit)

    return [
        {
            "id": project.id,
            "title": project.title,
            "platform": project.platform,
            "budget": project.budget,
            "status": project.status,
            "created_at": project.created_at
        }
        for project in projects
    ]


@router.get("/{project_id}")
def get_project(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = repository.get_project_by_id(db, project_id)

    if project is None:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "budget": project.budget,
        "platform": project.platform,
        "status": project.status,
        "analysis": (
            {
                "analysis": project.analysis.analysis,
                "skill_matching": project.analysis.skill_matching,
                "suitability": project.analysis.suitability,
                "portfolio_projects": (
                    project.analysis.portfolio_projects
                )
            }
            if project.analysis else None
        ),
        "proposals": [
            {
                "id": proposal.id,
                "proposal_text": proposal.proposal_text,
                "character_count": proposal.character_count,
                "status": proposal.status,
                "requires_user_approval": (
                    proposal.requires_user_approval
                )
            }
            for proposal in project.proposals
        ]
    }
