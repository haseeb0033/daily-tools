# Sentiment Evidence: serverless MCP
Alternative transport and hosting package for the Unit 2 AI-assisted course practice. Same tested sentiment core as Gradio project. Public stateless FastAPI/MCP service with no credentials or external actions; browser form and REST endpoint as well as genuine Streamable HTTP MCP at /api/mcp. English examples only. Course implementation was assisted by Codex. This is not a deployment on Hugging Face.

Run `python -m pip install -r requirements.txt uvicorn httpx` then `uvicorn main:app --port 8000`. Use MCP client at http://127.0.0.1:8000/api/mcp. Providers may impose rate or free-tier limits. No external input logging by application design; do not send private text to public hosting.
