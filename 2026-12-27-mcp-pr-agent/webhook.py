"""Local FastAPI webhook receiver. Requires explicit secret; no tunnel."""
import os
from fastapi import FastAPI, Request, Header, HTTPException
from workflow import EventStore
app=FastAPI()
@app.post("/github")
async def github(request:Request,x_hub_signature_256:str=Header(""),x_github_event:str=Header(""),x_github_delivery:str=Header("")):
    secret=os.environ.get("MCP_WEBHOOK_SECRET")
    if not secret: raise HTTPException(503,"Webhook secret not configured")
    body=bytearray()
    async for chunk in request.stream():
        body.extend(chunk)
        if len(body)>65536: raise HTTPException(413,"Payload too large")
    try:
        store=EventStore(os.getenv("MCP_EVENT_DB","events.sqlite"))
        return store.ingest(bytes(body),x_hub_signature_256,secret,x_github_event,x_github_delivery)
    except PermissionError as e: raise HTTPException(401,str(e))
    except (ValueError,TypeError,KeyError) as e: raise HTTPException(400,"Invalid event")
