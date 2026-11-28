
from app.services.freelancer_data_source import fetch_projects

projects = fetch_projects()

print(f"\nTotal projects loaded: {len(projects)}")

for project in projects[:5]:
    print("-" * 60)
    print("ID:", project.get("id"))
    print("Title:", project.get("title"))
    print("Status:", project.get("status"))
    print("Posted timestamp:", project.get("time_submitted"))
    print("Description:", (project.get("description") or project.get("preview_description") or "")[:150])
