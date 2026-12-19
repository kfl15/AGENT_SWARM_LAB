from pathlib import Path
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Source Registry")

@mcp.tool()
def scan_files() -> list[str]:
    """ List files in the sample folder."""
    folder = Path("sample_files")
    return sorted(item.name for item in folder.iterdir() if item.is_file())

if __name__ == "__main__":
    mcp.run()