"""Building blocks for connecting a Google ADK agent to the HiTechCloud customer MCP server.

Kept free of model configuration so it can be reused by other agents::

    from hitechcloud_agent.tooling import hitechcloud_toolset
    tools = [hitechcloud_toolset(allow_writes=False)]
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from typing import Any

from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

DEFAULT_MCP_URL = "https://mcp.hitechcloud.vn/mcp"
TOKEN_ENV = "HITECHCLOUD_TOKEN"  # noqa: S105 (variable name) personal access token hbuat_... (headless)
AUTH_ID_ENV = "HITECHCLOUD_AUTH_ID"  # Gemini Enterprise authorization id (per-user OAuth token)


def mcp_url() -> str:
    url = os.environ.get("HITECHCLOUD_MCP_URL", DEFAULT_MCP_URL)
    if not url.startswith("https://"):
        raise ValueError(f"HITECHCLOUD_MCP_URL must use https: {url!r}")
    return url


def resolve_token(state: Mapping[str, Any] | None = None, environ: Mapping[str, str] | None = None) -> str | None:
    """Pick the bearer token for this request.

    1. Gemini Enterprise passes the signed-in user's OAuth token in session state under
       ``temp:<AUTH_ID>`` when the agent is registered with an authorization resource.
    2. Otherwise the personal access token from ``HITECHCLOUD_TOKEN`` (for one account, e.g. a
       company's internal agent) is used.
    """
    env = os.environ if environ is None else environ
    auth_id = env.get(AUTH_ID_ENV, "").strip()
    if auth_id and state is not None:
        value = state.get(f"temp:{auth_id}")
        if isinstance(value, str) and value:
            return value
    token = env.get(TOKEN_ENV, "").strip()
    return token or None


def auth_headers(readonly_context: ReadonlyContext | None = None) -> dict[str, str]:
    """ADK ``header_provider``: called for every MCP session, so tokens are never baked in."""
    state = None
    if readonly_context is not None:
        try:
            state = readonly_context.state
        except (AttributeError, ValueError):
            state = None
    token = resolve_token(state)
    return {"Authorization": f"Bearer {token}"} if token else {}


def _annotation(tool: BaseTool, camel: str, snake: str) -> Any:
    """Read an MCP tool annotation; the MCP Python SDK uses snake_case attributes from 2.x."""
    raw = getattr(tool, "raw_mcp_tool", None)
    annotations = getattr(raw, "annotations", None)
    if annotations is None:
        return None
    value = getattr(annotations, snake, None)
    return getattr(annotations, camel, None) if value is None else value


def is_read_only(tool: BaseTool, readonly_context: ReadonlyContext | None = None) -> bool:
    """``tool_filter`` that keeps only tools the server marks ``readOnlyHint: true``.

    The HiTechCloud server sets the hint on every tool; tools that change data, cost money or reveal
    secrets have ``readOnlyHint: false`` and are hidden from the model.
    """
    return _annotation(tool, "readOnlyHint", "read_only_hint") is True


def needs_confirmation(confirm: Any = None, **_: Any) -> bool:
    """ADK ``require_confirmation``: ask the human before any call that sends ``confirm: true``.

    The server already refuses paid, destructive and secret-revealing actions without
    ``confirm: true``; this makes ADK pause for an explicit approval before the model may send it.
    """
    return confirm is True


def hitechcloud_toolset(*, allow_writes: bool = False, url: str | None = None) -> McpToolset:
    """Return an ``McpToolset`` for the HiTechCloud customer MCP server.

    ``allow_writes=False`` (default) exposes read-only tools only. With ``allow_writes=True`` every
    tool the token's scopes allow is exposed, and calls carrying ``confirm: true`` need approval.
    """
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=url or mcp_url(), timeout=30.0),
        tool_filter=None if allow_writes else is_read_only,
        header_provider=auth_headers,
        require_confirmation=needs_confirmation if allow_writes else False,
    )
