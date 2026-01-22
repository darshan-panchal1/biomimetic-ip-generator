"""
Standalone MCP server for USPTO patent data (optional - for external use)
Run with: python mcp_servers/uspto_server.py

Note: Requires USPTO_API_KEY in environment variables
Get your key from: https://patentsview.org/apis/keyrequest
"""
from fastmcp import FastMCP
import asyncio

mcp_uspto = FastMCP("USPTO_Search")

@mcp_uspto.tool()
async def search_patents(query_terms: str) -> str:
    """
    Searches US Patents using USPTO PatentsView API.
    
    Args:
        query_terms: Keywords or technical terms to search in patent abstracts
    
    Returns:
        Formatted string of patent results
    """
    from services.patent_service import search_patents as search_patents_service
    
    # Run the sync function in an executor to make it async-compatible
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, search_patents_service, query_terms)
    return result

if __name__ == "__main__":
    print("📄 USPTO MCP Server starting...")
    print("   Endpoint: USPTO PatentsView Search API")
    print("     Requires USPTO_API_KEY in environment")
    print("   → Request key from: https://patentsview.org/apis/keyrequest\n")
    mcp_uspto.run()