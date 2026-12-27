#!/usr/bin/env python3
"""Check the connection to the HiTechCloud customer MCP server from this machine.

Without HITECHCLOUD_TOKEN: expects HTTP 401 with a WWW-Authenticate resource_metadata pointer and
prints the OAuth metadata (what an OAuth-capable client would discover).
With HITECHCLOUD_TOKEN: lists the tools the agent would get, read-only first.

Usage: python scripts/probe_mcp.py [--writes]
"""

from __future__ import annotations

import asyncio
import os
import re
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hitechcloud_agent.tooling import hitechcloud_toolset, mcp_url  # noqa: E402

INIT = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "probe", "version": "0"}},
}


def probe_unauthenticated(url: str) -> int:
    response = httpx.post(url, json=INIT, headers={"Accept": "application/json, text/event-stream"}, timeout=20)
    challenge = response.headers.get("www-authenticate", "")
    print(f"POST {url} without token -> HTTP {response.status_code}")
    print(f"WWW-Authenticate: {challenge}")
    match = re.search(r'resource_metadata="([^"]+)"', challenge)
    if response.status_code != 401 or not match:
        print("Expected 401 with resource_metadata", file=sys.stderr)
        return 1
    resource = httpx.get(match.group(1), timeout=20).json()
    issuer = resource["authorization_servers"][0]
    server = httpx.get(issuer.rstrip("/") + "/.well-known/oauth-authorization-server", timeout=20).json()
    print(f"resource: {resource['resource']}  scopes: {len(resource.get('scopes_supported', []))}")
    print(
        f"issuer: {server['issuer']}  registration: {server.get('registration_endpoint')}  "
        f"pkce: {server.get('code_challenge_methods_supported')}  "
        f"cimd: {server.get('client_id_metadata_document_supported')}"
    )
    return 0


async def list_tools(allow_writes: bool) -> int:
    toolset = hitechcloud_toolset(allow_writes=allow_writes)
    try:
        tools = await toolset.get_tools()
    except ConnectionError as err:
        print(f"Could not open an MCP session (token wrong, expired or revoked?): {err}", file=sys.stderr)
        return 1
    finally:
        await toolset.close()
    print(f"{len(tools)} tools exposed to the agent ({'all scopes' if allow_writes else 'read-only'}):")
    for tool in tools:
        print(f"  {tool.name}")
    return 0


def main() -> int:
    url = mcp_url()
    if not os.environ.get("HITECHCLOUD_TOKEN"):
        return probe_unauthenticated(url)
    return asyncio.run(list_tools("--writes" in sys.argv))


if __name__ == "__main__":
    sys.exit(main())
