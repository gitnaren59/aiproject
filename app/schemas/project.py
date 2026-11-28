
from pydantic import BaseModel, ConfigDict, Field


class ProjectCreateRequest(BaseModel):

    title: str = Field(min_length=3, max_length=500)

    description: str = Field(min_length=10)

    budget: str = "Not specified"

    platform: str = "manual"

    external_project_id: str | None = None

    project_url: str | None = None


class ProjectResponse(BaseModel):

    id: int
    title: str
    description: str
    budget: str
    platform: str
    status: str

    model_config = ConfigDict(from_attributes=True)


class ProposalResponse(BaseModel):

    id: int
    project_id: int
    proposal_text: str
    character_count: int
    status: str
    requires_user_approval: bool

    model_config = ConfigDict(from_attributes=True)
