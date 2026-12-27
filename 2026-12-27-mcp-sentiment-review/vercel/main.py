"""Stateless public MCP server for synthetic English sentiment exercises."""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from analysis_core import sentiment, keywords, textblob_baseline

# Deliberately public, stateless, read-only tools; no secrets or private data.
# Disable local-host DNS rebinding check for deployment to public managed HTTPS.
mcp = FastMCP("Sentiment Evidence MCP",stateless_http=True,json_response=True,
              transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
              max_request_body_size=32768)
@mcp.tool()
def analyze_feedback(text: str)->dict:
    """Analyze English feedback; provide evidence and manual review label."""
    return sentiment(text)
@mcp.tool()
def compare_baseline(text: str)->dict:
    """Compare TextBlob sentiment baseline with transparent review routing."""
    return {"baseline":textblob_baseline(text),"review":sentiment(text)}
@mcp.tool()
def extract_keywords(text: str, limit: int=5)->dict:
    """Return frequent English keywords; limit 1–20."""
    return keywords(text,limit)
mcp_app=mcp.streamable_http_app()
@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run(): yield
app=FastAPI(lifespan=lifespan)
class Feedback(BaseModel):
    text: str=Field(min_length=1,max_length=4000)
@app.post("/analyze")
def analyze(data:Feedback):
    try: return compare_baseline(data.text)
    except ValueError as e: raise HTTPException(400,str(e))
@app.get("/",response_class=HTMLResponse)
def home():
    return """<!doctype html><html lang="en"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Sentiment Evidence MCP</title><style>body{font:16px system-ui;background:#eef2f9;color:#15213d;margin:0}main{max-width:680px;margin:30px auto;padding:22px}section{background:white;padding:24px;border-radius:16px;box-shadow:0 6px 22px #cbd5e1}textarea{box-sizing:border-box;width:100%;padding:12px;border:1px solid #9badc7;border-radius:8px;font:inherit}button{background:#284bd7;color:white;border:0;border-radius:9px;padding:12px 20px;font:inherit;margin:12px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef2f9;padding:16px;border-radius:8px}small{color:#44536c}</style><main><section><h1>Sentiment Evidence MCP</h1><p>Course practice • English TextBlob baseline + review evidence</p><textarea id="feedback" rows="4" maxlength="4000">The service is good, but login is broken.</textarea><button id="run">Analyze text</button><pre id="result">Ready.</pre><p>MCP endpoint: <code>/api/mcp</code> (Streamable HTTP)</p><small>AI-assisted learning project. Synthetic or public text only; no production accuracy claim.</small></section></main><script>document.querySelector('#run').onclick=async()=>{const out=document.querySelector('#result');out.textContent='Analyzing...';try{const r=await fetch('/analyze',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:document.querySelector('#feedback').value})});out.textContent=JSON.stringify(await r.json(),null,2)}catch(e){out.textContent='Request failed: '+e.message}}</script></html>"""
app.mount("/api",mcp_app)
