from mcp.server.fastmcp import FastMCP
from app.ragservice import retrieve_context
from app.tools import get_latest_github_repos, get_interview_availability

mcp = FastMCP("AI-Twin-MCP-Server")

@mcp.tool()
def search_my_resume(query: str) -> str:
    """Search the candidate's resume and project details using vector search."""
    chunks = retrieve_context(query, top_k=3)
    return "\n---\n".join(chunks)

@mcp.tool()
def fetch_github_projects(username: str) -> str:
    """Get live public GitHub repositories of the candidate."""
    return get_latest_github_repos(username)

@mcp.tool()
def check_interview_slots() -> str:
    """Get candidate's available interview slots."""
    return get_interview_availability()

if __name__ == "__main__":
    mcp.run()