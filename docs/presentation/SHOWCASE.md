<p align="center"><img src="images/banner-en.png" alt="HiTechCloud agent for Google ADK"></p>

# HiTechCloud agent for Google ADK: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

A sample ADK agent that reads your HiTechCloud account and asks before it acts.

Download: [PowerPoint](hitechcloud-adk-en.pptx) · [PDF](hitechcloud-adk-en.pdf)

## What the sample settles for you

| Before | With this project |
| --- | --- |
| The model sees tools that can order or delete | Only tools marked readOnlyHint reach the model by default |
| A token is written into the agent's code | A header provider adds the token for each session |
| The agent is tied to one model vendor | Gemini by default, or any AI Gateway model through LiteLLM |

## Design of the agent

<img src="images/features-en.png" alt="Read-only by default; Human approval; Token per session; Model choice; Reusable toolset; Agent Engine config">

## How a request reaches your account

<img src="images/flow-en.png" alt="You ask → Agent picks a tool → You confirm → MCP server runs it">

## What is in the repository

| Part | What it does |
| --- | --- |
| hitechcloud_agent/agent.py | The root agent and its instructions |
| hitechcloud_agent/tooling.py | Toolset, tool filter, token lookup and confirmation rule |
| agent_engine_config.example.json | Example settings for Agent Engine |
| scripts/probe_mcp.py | Connects to the MCP server and lists what it offers |

## First run on your machine

1. Create a personal access token with read scopes
2. Install the requirements and choose a model
3. Run adk web and ask which services expire this month
4. Deploy to Agent Engine when the answers look right

```bash
git clone https://github.com/hitechcloudvn/hitechcloud-adk
cd hitechcloud-adk
pip install -r hitechcloud_agent/requirements.txt
cp hitechcloud_agent/.env.example hitechcloud_agent/.env

# check the connection without a model
HITECHCLOUD_TOKEN=hbuat_... python scripts/probe_mcp.py

adk web
```

## Good to know

- **One token is one account.** With HITECHCLOUD_TOKEN every user of the agent works on the same account
- **Per-user sign-in is limited.** Per-user OAuth in Gemini Enterprise is not supported by the server yet
- **It is a sample.** Review the instructions and scopes before sharing it with a team

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](hitechcloud-adk-en.pdf)
