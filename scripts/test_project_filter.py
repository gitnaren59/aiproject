
import time

from app.services.freelancer_data_source import fetch_projects
from app.services.project_normalizer import project_normalizer
from app.services.project_filter import project_filter


raw_projects = fetch_projects()

normalized_projects = [
    project_normalizer.normalize(project)
    for project in raw_projects
]

result = project_filter.filter_projects(normalized_projects)

print("\n========== PROJECT FILTER RESULT ==========")
print("Total received:", result["total_received"])
print("Total eligible:", result["total_eligible"])
print("Rejected:", result["rejected"])

for project in result["projects"]:
    print("-" * 60)
    print("ID:", project["external_project_id"])
    print("Title:", project["title"])
    print("Budget:", project["budget"])
    print("Posted:", project["posted_at"])

print("\n========== FILTER TEST ==========")

# Test the filter independently with a known recent project.
now = int(time.time())

test_project = {
    "posted_timestamp": now - 300,
    "source_status": "active",
    "frontend_project_status": "open",
}

assert project_filter.is_recent(test_project, now)
assert project_filter.is_active(test_project)

# A project posted two hours ago must fail.
old_project = {
    "posted_timestamp": now - 7200,
    "source_status": "active",
    "frontend_project_status": "open",
}

assert not project_filter.is_recent(old_project, now)

# A frozen project must fail the active check.
frozen_project = {
    "posted_timestamp": now - 300,
    "source_status": "frozen",
    "frontend_project_status": "open",
}

assert not project_filter.is_active(frozen_project)

print("All filter tests passed!")
