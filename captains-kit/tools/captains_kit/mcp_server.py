"""Captain's Kit MCP server over stdio.

Uses the official `mcp` SDK when it is installed (pip install mcp); otherwise a built-in
minimal JSON-RPC 2.0 stdio implementation with the same tools (stdlib only).
Force the built-in path with CKIT_MINIMAL=1.

Run:  python -m captains_kit.mcp_server      (from tools/, or with tools/ on PYTHONPATH)
"""
import json
import os
import sys
import traceback

from . import __version__
from .api import TOOLS, call

NAME = "captains-kit"
PROTOCOL = "2025-06-18"


def _text(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1, default=str)


def run_sdk():
    """Official SDK path. Supports the 1.x decorator API and the 2.x constructor API."""
    import anyio
    import mcp.types as types
    from mcp.server.lowlevel import Server
    from mcp.server.stdio import stdio_server

    def tool_list():
        return [types.Tool(name=n, description=t["description"], inputSchema=t["schema"]) for n, t in TOOLS.items()]

    def tool_call(name, arguments):
        try:
            return False, _text(call(name, arguments or {}))
        except Exception as e:
            return True, f"{type(e).__name__}: {e}"

    if hasattr(Server, "list_tools"):  # mcp 1.x
        server = Server(NAME)

        @server.list_tools()
        async def _list():
            return tool_list()

        @server.call_tool()
        async def _call(name, arguments):
            err, text = tool_call(name, arguments)
            if err:
                raise ValueError(text)
            return [types.TextContent(type="text", text=text)]
    else:  # mcp 2.x
        async def _list(ctx, params):
            return types.ListToolsResult(tools=tool_list())

        async def _call(ctx, params):
            err, text = tool_call(params.name, params.arguments)
            return types.CallToolResult(content=[types.TextContent(type="text", text=text)], isError=err)

        server = Server(NAME, version=__version__, on_list_tools=_list, on_call_tool=_call)

    async def main():
        async with stdio_server() as (r, w):
            await server.run(r, w, server.create_initialization_options())

    print("captains-kit: serving via mcp SDK", file=sys.stderr, flush=True)
    anyio.run(main)


def handle(msg):
    """Minimal MCP JSON-RPC handler. Returns a response dict or None for notifications."""
    mid = msg.get("id")
    method = msg.get("method")
    if mid is None:
        return None
    try:
        if method == "initialize":
            pv = (msg.get("params") or {}).get("protocolVersion") or PROTOCOL
            result = {"protocolVersion": pv, "capabilities": {"tools": {"listChanged": False}},
                      "serverInfo": {"name": NAME, "version": __version__}}
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": [{"name": n, "description": t["description"], "inputSchema": t["schema"]} for n, t in TOOLS.items()]}
        elif method == "tools/call":
            p = msg.get("params") or {}
            try:
                res = call(p.get("name"), p.get("arguments") or {})
                result = {"content": [{"type": "text", "text": _text(res)}], "isError": False}
            except Exception as e:
                result = {"content": [{"type": "text", "text": f"{type(e).__name__}: {e}"}], "isError": True}
        else:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    except Exception as e:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": str(e)}}


def run_minimal(stdin=sys.stdin, stdout=sys.stdout):
    for line in stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            stdout.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}) + "\n")
            stdout.flush()
            continue
        resp = handle(msg)
        if resp is not None:
            stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            stdout.flush()


def main():
    if os.environ.get("CKIT_MINIMAL") != "1":
        try:
            import mcp  # noqa: F401
            return run_sdk()
        except ImportError:
            pass
        except Exception:  # SDK API drift: fall back rather than fail
            traceback.print_exc(file=sys.stderr)
            print("captains-kit: SDK path failed; falling back to the built-in server", file=sys.stderr)
    print("captains-kit: serving via built-in stdio server", file=sys.stderr, flush=True)
    run_minimal()


if __name__ == "__main__":
    main()
