---
title: Sentiment Evidence MCP
emoji: 🔍
colorFrom: blue
colorTo: indigo
sdk: gradio
sdk_version: 6.34.0
app_file: app.py
pinned: false
---
# Sentiment Evidence MCP
An AI-assisted Unit 2 practice project for the Hugging Face MCP course. A real web UI and MCP server expose an English sentiment analysis baseline (TextBlob) and a transparent review-routing lexicon. The review route abstains on mixed or unsupported input; it is not calibrated or a production classifier.

**Use the interface** with a synthetic English feedback sentence. Analyze feedback shows the evidence rule; compare baseline shows TextBlob polarity, subjectivity and the review output side by side. Extract keywords supplies token counts.

**MCP client:** connect locally to the Gradio `/gradio_api/mcp/` Streamable HTTP endpoint, or remotely to the Vercel endpoint `https://sentiment-mcp-hosted.vercel.app/api/mcp`. Available tools: analyze_feedback, extract_keywords, compare_baseline. Example MCP argument: `{"text":"The service is not good."}`. Local stdio is also available via `python unit2_server.py`.

Local run:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Validation: local real MCP SDK stdio calls and Gradio Streamable HTTP tool discovery/call succeeded. Feedback unit tests covered negation, mixed sentiment, unknown evidence, invalid input, keywords and TextBlob baseline. No remote LLM or paid inference needed. Public demo: do not submit private text. No benchmark accuracy claim.

After starting `app.py`, run `python client_http.py --text "The service is not good."` in a second terminal. Run `python http_test.py` to verify the local HTTP integration from a single command.

**Deployment status:** local Gradio implementation verified; the free Vercel alternative is deployed at [Sentiment MCP](https://sentiment-mcp-hosted.vercel.app/) with Streamable HTTP at `/api/mcp`. No paid Hugging Face Space deployed. [Public MCPServers.org listing](https://mcpservers.org/servers/sentiment-mcp-hosted-vercel-app) approved Dec 30, 2026. Directory inclusion is not an endorsement or a course credential.

[Sentiment MCP on AllMCPs](https://allmcps.com/mcp/sentiment-mcp) — submitted for review Jan 2, 2027. The directory reports a live MCP handshake with three tools; listing approval and ownership verification are pending.

## Get started

Clone the repository once, then open this project folder:

```sh
git clone https://github.com/haseeb0033/daily-tools.git
cd daily-tools/2026-12-27-mcp-sentiment-review
```

Use Python 3.11+ and the virtual-environment setup below. For Windows PowerShell, use `.venv\\Scripts\\Activate.ps1` instead of `source`. After launching Gradio, open http://127.0.0.1:7860/ (default port). Local Gradio MCP: `http://127.0.0.1:7860/gradio_api/mcp/`. The example “The service is not good.” produces a negative lexicon label, evidence `good: -1` and total score -1. Alternative serverless setup is documented in [vercel/README.md](vercel/README.md); its endpoint differs from Gradio's.

## Visual walkthrough

![Sentiment Evidence MCP: Feedback input, Analyze feedback, Expected response](docs/workflow.svg)

*Concept UI / source-derived example, not a screenshot.*
