<p align="center"><img src="docs/presentation/images/banner-en.png" alt="HiTechCloud agent for Google ADK: A sample ADK agent that reads your HiTechCloud account and asks before it acts"></p>

# HiTechCloud agent for Google ADK

**English** · [Tiếng Việt](README.vi.md)

A sample [Agent Development Kit](https://adk.dev) agent that uses the [HiTechCloud](https://hitechcloud.vn) customer MCP server `https://mcp.hitechcloud.vn/mcp` as an `McpToolset` over Streamable HTTP. Try it with `adk web`, deploy it to Vertex AI Agent Engine, or register it in Gemini Enterprise. The toolset can also be imported into an agent you already have.

**Showcase**: [features, flow, components](docs/presentation/SHOWCASE.md) · **Overview deck**: [PowerPoint](docs/presentation/hitechcloud-adk-en.pptx), [PDF](docs/presentation/hitechcloud-adk-en.pdf)

<p align="center"><img src="docs/presentation/images/features-en.png" alt="Design of the agent: Read-only by default; Human approval; Token per session; Model choice; Reusable toolset; Agent Engine config"></p>

## How it works

<p align="center"><img src="docs/presentation/images/flow-en.png" alt="You ask → Agent picks a tool → You confirm → MCP server runs it"></p>

## Design rules of the sample

1. **Read-only by default**: only tools the server marks `readOnlyHint: true` are given to the model.
2. **Human approval**: with writes enabled, any call that carries `confirm: true` (paid, destructive or
   secret-revealing actions) pauses for an ADK tool confirmation, on top of the server's own check.
3. **No token in code**: a `header_provider` adds `Authorization: Bearer ...` per session from
   `HITECHCLOUD_TOKEN` (or from a Gemini Enterprise user token, see below).
4. **Model choice**: Gemini by default; or any model of the HiTechCloud AI Gateway
   (`https://ai-hub.hitechcloud.vn/gateway/v1`, OpenAI-compatible) through LiteLLM.

## Quick start

```bash
git clone https://github.com/hitechcloudvn/hitechcloud-adk && cd hitechcloud-adk
python -m venv .venv && . .venv/bin/activate
pip install -r hitechcloud_agent/requirements.txt
cp hitechcloud_agent/.env.example hitechcloud_agent/.env   # fill in the values, never commit it
adk web            # or: adk run hitechcloud_agent
```

`HITECHCLOUD_TOKEN` is a personal access token (`hbuat_...`) created at my.hitechcloud.vn → **API & MCP**
or in AI Hub (https://ai-hub.hitechcloud.vn → MCP HiTechCloud của tôi). Give it only the scopes the agent
needs, for example `services:read billing:read domains:read dns:read tickets:read`.

Check the connection without a model:

```bash
python scripts/probe_mcp.py            # no token: expects 401 + OAuth metadata
HITECHCLOUD_TOKEN=hbuat_... python scripts/probe_mcp.py           # lists read-only tools
HITECHCLOUD_TOKEN=hbuat_... python scripts/probe_mcp.py --writes  # lists every tool the scopes allow
```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `HITECHCLOUD_TOKEN` | (none) | Personal access token sent as `Authorization: Bearer` |
| `HITECHCLOUD_ALLOW_WRITES` | `0` | `1` exposes write tools; calls with `confirm: true` need approval |
| `HITECHCLOUD_AGENT_MODEL` | `gemini-3.5-flash` | Gemini model id, or `hitechcloud/<model id>` for the AI Gateway |
| `HITECHCLOUD_AI_API_KEY` | (none) | AI Gateway key `sk-...`, required for `hitechcloud/...` models |
| `HITECHCLOUD_AUTH_ID` | (none) | Gemini Enterprise authorization id; the user token is read from `temp:<id>` |
| `HITECHCLOUD_MCP_URL` | `https://mcp.hitechcloud.vn/mcp` | Override for testing |

Gemini itself is configured the usual ADK way (`GOOGLE_API_KEY`, or `GOOGLE_GENAI_USE_VERTEXAI=TRUE`
with `GOOGLE_CLOUD_PROJECT` / `GOOGLE_CLOUD_LOCATION`).

### Using HiTechCloud AI models

```bash
pip install litellm
export HITECHCLOUD_AGENT_MODEL=hitechcloud/<model id from GET /models>
export HITECHCLOUD_AI_API_KEY=sk-...
adk web
```

List model ids with
`curl -s https://ai-hub.hitechcloud.vn/gateway/v1/models -H "Authorization: Bearer $HITECHCLOUD_AI_API_KEY"`.
Usage is billed to your AI Hub wallet.

## Reuse the toolset in your own agent

```python
from google.adk.agents import LlmAgent
from hitechcloud_agent.tooling import hitechcloud_toolset

agent = LlmAgent(
    name="ops_helper",
    model="gemini-3.5-flash",
    instruction="... include the confirmation and untrusted-data rules from hitechcloud_agent/agent.py ...",
    tools=[hitechcloud_toolset(allow_writes=False)],
)
```

## Deploy to Vertex AI Agent Engine (Agent Runtime)

1. Store the token in Secret Manager and allow the agent's service account to read it
   (`roles/secretmanager.secretAccessor`):

   ```bash
   printf %s "hbuat_..." | gcloud secrets create hitechcloud-token --data-file=-
   ```

2. Copy `hitechcloud_agent/agent_engine_config.example.json` to
   `hitechcloud_agent/.agent_engine_config.json` (git-ignored). It maps `HITECHCLOUD_TOKEN` to the secret
   and keeps the agent read-only. Do not put the token itself in `.env` for deployment.

3. Deploy:

   ```bash
   adk deploy agent_engine --project=YOUR_PROJECT --region=us-central1 \
     --display_name="HiTechCloud assistant" hitechcloud_agent
   ```

   Note the resource name `projects/.../locations/.../reasoningEngines/RESOURCE_ID`.

## Register in Gemini Enterprise

In the Google Cloud console: **Gemini Enterprise → your app → Agents → Add agent → Custom agent via Agent
Runtime**, skip **Authorizations**, then enter a name, a description and the Agent Runtime resource path
from the deploy step. The Discovery Engine service account needs **Vertex AI User** and **Vertex AI
Viewer**. The REST equivalent is
`POST .../collections/default_collection/engines/APP_ID/assistants/default_assistant/agents` with
`adkAgentDefinition.provisionedReasoningEngine.reasoningEngine` set to that path.

### One account per agent (supported)

With the secret above, every user of the agent works on the **one** HiTechCloud account that owns the token
(for example a company's internal operations agent). Keep the token read-only unless you really need
writes.

### Per-user OAuth (not supported yet)

Gemini Enterprise can pass each user's own token in session state (`temp:<AUTH_ID>`, read by this agent
when `HITECHCLOUD_AUTH_ID` is set), but its authorization resource (`serverSideOauth2`) expects a
confidential client with a client secret, while the HiTechCloud authorization server only issues public
clients and requires PKCE (S256). Until that is confirmed to work, use one account per agent. Discovery
metadata: `https://mcp.hitechcloud.vn/.well-known/oauth-authorization-server`.

## Development

[![CI](https://github.com/hitechcloudvn/hitechcloud-adk/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/hitechcloud-adk/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

```bash
pip install -r hitechcloud_agent/requirements.txt pytest ruff
ruff check . && ruff format --check .
python -m pytest -q        # offline: no Gemini key or HiTechCloud token needed
```

## Links

1. MCP guide: https://developers.hitechcloud.vn/ket-noi-mcp
2. Customer MCP reference: https://developers.hitechcloud.vn/mcp-khach-hang
3. AI Hub and AI Gateway: https://developers.hitechcloud.vn/ai-hub
4. ADK MCP tools: https://adk.dev/tools-custom/mcp-tools/
5. Support: https://support.hitechcloud.vn

## License

[MIT](LICENSE)

## Project documents

[License](LICENSE) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Support](SUPPORT.md) · [Changelog](CHANGELOG.md)
