
from freelancersdk.session import Session
from freelancersdk.resources.projects.projects import search_projects
from freelancersdk.resources.projects.helpers import create_search_projects_filter
from freelancersdk.resources.projects.exceptions import ProjectsNotFoundException

from app.core.config import settings


class FreelancerClient:

    def __init__(self):
        self.oauth_token = settings.FREELANCER_OAUTH_TOKEN
        self.api_url = settings.FREELANCER_API_URL

    def check_configuration(self):
        return bool(self.oauth_token)

    def _get_session(self):
        if not self.oauth_token:
            raise ValueError(
                "Freelancer OAuth token is missing. "
                "Configure FREELANCER_OAUTH_TOKEN in .env"
            )

        return Session(
            oauth_token=self.oauth_token,
            url=self.api_url
        )

    def search_projects(self, keyword, limit=10):
        session = self._get_session()

        search_filter = create_search_projects_filter(
            sort_field="time_updated",
            or_search_query=True
        )

        try:
            result = search_projects(
                session,
                query=keyword,
                search_filter=search_filter,
                limit=limit
            )
            return result

        except ProjectsNotFoundException as exc:
            raise RuntimeError(
                f"Freelancer API error: {exc}"
            ) from exc


freelancer_client = FreelancerClient()
