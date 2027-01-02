# PR Agent MCP Review Lab — Unit 3 practice
AI-assisted original project aligned with Unit 3's PR review, CI and team notification workflows. This is a safe learning implementation, not an official exam submission. The public stateless live demo exposes 4 tools, 2 resources and 1 prompt on /api/mcp. It recommends review templates from file paths, can read public GitHub PR file metadata (bounded, no token or writes), and drafts a team notification using caller-supplied CI facts. The local FastAPI webhook receiver verifies real GitHub-style HMAC signatures and SQLite deduplicates deliveries; test fixtures are synthetic. There is no public webhook receiver or real Slack/PR write in the hosted demo, because those need authorization and secure durable infrastructure.

**Public directory listing (approved Dec 30, 2026):** [PR Agent MCP on MCPServers.org](https://mcpservers.org/servers/pr-agent-mcp-hosted-vercel-app) · [Hosted demo](https://pr-agent-mcp-hosted.vercel.app/) · Streamable HTTP: `https://pr-agent-mcp-hosted.vercel.app/api/mcp`. Directory inclusion is not an endorsement or a course credential.

Local: pip install -r requirements.txt uvicorn; uvicorn main:app --port 8000. To test actual MCP discovery, use Streamable HTTP at http://127.0.0.1:8000/api/mcp. Try recommend_pr_template with changed_files ["models/train.py","evaluation/heldout.py"]; list resources and prompts, then preview_team_notification. For real external notifications or PR actions, add secure authentication, durable webhook store, and explicit human approval. Do not submit confidential paths to public hosts.

[![PR Agent MCP on AllMCPs](https://allmcps.com/api/badge/pr-agent-mcp?style=directory)](https://allmcps.com/mcp/pr-agent-mcp)

AllMCPs approved this listing on Jan 2, 2027; the directory reports a live MCP handshake with four tools. Directory listing and tool discovery do not establish security certification or ownership verification.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-27-mcp-pr-agent
```

Use Python 3.11+ and a clean virtual environment. Install dependencies and Uvicorn, then run the application:

```sh
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell instead: .venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt uvicorn
uvicorn main:app --port 8000
```

Open http://127.0.0.1:8000/ or use MCP at `http://127.0.0.1:8000/api/mcp`. No API key for the synthetic workflow. With the two default model/evaluation paths, the response includes `template: model`, `changed_file_count: 2`, and `automation: draft_only`. A failure fixture for demo/model, run 123, returns a notification with `dry_run: true` and `sent: false`.

## Visual walkthrough

![PR Agent MCP Review Lab: Changed files, Read-only review, Expected response](docs/workflow.svg)

*Concept UI / source-derived fixture, not a screenshot.*
