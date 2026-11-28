from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.services.freelancer_service import freelancer_service
from app.services.freelancer_pipeline_service import (
    freelancer_pipeline_service,
)

router = APIRouter(
    prefix="/freelancer",
    tags=["Freelancer Integration"],
)


@router.get("/projects")
def fetch_freelancer_projects(
    keyword: str | None = Query(default=None, min_length=2),
    limit: int = Query(default=10, ge=1, le=50),
):
    """Fetch projects only; does not analyze or save them."""
    try:
        return freelancer_service.fetch_projects(
            keyword=keyword,
            limit=limit,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Freelancer fetch failed: {exc}",
        ) from exc


@router.post("/process")
def process_freelancer_projects(db: Session = Depends(get_db)):
    """Run fetch -> filter -> AI/RAG -> MariaDB -> proposal -> email."""
    try:
        return freelancer_pipeline_service.run(db)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Freelancer pipeline failed: {exc}",
        ) from exc
