"""Local MCP server "parcels". Gives Claude Code the three lookups in parcel_lookup.py.

Claude Code starts this file itself. Needs Python 3.10 or newer, the mcp package (version 2),
and psycopg.
"""

from mcp.server import MCPServer
from mcp.types import ToolAnnotations

from parcel_lookup import (
    count_parcels_by_land_use_and_zip,
    list_parcels_over_acreage,
    lookup_parcel_by_address,
)

server = MCPServer("parcels")

# Claude reads each function's own description to decide when to use it.
for function in (
    lookup_parcel_by_address,
    list_parcels_over_acreage,
    count_parcels_by_land_use_and_zip,
):
    server.tool(annotations=ToolAnnotations(read_only_hint=True))(function)

if __name__ == "__main__":
    server.run()
