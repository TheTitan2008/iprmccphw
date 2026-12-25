import asyncio
import sys

import httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from rich.console import Console
from rich.markdown import Markdown


async def main():
    args = {}
    if len(sys.argv) > 1:
        args["section"] = int(sys.argv[1])
    if len(sys.argv) == 3:
        args["year"] = int(sys.argv[2])
    if len(sys.argv) == 4:
        args["number"] = int(sys.argv[2])
        args["year"] = int(sys.argv[3])

    url = "http://127.0.0.1:8001/mcp"
    async with httpx.AsyncClient(trust_env=False) as http:
        async with streamable_http_client(url, http_client=http) as (read, write, _):
            async with ClientSession(read, write) as client:
                info = await client.initialize()
                print("initialize  ", info.serverInfo.name, " · MCP", info.protocolVersion)
                tools = await client.list_tools()
                print("tools/list  ", [tool.name for tool in tools.tools])
                result = await client.call_tool("hse", args)
                print("tools/call   hse", args)
                if result.isError:
                    sys.exit(result.content[0].text)
                Console().print(Markdown(result.content[0].text))


if __name__ == "__main__":
    asyncio.run(main())
