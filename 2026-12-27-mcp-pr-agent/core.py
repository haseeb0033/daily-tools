"""Unit 3 practice: read-only PR workflow and CI preview."""
from workflow import suggest_template, notification_preview
import re
import httpx

def review_changes(changed_files:list[str])->dict:
    r=suggest_template(changed_files)
    kind=r["template"]
    checks={
        "security":["Review authentication/authorization boundary","Test invalid inputs and denied permissions","Scan for accidental secrets"],
        "model":["Verify held-out dataset and baseline","Check reproducible metrics and failure cases","Review data provenance and limitations"],
        "docs":["Check instructions and links","Verify examples against current code"],
        "standard":["Run regression tests","Review changed interfaces","Document rollback plan"],
    }
    return {**r,"required_checks":checks[kind],"automation":"draft_only"}

def ci_preview(repository:str,run_id:int,conclusion:str)->dict:
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+",repository): raise ValueError("Use owner/repository")
    if type(run_id) is not int or not 1<=run_id<=10**15: raise ValueError("Invalid workflow run id")
    if conclusion not in {"success","failure","cancelled","timed_out","skipped","neutral","action_required","stale","startup_failure"}: raise ValueError("Unsupported conclusion")
    summary={"repository":repository,"run_id":run_id,"conclusion":conclusion,
             "action":"review_success" if conclusion=="success" else "review_failure"}
    return {"source":"caller-supplied fixture (not GitHub verification)","summary":summary,"notification":notification_preview(summary)}

def review_public_pr(owner:str,repo:str,number:int)->dict:
    """Fetch at most 100 file paths for an existing public GitHub PR. Never modifies a repo."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,39}",owner) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",repo) or repo in {".",".."}: raise ValueError("Invalid owner/repository")
    if type(number) is not int or not 1<=number<=10**9: raise ValueError("Invalid pull request number")
    url=f"https://api.github.com/repos/{owner}/{repo}/pulls/{number}/files"
    try:
        with httpx.Client(timeout=8,follow_redirects=False) as c:
            res=c.get(url,params={"per_page":100},headers={"Accept":"application/vnd.github+json","User-Agent":"mcp-pr-review-practice"})
        if res.status_code!=200: return {"status":"unavailable","http_status":res.status_code,"source":url,"limitation":"Public PR missing, API limited, or inaccessible. Do not infer review result."}
        data=res.json()
        if not isinstance(data,list) or not data: return {"status":"no_file_evidence","source":url}
        paths=[x["filename"] for x in data[:100]]
        return {"status":"ok","source":url,"partial":'rel="next"' in res.headers.get("link",""),"review":review_changes(paths),"changed_files":paths}
    except (httpx.HTTPError,ValueError,KeyError,TypeError) as exc:
        return {"status":"unavailable","source":url,"limitation":"Unable to retrieve/validate public file metadata."}
