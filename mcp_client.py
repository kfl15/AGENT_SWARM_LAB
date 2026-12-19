import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def scan_files():
    server = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("scan_files", {})

            if result.isError:
                raise RuntimeError(result.content)

            return [item.text for item in result.content if item.type == "text"]

        

if __name__ == "__main__":
    print("observation: ", asyncio.run(scan_files()))
