"""Start both servers exactly as their plugins do and nest 8 parts with every solver:  uv run --with "mcp>=2.1,<3" tools/try_servers.py"""

import json
import os
import re
import sys
import tempfile
import time
import tomllib
from pathlib import Path

import anyio
from mcp import Client
from mcp import StdioServerParameters

ROOT = Path(__file__).resolve().parent.parent
JOB = {
    "parts": [
        {"width": 200, "height": 100, "copies": 4},
        {"diameter": 60, "copies": 2},
        {"outline": [[0, 0], [150, 0], [150, 40], [50, 40], [50, 120], [0, 120]], "copies": 2},
    ],
    "sheets": [{"width": 600, "height": 400, "count": 2}],
    "spacing": 2,
    "units": "mm",
    "time_limit": 5,
}
TOOLS = {"inspect_parts", "nest", "compare_solvers", "pack_rows", "validate_layout"}


async def attempt(config: Path, variable: str) -> None:
    folder = config.parent
    entry = json.loads(config.read_text())["mcpServers"]["opennest"]
    args = [a.replace(f"${{{variable}}}", str(folder)) for a in entry["args"]]
    env = {k: v for k, v in os.environ.items() if not re.match(r"UV_(?!CACHE_DIR)|PYTHON|VIRTUAL_ENV", k)}
    started = time.monotonic()
    async with Client(StdioServerParameters(command=entry["command"], args=args, env=env, cwd=tempfile.gettempdir())) as client:
        found = {t.name for t in (await client.list_tools()).tools}
        assert TOOLS <= found, f"tools: {found}"
        print(f"{folder.name}: server {client.server_info.version} connected after {time.monotonic() - started:.1f} s")
        expected = {p["name"]: p["version"] for p in tomllib.loads((ROOT / "claude/uv.lock").read_text())["package"]}["opennest-mcp"]
        assert client.server_info.version == expected, f"server {client.server_info.version}, pinned {expected}"
        for solver in ("nfp", "collision", "constructive"):
            result = await client.call_tool("nest", JOB | {"solver": solver})
            assert not result.is_error, result.content[0].text
            layout = result.structured_content
            print(f"  {solver}: {layout['placed']} of {layout['total']} parts, check {'passed' if layout['check']['ok'] else 'FAILED'}")
            assert layout["placed"] == layout["total"] == 8 and layout["check"]["ok"]


async def main() -> None:
    with anyio.fail_after(900):
        await attempt(ROOT / "claude/.mcp.json", "CLAUDE_PLUGIN_ROOT")
        await attempt(ROOT / "antigravity/mcp_config.json", "PLUGIN_ROOT")


if __name__ == "__main__":
    sys.exit(anyio.run(main))
