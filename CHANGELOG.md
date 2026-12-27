# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-27

### Added

1. ADK agent `hitechcloud_agent` (google-adk 2.17.1) with the HiTechCloud customer MCP server as an
   `McpToolset` over Streamable HTTP: read-only tools by default (server `readOnlyHint`), optional writes
   with ADK tool confirmation for every `confirm: true` call, bearer token from `HITECHCLOUD_TOKEN` or a
   Gemini Enterprise user token via `header_provider`.
2. Optional HiTechCloud AI Gateway model through LiteLLM (`HITECHCLOUD_AGENT_MODEL=hitechcloud/<id>`).
3. `scripts/probe_mcp.py` connection check, Agent Engine config example with Secret Manager, Gemini
   Enterprise registration guide.
4. CI: ruff, offline pytest on Python 3.11 and 3.13, ADK agent loader, live 401 probe (non-blocking),
   public-content scan and gitleaks. Release workflow.

[Unreleased]: https://github.com/hitechcloudvn/hitechcloud-adk/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/hitechcloudvn/hitechcloud-adk/releases/tag/v0.1.0
