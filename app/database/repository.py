
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database.models import Project, ProjectAnalysis, Proposal


def create_or_update_project(
    db: Session,
    project_data: dict
) -> Project:

    platform = project_data.get("platform", "manual")
    external_id = project_data.get("external_project_id")

    project = None

    if external_id:
        project = db.scalar(
            select(Project).where(
                Project.platform == platform,
                Project.external_project_id == external_id
            )
        )

    if project is None:
        project = Project(
            platform=platform,
            external_project_id=external_id,
            title=project_data["title"],
            description=project_data["description"],
            budget=project_data.get("budget", "Not specified"),
            project_url=project_data.get("project_url"),
            status="analyzed"
        )

        db.add(project)
        db.flush()

    else:
        project.title = project_data["title"]
        project.description = project_data["description"]
        project.budget = project_data.get(
            "budget", "Not specified"
        )
        project.project_url = project_data.get("project_url")
        project.status = "analyzed"

    return project


def save_project_analysis(
    db: Session,
    project_id: int,
    result: dict
) -> ProjectAnalysis:

    analysis_record = db.scalar(
        select(ProjectAnalysis).where(
            ProjectAnalysis.project_id == project_id
        )
    )

    if analysis_record is None:
        analysis_record = ProjectAnalysis(
            project_id=project_id,
            analysis=result["analysis"],
            skill_matching=result["skill_matching"],
            suitability=result["suitability"],
            portfolio_projects=result["portfolio_projects"]
        )

        db.add(analysis_record)

    else:
        analysis_record.analysis = result["analysis"]
        analysis_record.skill_matching = result["skill_matching"]
        analysis_record.suitability = result["suitability"]
        analysis_record.portfolio_projects = result[
            "portfolio_projects"
        ]

    db.flush()
    return analysis_record


def save_proposal(
    db: Session,
    project_id: int,
    proposal_result: dict
) -> Proposal:

    proposal = Proposal(
        project_id=project_id,
        proposal_text=proposal_result["proposal"],
        character_count=proposal_result["character_count"],
        status="draft",
        requires_user_approval=True
    )

    db.add(proposal)
    db.flush()

    return proposal


def get_project_by_id(
    db: Session,
    project_id: int
) -> Project | None:

    return db.scalar(
        select(Project)
        .options(
            selectinload(Project.analysis),
            selectinload(Project.proposals)
        )
        .where(Project.id == project_id)
    )


def get_all_projects(
    db: Session,
    limit: int = 50
) -> list[Project]:

    return list(
        db.scalars(
            select(Project)
            .order_by(Project.created_at.desc())
            .limit(limit)
        ).all()
    )
