
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database import models
from app.database import repository


@pytest.fixture
def db():

    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=test_engine)

    TestingSession = sessionmaker(
        bind=test_engine,
        expire_on_commit=False
    )

    session = TestingSession()

    yield session

    session.close()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_create_project(db):

    project = repository.create_or_update_project(
        db,
        {
            "title": "Inventory Management",
            "description": "Build an inventory management API.",
            "budget": "$500",
            "platform": "manual"
        }
    )

    db.commit()

    assert project.id is not None
    assert project.title == "Inventory Management"


def test_save_project_analysis(db):

    project = repository.create_or_update_project(
        db,
        {
            "title": "Inventory Management",
            "description": "Build an inventory management API."
        }
    )

    result = {
        "analysis": {"category": "Inventory"},
        "skill_matching": {"coverage_percentage": 90},
        "suitability": {"score": 85},
        "portfolio_projects": []
    }

    analysis = repository.save_project_analysis(
        db,
        project.id,
        result
    )

    db.commit()

    assert analysis.project_id == project.id
    assert analysis.suitability["score"] == 85


def test_save_proposal(db):

    project = repository.create_or_update_project(
        db,
        {
            "title": "Inventory Management",
            "description": "Build an inventory management API."
        }
    )

    proposal = repository.save_proposal(
        db,
        project.id,
        {
            "proposal": "This is a sample proposal.",
            "character_count": 28
        }
    )

    db.commit()

    assert proposal.project_id == project.id
    assert proposal.status == "draft"
    assert proposal.requires_user_approval is True


def test_external_project_deduplication(db):

    project_data = {
        "title": "Inventory Management",
        "description": "Build an inventory management API.",
        "platform": "freelancer",
        "external_project_id": "FL-1001"
    }

    first = repository.create_or_update_project(
        db,
        project_data
    )

    db.commit()

    updated_data = {
        **project_data,
        "title": "Updated Inventory Management"
    }

    second = repository.create_or_update_project(
        db,
        updated_data
    )

    db.commit()

    assert first.id == second.id
    assert second.title == "Updated Inventory Management"
