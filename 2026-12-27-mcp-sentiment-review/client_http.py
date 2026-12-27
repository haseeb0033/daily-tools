"""Connect to a public or local Gradio Streamable HTTP MCP endpoint."""
import argparse,asyncio,httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
async def main(url,text):
    async with httpx.AsyncClient(timeout=30) as client:
        async with streamable_http_client(url,http_client=client) as (rd,wr,_):
            async with ClientSession(rd,wr) as s:
                await s.initialize()
                print("Tools:",[t.name for t in (await s.list_tools()).tools])
                res=await s.call_tool("compare_baseline",{"text":text})
                if res.isError: raise RuntimeError(res)
                print(res.structuredContent or [c.text for c in res.content if hasattr(c,"text")])
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--url",default="http://127.0.0.1:7860/gradio_api/mcp/")
    p.add_argument("--text",default="The service is good but login is broken.")
    args=p.parse_args()
    asyncio.run(main(args.url,args.text))
