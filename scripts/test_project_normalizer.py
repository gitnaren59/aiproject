
from app.services.project_normalizer import project_normalizer
from app.services.freelancer_data_source import fetch_projects


projects = fetch_projects()

if not projects:
    raise RuntimeError("No projects loaded from the data source.")

success_count = 0

for raw_project in projects:
    try:
        normalized = project_normalizer.normalize(raw_project)

        print("-" * 60)
        print("ID:", normalized["external_project_id"])
        print("Title:", normalized["title"])
        print("Platform:", normalized["platform"])
        print("Budget:", normalized["budget"])
        print("Posted:", normalized["posted_at"])
        print("Skills:", normalized["skills"])
        print("URL:", normalized["project_url"])

        success_count += 1

    except ValueError as error:
        print("Skipped invalid project:", error)

print("-" * 60)
print(f"Successfully normalized: {success_count}/{len(projects)}")

if success_count == 0:
    raise RuntimeError("No projects could be normalized.")
