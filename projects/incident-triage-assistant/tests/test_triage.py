import io
import json
import os
import tempfile
import threading
import unittest
import urllib.request
import urllib.error
from pathlib import Path
from unittest.mock import patch
from app import make_server
from triage import Audit, external_draft, triage

class TriageTests(unittest.TestCase):
    def test_retrieval_cases(self):
        cases=[("AKS CrashLoopBackOff", "RUN-AKS-01"), ("Application Gateway 502 unhealthy backend", "RUN-WAF-01"),
               ("private endpoint DNS failure", "RUN-DNS-01"), ("terraform plan security scan failed", "RUN-CI-01"),
               ("PostgreSQL database connection timeout", "RUN-DB-01")]
        for query, expected in cases:
            with self.subTest(query=query):
                result=triage(query)
                self.assertEqual(result["evidence"][0]["id"], expected)
                self.assertTrue(all(x["source"] in {e["id"] for e in result["evidence"]} for x in result["steps"]))

    def test_unknown(self):
        result=triage("something mysterious happened")
        self.assertEqual(result["classification"], "needs_review")
        self.assertEqual(result["evidence"], [])

    def test_review_once(self):
        with tempfile.TemporaryDirectory() as folder:
            audit=Audit(Path(folder)/"test.db")
            rid=audit.record("AKS CrashLoopBackOff",triage("AKS CrashLoopBackOff"))
            self.assertEqual(audit.review(rid,"accepted")["decision"],"accepted")
            with self.assertRaises(ValueError): audit.review(rid,"rejected")
            with self.assertRaises(KeyError): audit.review("unknown","accepted")
            with self.assertRaises(ValueError): audit.review(rid,"execute")

    def test_mocked_external_adapter(self):
        fake=io.BytesIO(json.dumps({"output":[{"type":"message","content":[{"type":"output_text","text":"Review RUN-AKS-01."}]}]}).encode())
        with patch.dict(os.environ,{"OPENAI_API_KEY":"synthetic-not-a-key","OPENAI_MODEL":"test-model"}):
            with patch("urllib.request.urlopen",return_value=fake) as call:
                self.assertIn("RUN-AKS-01",external_draft("AKS CrashLoopBackOff",triage("AKS CrashLoopBackOff")))
                body=json.loads(call.call_args.args[0].data)
                self.assertFalse(body["store"])
                self.assertNotIn("tools",body)

class ApiTests(unittest.TestCase):
    def test_end_to_end_local(self):
        with tempfile.TemporaryDirectory() as folder:
            server=make_server(0,Path(folder)/"test.db")
            thread=threading.Thread(target=server.serve_forever,daemon=True)
            thread.start()
            url=f"http://127.0.0.1:{server.server_port}"
            def post(path,body):
                request=urllib.request.Request(url+path,json.dumps(body).encode(),{"Content-Type":"application/json"},method="POST")
                with urllib.request.urlopen(request,timeout=5) as res:
                    return json.load(res)
            try:
                with urllib.request.urlopen(url+"/health",timeout=5) as res:
                    self.assertFalse(json.load(res)["llm_enabled"])
                with urllib.request.urlopen(url,timeout=5) as res:
                    self.assertIn(b"Incident triage",res.read())
                x=post("/api/triage",{"description":"Application Gateway 502 unhealthy backend"})
                self.assertEqual(x["evidence"][0]["id"],"RUN-WAF-01")
                self.assertEqual(post("/api/review",{"id":x["id"],"decision":"accepted"})["decision"],"accepted")
                with self.assertRaises(urllib.error.HTTPError) as duplicate:
                    post("/api/review",{"id":x["id"],"decision":"rejected"})
                self.assertEqual(duplicate.exception.code,400)
                with self.assertRaises(urllib.error.HTTPError) as invalid:
                    post("/api/triage",{"description":"x"})
                self.assertEqual(invalid.exception.code,400)
                with self.assertRaises(urllib.error.HTTPError) as disabled:
                    post("/api/triage",{"description":"Application Gateway 502","use_llm":True})
                self.assertEqual(disabled.exception.code,400)
            finally:
                server.shutdown(); server.server_close(); thread.join()

if __name__ == "__main__":
    unittest.main()
