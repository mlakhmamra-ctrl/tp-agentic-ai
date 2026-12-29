"""Teste le serveur MCP seul (sans LLM ni LangGraph)."""
import asyncio, sys
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def main():
    params = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).parent / "sales_mcp_server.py")],
    )
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            print("Outils :", [t.name for t in (await s.list_tools()).tools])
            for name, args in [
                ("indicateurs_globaux", {}),
                ("analyser_ville", {"ville": "Casablanca"}),
                ("classement", {"dimension": "produit", "critere": "quantite"}),
                ("classement", {"dimension": "ville", "critere": "ca"}),
                ("verifier_indicateur", {"valeur": 500000, "indicateur": "ca"}),
                ("verifier_indicateur", {"valeur": 458000, "indicateur": "ca"}),
                ("contribution_ville", {"ville": "Casablanca"}),
                ("analyser_ville", {"ville": "Paris"}),
            ]:
                res = await s.call_tool(name, args)
                print(name, args, "->", res.content[0].text)

asyncio.run(main())
