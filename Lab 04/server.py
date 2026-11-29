"""Complaints MCP server (read-only). Requires: pip install "mcp[cli]"  (verify the current SDK API in its docs)."""
from mcp.server.fastmcp import FastMCP
import tools_impl

mcp = FastMCP("complaints")                  # server name shown to hosts

@mcp.tool()
def search_cases(query: str, limit: int = 5) -> str:
    """Search complaint cases by keyword. Returns at most `limit` (max 10) concise results with id, status,
    category, and a one-line summary. Use get_case with an id for more detail."""
    return tools_impl.search_cases(query, limit)

@mcp.tool()
def get_case(case_id: str, detail: str = "concise") -> str:
    """Get one case by id. detail='concise' returns the summary view; detail='full' adds the case detail text."""
    return tools_impl.get_case(case_id, detail)

if __name__ == "__main__":
    mcp.run()                                # stdio transport by default: launched by the host as a subprocess
