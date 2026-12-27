"""Integration test for the actual Gradio HTTP MCP endpoint."""
import asyncio, httpx, json, os, subprocess, sys, time
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
async def main():
    proc=subprocess.Popen([sys.executable,"-u","app.py"],env={**os.environ,"GRADIO_ANALYTICS_ENABLED":"False","NO_PROXY":"127.0.0.1,localhost,0.0.0.0","no_proxy":"127.0.0.1,localhost,0.0.0.0"},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        async with httpx.AsyncClient(trust_env=False,timeout=10) as client:
            for _ in range(50):
                if proc.poll() is not None: raise RuntimeError("Server exited")
                try:
                    r=await client.get("http://127.0.0.1:7860/")
                    if r.status_code==200: break
                except httpx.HTTPError: pass
                await asyncio.sleep(.4)
            else: raise RuntimeError("Web UI did not become ready")
            print("Web UI HTTP",r.status_code)
            async with streamable_http_client("http://127.0.0.1:7860/gradio_api/mcp/",http_client=client) as (rd,wr,_):
                async with ClientSession(rd,wr) as s:
                    await s.initialize()
                    tools=(await s.list_tools()).tools
                    print("Remote MCP tools:",[t.name for t in tools])
                    t=next(t for t in tools if "analyze_feedback" in t.name)
                    res=await s.call_tool(t.name,{"text":"The service is not good."})
                    assert not res.isError,res
                    raw=" ".join(c.text for c in res.content if hasattr(c,"text"))
                    print("Actual tool result:",raw)
                    assert "negative" in raw
    finally:
        proc.terminate()
        try: out=proc.communicate(timeout=5)[0]
        except subprocess.TimeoutExpired: proc.kill();out=proc.communicate()[0]
        print(out.decode(errors="replace")[-1800:])
if __name__=="__main__": asyncio.run(main())
