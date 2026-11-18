"""A complete local stdio MCP server example.

Run directly, or use mcp_client.py to start it over stdio.
"""

from datetime import datetime

from fastmcp import FastMCP


mcp = FastMCP(
    "Lab02 Local MCP Server",
    instructions="A sample MCP server for tools, resources, and prompts.",
)


@mcp.tool
def add(a: float, b: float) -> float:
    """Add two numbers and return the result."""
    return a + b


@mcp.tool
def multiply(a: float, b: float) -> float:
    """Multiply two numbers and return the result."""
    return a * b


@mcp.tool
def current_time(timezone: str = "UTC") -> dict:
    """Return the current date and time."""
    now = datetime.now()
    return {
        "timezone": timezone,
        "iso8601": now.isoformat(timespec="seconds"),
    }


@mcp.resource("resource://server/status")
def server_status() -> dict:
    """Return basic status information about this MCP server."""
    return {
        "name": "Lab02 Local MCP Server",
        "status": "running",
        "protocol": "stdio",
    }


@mcp.prompt
def greeting(name: str) -> str:
    """Create a friendly greeting prompt."""
    return f"Write a friendly greeting for {name}. Keep it concise."


if __name__ == "__main__":
    mcp.run(transport="stdio")