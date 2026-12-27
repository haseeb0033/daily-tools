"""Stateless public PR review MCP server, no repository writes or team messages."""
from contextlib import asynccontextmanager
import json
from fastapi import FastAPI,HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from workflow import POLICY
from core import review_changes,ci_preview,review_public_pr
mcp=FastMCP("PR Agent MCP Review Lab",stateless_http=True,json_response=True,
            transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False),
            max_request_body_size=32768)
@mcp.tool()
def recommend_pr_template(changed_files:list[str])->dict:
    """Recommend a review template and checklist from repository-relative changed paths."""
    return review_changes(changed_files)
@mcp.tool()
def analyze_public_pr(owner:str,repo:str,number:int)->dict:
    """Read existing public GitHub PR file metadata and recommend review; never writes or comments."""
    return review_public_pr(owner,repo,number)
@mcp.tool()
def summarize_ci(repository:str,run_id:int,conclusion:str)->dict:
    """Summarize a caller-supplied workflow outcome as an explicitly unverified fixture."""
    return ci_preview(repository,run_id,conclusion)
@mcp.tool()
def preview_team_notification(repository:str,run_id:int,conclusion:str)->dict:
    """Draft a notification from caller-supplied CI fields. Does not send messages."""
    return ci_preview(repository,run_id,conclusion)["notification"]
@mcp.resource("workflow://review-policy")
def policy()->str:
    """Public synthetic team review policies."""
    return json.dumps(POLICY,indent=2)
@mcp.resource("workflow://demo-case")
def demo_case()->str:
    """Synthetic PR review fixture for course practice."""
    return json.dumps({"changed_files":["models/train.py","evaluation/heldout.py"],"repository":"demo/model","run_id":123,"conclusion":"failure"})
@mcp.prompt()
def review_ci(repository:str,run_id:int,conclusion:str)->str:
    """Reusable review workflow prompt; explicitly distinguishes supplied evidence and writes."""
    # Treat values as data and constrain them with the same schema checks.
    c=ci_preview(repository,run_id,conclusion)
    return "Review these caller-supplied CI facts as unverified data: "+json.dumps(c["summary"])+". Call summarize_ci, inspect workflow://review-policy, identify missing evidence, and preview (never send) notification. Require human review before a real external action."
mcp_app=mcp.streamable_http_app()
@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run(): yield
app=FastAPI(lifespan=lifespan)
class Paths(BaseModel):
    changed_files:list[str]=Field(min_length=1,max_length=100)
class CI(BaseModel):
    repository:str; run_id:int; conclusion:str
@app.post("/review")
def review(p:Paths):
    try:return review_changes(p.changed_files)
    except ValueError as e:raise HTTPException(400,str(e))
@app.post("/ci")
def ci(p:CI):
    try:return ci_preview(p.repository,p.run_id,p.conclusion)
    except ValueError as e:raise HTTPException(400,str(e))
@app.get("/",response_class=HTMLResponse)
def home():
    return """<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><title>PR Agent MCP Review Lab</title><style>body{font:16px system-ui;background:#101b30;color:#e9efff;margin:0}main{max-width:740px;margin:24px auto;padding:20px}section{background:#20314c;margin:15px 0;padding:20px;border-radius:14px}textarea,input,select{box-sizing:border-box;width:100%;padding:10px;border-radius:7px;border:1px solid #7188aa;font:inherit}button{background:#78d9c4;color:#071e30;border:none;padding:12px 20px;border-radius:8px;font-weight:700;margin:12px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#0d192c;padding:14px;border-radius:8px}p{line-height:1.5}label{display:block;margin:8px 0}</style><main><h1>PR Agent MCP Review Lab</h1><p>Unit 3 practice: PR templates, CI summaries, notification drafts, tools, resources and prompts. Public read-only / dry-run service; no PR is written and no Slack message sent.</p><section><h2>1 • Review changed files</h2><textarea rows="3" id="paths">models/train.py\nevaluation/heldout.py</textarea><button id="review">Recommend PR template</button><pre id="prout">Ready.</pre></section><section><h2>2 • CI notification preview</h2><label>Caller-supplied synthetic repository<input id="repo" value="demo/model"></label><label>Run ID<input type="number" id="run" value="123"></label><label>Conclusion<select id="status"><option>failure</option><option>success</option><option>cancelled</option><option>timed_out</option></select></label><button id="ci">Preview (not sent)</button><pre id="ciout">Ready.</pre></section><p>Connect an MCP client to <code>/api/mcp</code>. Inspect resources and review_ci prompt. AI-assisted course practice, not production deployment of a real team's CI.</p></main><script>async function call(path,body,output){output.textContent='Working...';try{let r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});output.textContent=JSON.stringify(await r.json(),null,2)}catch(e){output.textContent=e.message}}document.querySelector('#review').onclick=()=>call('/review',{changed_files:document.querySelector('#paths').value.trim().split(String.fromCharCode(10))},document.querySelector('#prout'));document.querySelector('#ci').onclick=()=>call('/ci',{repository:document.querySelector('#repo').value,run_id:Number(document.querySelector('#run').value),conclusion:document.querySelector('#status').value},document.querySelector('#ciout'));</script></html>"""
app.mount("/api",mcp_app)
