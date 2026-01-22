"""
Standalone MCP server for biology data (optional - for external use)
Run with: python mcp_servers/biology_server.py
"""
from fastmcp import FastMCP
import asyncio

mcp_biology = FastMCP("Biology_Wikidata")

@mcp_biology.tool()
async def find_biological_strategy(function: str, environment: str = "") -> str:
    """
    Searches Wikidata for biological organisms that solve specific functional problems.
    
    Args:
        function: The biological function (e.g., 'adhesion', 'water collection')
        environment: Optional environmental context (e.g., 'desert', 'underwater')
    
    Returns:
        JSON string with organism, structure, and description
    """
    import json
    from services.biology_service import search_biological_strategy
    
    # Run the sync function in an executor to make it async-compatible
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, search_biological_strategy, function, environment)
    return json.dumps(result)

if __name__ == "__main__":
    print("🧬 Biology MCP Server starting...")
    print("   Endpoint: Wikidata SPARQL")
    mcp_biology.run()