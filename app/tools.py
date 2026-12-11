import httpx

def get_latest_github_repos(username: str) -> str:
    """Fetches the top 3 recently updated public GitHub repositories."""
    url = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=3"
    try:
        resp = httpx.get(url, timeout=5.0)
        if resp.status_code != 200:
            return f"Could not fetch GitHub repos for {username}."
        repos = resp.json()
        summary = [
            f"- {r['name']}: {r.get('description') or 'No description'} ({r['html_url']})"
            for r in repos
        ]
        return "\n".join(summary) if summary else "No public repositories found."
    except Exception as e:
        return f"GitHub lookup failed: {str(e)}"

def get_interview_availability() -> str:
    """Returns available time slots for a recruiter interview."""
    return "Available slots this week (IST): Tomorrow 4:00 PM - 6:00 PM, Friday 11:00 AM - 1:00 PM."