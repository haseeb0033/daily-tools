import unittest,hashlib,hmac,json,tempfile,os
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from workflow import suggest_template, EventStore,notification_preview
from webhook import app
from core import review_changes,ci_preview,review_public_pr
class TestPR(unittest.TestCase):
 def test_model(self):self.assertEqual(review_changes(["models/train.py"])["template"],"model")
 def test_security_priority(self):self.assertEqual(review_changes(["models/train.py","auth/login.py"])["template"],"security")
 def test_docs(self):self.assertEqual(review_changes(["docs/a.md"])["template"],"docs")
 def test_standard(self):self.assertEqual(review_changes(["main.py"])["template"],"standard")
 def test_invalid_path(self):
  for p in ["../secrets","/etc/passwd","C:\\x"]:
   with self.assertRaises(ValueError): review_changes([p])
 def test_preview_is_not_sent(self):
  x=ci_preview("demo/model",1,"failure")
  self.assertTrue(x["notification"]["dry_run"]);self.assertFalse(x["notification"]["sent"])
 def test_invalid_pipeline(self):
  with self.assertRaises(ValueError):ci_preview("invalid!repo",1,"success")
 def test_bad_github_input(self):
  with self.assertRaises(ValueError):review_public_pr("../owner","repo",1)
 def test_public_fetch_mock(self):
  import httpx
  with patch("core.httpx.Client") as c:
   c.return_value.__enter__.return_value.get.return_value=httpx.Response(200,json=[{"filename":"models/train.py"}])
   self.assertEqual(review_public_pr("demo","repo",1)["review"]["template"],"model")
class TestWebhook(unittest.TestCase):
 def test_signed_replay_and_forgery(self):
  with tempfile.TemporaryDirectory() as d:
   db=str(Path(d)/"events.sqlite")
   with patch.dict(os.environ,{"MCP_WEBHOOK_SECRET":"synthetic-secret","MCP_EVENT_DB":db}):
    c=TestClient(app)
    body=json.dumps({"action":"completed","repository":{"full_name":"demo/model"},"workflow_run":{"id":1,"conclusion":"failure"}}).encode()
    sig="sha256="+hmac.new(b"synthetic-secret",body,hashlib.sha256).hexdigest()
    h={"X-Hub-Signature-256":sig,"X-GitHub-Event":"workflow_run","X-GitHub-Delivery":"demo-1"}
    self.assertEqual(c.post("/github",content=body,headers=h).json()["status"],"accepted")
    self.assertEqual(c.post("/github",content=body,headers=h).json()["status"],"duplicate")
    h["X-Hub-Signature-256"]="invalid";self.assertEqual(c.post("/github",content=body,headers=h).status_code,401)
    self.assertEqual(EventStore(db).get("demo-1")["conclusion"],"failure")
