"""A complete client example for the local stdio MCP server."""

import asyncio
from pathlib import Path

from fastmcp import Client
from fastmcp.client.transports import PythonStdioTransport


SERVER_FILE = Path(__file__).with_name("mcp_server.py")


async def main() -> None:
    transport = PythonStdioTransport(
        script_path=SERVER_FILE,
        python_cmd="python",
        cwd=SERVER_FILE.parent,
    )

    async with Client(transport) as client:
        tools = await client.list_tools()
        print("Available tools:")
        for tool in tools:
            print(f"- {tool.name}: {tool.description or 'No description'}")

        addition = await client.call_tool("add", {"a": 12, "b": 8})
        print(f"\n12 + 8 = {addition.data}")

        multiplication = await client.call_tool("multiply", {"a": 6, "b": 7})
        print(f"6 * 7 = {multiplication.data}")

        time_result = await client.call_tool(
            "current_time",
            {"timezone": "UTC"},
        )
        print(f"Current time: {time_result.data}")

        resources = await client.list_resources()
        print("\nAvailable resources:")
        for resource in resources:
            print(f"- {resource.uri}")

        status = await client.read_resource("resource://server/status")
        print(f"Server status: {status}")

        prompts = await client.list_prompts()
        print("\nAvailable prompts:")
        for prompt in prompts:
            print(f"- {prompt.name}: {prompt.description or 'No description'}")

        greeting = await client.get_prompt(
            "greeting",
            {"name": "Ada"},
        )
        print(f"\nGreeting prompt: {greeting}")


if __name__ == "__main__":
    asyncio.run(main())