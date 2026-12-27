import asyncio,sys,subprocess,httpx,json,os
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
async def check(url):
 async with httpx.AsyncClient(timeout=25) as client:
  async with streamable_http_client(url,http_client=client) as (rd,wr,_):
   async with ClientSession(rd,wr) as s:
    await s.initialize()
    tools=[x.name for x in (await s.list_tools()).tools]
    resources=[str(x.uri) for x in (await s.list_resources()).resources]
    prompts=[x.name for x in (await s.list_prompts()).prompts]
    print("Tools",tools,"resources",resources,"prompts",prompts)
    assert len(tools)==4 and len(resources)==2 and "review_ci" in prompts
    r=await s.call_tool("recommend_pr_template",{"changed_files":["models/train.py"]})
    t=json.loads(r.content[0].text);assert not r.isError and t["template"]=="model";print("PR",t)
    r=await s.call_tool("preview_team_notification",{"repository":"demo/model","run_id":123,"conclusion":"failure"})
    t=json.loads(r.content[0].text);assert t["sent"] is False;print("Preview",t)
    p=await s.get_prompt("review_ci",{"repository":"demo/model","run_id":"123","conclusion":"failure"});assert p.messages
    a=await s.read_resource("workflow://review-policy");assert a.contents;print("Prompt and resource retrieved")
async def main():
 if len(sys.argv)>1:await check(sys.argv[1]);return
 p=subprocess.Popen([sys.executable,"-m","uvicorn","main:app","--host","127.0.0.1","--port","8002"],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 try:
  async with httpx.AsyncClient(trust_env=False) as c:
   for _ in range(60):
    if p.poll() is not None:raise RuntimeError("Server exited")
    try:
     r=await c.get("http://127.0.0.1:8002/")
     if r.status_code==200:break
    except httpx.HTTPError:pass
    await asyncio.sleep(.3)
   else:raise RuntimeError("startup timeout")
   raw=await c.post("http://127.0.0.1:8002/review",json={"changed_files":["models/train.py"]});assert raw.json()["template"]=="model";print("Web UI and REST",r.status_code,raw.status_code)
  os.environ["NO_PROXY"]="localhost,127.0.0.1"
  await check("http://127.0.0.1:8002/api/mcp")
 finally:
  p.terminate()
  try:print(p.communicate(timeout=5)[0].decode()[-1200:])
  except subprocess.TimeoutExpired:p.kill();p.communicate()
if __name__=="__main__":asyncio.run(main())
