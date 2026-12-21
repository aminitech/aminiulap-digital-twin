"""Run: python -m unittest discover -s .github/scripts"""
import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
import ai_security_review as r
import semgrep_gate as g


def resp(obj):
    return {"output": {"message": {"content": [{"text": "x " + json.dumps(obj) + " y"}]}}}


class Review(unittest.TestCase):
    def test_parse_and_gate(self):
        f = r.parse_findings(resp({"findings": [{"severity": "High"}, {"severity": "low"}]}))
        self.assertEqual(len(r.blocking(f)), 1)

    def test_no_findings_passes(self):
        self.assertEqual(r.blocking(r.parse_findings(resp({"findings": []}))), [])

    def test_garbage_raises(self):
        with self.assertRaises(Exception):
            r.parse_findings({"output": {"message": {"content": [{"text": "no json"}]}}})

    def test_missing_secret_fails_closed(self):
        os.environ.pop("AWS_BEARER_TOKEN_BEDROCK", None)
        self.assertEqual(r.main(), 1)


class Gate(unittest.TestCase):
    def test_missing_sarif_fails(self):
        self.assertEqual(g.main("/nonexistent.sarif"), 1)

    def test_error_level_fails(self):
        s = {"runs": [{"results": [{"level": "error", "ruleId": "a", "locations": []}]}]}
        self.assertEqual(len(g.blocking(s)), 1)

    def test_warning_passes(self):
        s = {"runs": [{"results": [{"level": "warning", "ruleId": "a"}]}]}
        self.assertEqual(g.blocking(s), [])


if __name__ == "__main__":
    unittest.main()
