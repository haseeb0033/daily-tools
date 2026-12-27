"""Unit 3: safe local workflow. No live PR writes, Slack posts or external webhook."""
import hashlib, hmac, json, re, sqlite3
from pathlib import PurePosixPath

POLICY = {
 "security": "Security or authentication change: secrets scan, permissions review, negative tests.",
 "model": "Model/data change: holdout metrics, data provenance, bias and regression checks.",
 "docs": "Documentation-only: examples, links, spelling.",
 "standard": "Standard change: code review, tests, rollback plan."
}
def suggest_template(paths: list[str]) -> dict:
    if not 1<=len(paths)<=100: raise ValueError("Provide 1–100 changed file paths.")
    normalized=[]
    for s in paths:
        if not isinstance(s,str) or len(s)>240 or s.startswith("/") or "\\" in s or ".." in PurePosixPath(s).parts or not s.strip():
            raise ValueError("Use relative repository paths only.")
        normalized.append(s.lower())
    if any(any(x in p for x in ("auth","security","secret","credential","permission")) for p in normalized): kind="security"
    elif any(p.startswith(("models/","data/","training/","evaluation/")) or p.endswith((".ipynb",".onnx")) for p in normalized): kind="model"
    elif all(p.endswith((".md",".rst")) or p.startswith("docs/") for p in normalized): kind="docs"
    else: kind="standard"
    return {"template":kind,"policy":POLICY[kind],"changed_file_count":len(paths)}

def verify_signature(body:bytes, header:str, secret:str)->bool:
    if not secret or not isinstance(header,str): return False
    expected="sha256="+hmac.new(secret.encode(),body,hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected,header)
class EventStore:
    def __init__(self,path:str):
        self.path=path
        with sqlite3.connect(path) as db: db.execute("CREATE TABLE IF NOT EXISTS events (delivery TEXT PRIMARY KEY, summary TEXT NOT NULL)")
    def ingest(self,body:bytes,signature:str,secret:str,event:str,delivery:str)->dict:
        if len(body)>65536: raise ValueError("Payload too large.")
        if not verify_signature(body,signature,secret): raise PermissionError("Invalid signature.")
        if event!="workflow_run" or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",delivery): raise ValueError("Unsupported event or invalid delivery id.")
        obj=json.loads(body)
        if obj.get("action")!="completed": raise ValueError("Only completed workflow events.")
        run=obj["workflow_run"]
        repo=obj["repository"]["full_name"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repo): raise ValueError("Invalid repository.")
        conclusion=run["conclusion"]
        if conclusion not in {"success","failure","cancelled","timed_out","skipped","neutral","action_required","stale","startup_failure"}: raise ValueError("Unsupported completion status.")
        run_id=run["id"]
        if type(run_id) is not int or run_id<=0: raise ValueError("Invalid run ID.")
        summary={"repository":repo,"run_id":run_id,"conclusion":conclusion,
                 "action":"review_failure" if conclusion!="success" else "review_success",
                 "notification":"preview_only"}
        with sqlite3.connect(self.path) as db:
            cursor=db.execute("INSERT OR IGNORE INTO events VALUES (?,?)",(delivery,json.dumps(summary)))
            if not cursor.rowcount: return {"status":"duplicate","delivery":delivery}
        return {"status":"accepted",**summary}
    def get(self,delivery:str)->dict:
        with sqlite3.connect(self.path) as db:
            row=db.execute("SELECT summary FROM events WHERE delivery=?",(delivery,)).fetchone()
        return json.loads(row[0]) if row else {"status":"not_found"}

def notification_preview(summary:dict)->dict:
    if "repository" not in summary: raise ValueError("No accepted workflow result.")
    return {"text":f"CI {summary['conclusion'].upper()}: {summary['repository']} run #{summary['run_id']} — {summary['action']}.",
            "dry_run":True,"sent":False}
