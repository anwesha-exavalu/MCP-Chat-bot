from mcp.server.fastmcp import FastMCP
from duckduckgo_search import DDGS

mcp = FastMCP("duckduckgo-search")

@mcp.tool()
def web_search(query: str) -> str:
    """
    Search the web using DuckDuckGo (no API key required)
    """
    results = []

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=5):
            results.append(
                f"{r['title']} - {r['href']}"
            )

    return "\n".join(results)

if __name__ == "__main__":
    mcp.run()
