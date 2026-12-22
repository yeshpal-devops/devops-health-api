import io,json,os,unittest
from pathlib import Path
from unittest.mock import patch
from rag.assistant import answer
from cloud_secops.analyze import analyze,correlate
from agent_gateway.gateway import Gateway,Identity
from shared.draft import draft
ROOT=Path(__file__).resolve().parents[1]
EVENTS=json.loads((ROOT/"cloud_secops/sample-events.json").read_text())
class RagTest(unittest.TestCase):
    def test_retrieval(self):
        r=answer("failed release rollback procedure")
        self.assertEqual(r["citations"][0]["id"],"KB-001")
        self.assertNotIn("unverified_draft",r)
    def test_abstain(self):self.assertEqual(answer("cooking pasta recipe")["status"],"abstain")
    def test_adapter_mock(self):
        fake=io.BytesIO(json.dumps({"output":[{"type":"message","content":[{"type":"output_text","text":"Synthetic KB-001 draft"}]}]}).encode())
        with patch.dict(os.environ,{"OPENAI_API_KEY":"test-fixture-not-a-key","OPENAI_MODEL":"test-model"}),patch("urllib.request.urlopen",return_value=fake) as request:
            r=answer("failed release rollback",True);self.assertIn("KB-001",r["unverified_draft"])
            body=json.loads(request.call_args.args[0].data);self.assertFalse(body["store"]);self.assertNotIn("tools",body)
class SecOpsTest(unittest.TestCase):
    def test_case(self):
        r=analyze(EVENTS)
        self.assertEqual(r["case_count"],1)
        self.assertEqual(r["cases"][0]["priority"],"high-review")
        self.assertTrue(r["cases"][0]["requires_human_review"])
        self.assertNotIn("E-006",r["cases"][0]["evidence_ids"])
    def test_no_case(self):self.assertEqual(correlate(EVENTS[:2])["case_count"],0)
    def test_duplicate(self):
        with self.assertRaises(ValueError):correlate(EVENTS+[EVENTS[0]])
class GatewayTest(unittest.TestCase):
    def test_tenant_scope(self):
        g=Gateway();a=Identity("tenant-a","p","reader");b=Identity("tenant-b","p","reader")
        self.assertEqual(g.call(a,"service_status",{})["data"],"ok")
        self.assertEqual(g.call(b,"service_status",{})["data"],"degraded")
        self.assertEqual(g.call(a,"service_status",{"tenant":"tenant-b"})["decision"],"denied")
    def test_review_and_allowlist(self):
        g=Gateway();i=Identity("tenant-a","p","operator")
        self.assertEqual(g.call(i,"shell",{})["decision"],"denied")
        self.assertFalse(g.call(i,"propose_change",{"summary":"demo"})["executed"])
        self.assertEqual(g.call(Identity("tenant-a","r","reader"),"propose_change",{"summary":"demo"})["decision"],"denied")
    def test_rate_limit(self):
        t=[100];g=Gateway(limit=1,clock=lambda:t[0]);i=Identity("tenant-a","p","reader")
        self.assertEqual(g.call(i,"get_runbook",{})["decision"],"allowed")
        self.assertEqual(g.call(i,"get_runbook",{})["decision"],"rate_limited")
        t[0]+=61
        self.assertEqual(g.call(i,"get_runbook",{})["decision"],"allowed")
if __name__=="__main__":unittest.main()
