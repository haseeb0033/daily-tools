import asyncio,subprocess,sys,os,httpx
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
async def main():
 p=subprocess.Popen([sys.executable,"-m","uvicorn","main:app","--host","127.0.0.1","--port","8000"],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 try:
  async with httpx.AsyncClient(trust_env=False) as client:
   for _ in range(60):
    if p.poll() is not None: raise RuntimeError("Server exited")
    try:
     r=await client.get("http://127.0.0.1:8000/")
     if r.is_success: break
    except httpx.HTTPError: pass
    await asyncio.sleep(.3)
   else: raise RuntimeError("Startup timeout")
   print('UI',r.status_code)
   r=await client.post('http://127.0.0.1:8000/analyze',json={'text':'not good'})
   assert r.json()['review']['label']=='negative',r.text
   async with streamable_http_client('http://127.0.0.1:8000/api/mcp',http_client=client) as (rd,wr,_):
    async with ClientSession(rd,wr) as s:
     await s.initialize(); t=await s.list_tools(); print('Tools:',[i.name for i in t.tools])
     result=await s.call_tool('compare_baseline',{'text':'The service is not good.'}); print(result.structuredContent or [c.text for c in result.content if hasattr(c,'text')]); assert not result.isError
 finally:
  p.terminate()
  try: print(p.communicate(timeout=5)[0].decode()[-2000:])
  except subprocess.TimeoutExpired: p.kill(); p.communicate()
if __name__=='__main__': asyncio.run(main())
