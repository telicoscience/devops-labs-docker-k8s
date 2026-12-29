import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from k8s_lab import catalog
from k8s_lab.cli import main


def invoke(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(args)
    return code, out.getvalue(), err.getvalue()


class CatalogTests(unittest.TestCase):
    def test_list(self):
        code, out, _ = invoke("scenarios", "list", "--json")
        self.assertEqual(code, 0)
        rows = json.loads(out)
        self.assertEqual(len(rows), 15)
        self.assertEqual(sum(row["status"] == "manual" for row in rows), 1)

    def test_all_plans_are_offline(self):
        with patch("subprocess.Popen", side_effect=AssertionError), \
                patch("socket.socket", side_effect=AssertionError):
            for row in catalog.load():
                code, out, _ = invoke("plan", row["slug"], "--json")
                self.assertEqual(code, 0)
                self.assertEqual(json.loads(out), row)
                self.assertEqual(len(row["steps"]), 10)

    def test_aliases(self):
        for key in ("02", "L02", "l02", "crashloop"):
            self.assertEqual(catalog.lookup(key)["issue"], 20)

    def test_unknown_id(self):
        code, out, err = invoke("plan", "L99", "--json")
        self.assertEqual((code, out), (2, ""))
        self.assertIn("unknown", json.loads(err)["error"])

    def test_duplicates(self):
        for field in ("slug", "issue", "id"):
            rows = catalog.load()
            rows[0][field] = rows[1][field]
            with self.assertRaises(ValueError):
                catalog.validate({"schema_version": 1, "scenarios": rows})

    def test_missing_steps(self):
        rows = catalog.load()
        del rows[0]["steps"]["Recovery"]
        with self.assertRaises(ValueError):
            catalog.validate({"schema_version": 1, "scenarios": rows})

    def test_doctor(self):
        with patch("shutil.which", return_value=None):
            self.assertEqual(invoke("doctor")[0], 1)
        with patch("shutil.which", return_value="/bin/fake"):
            self.assertEqual(invoke("doctor", "--profile", "compose")[0], 0)

    def test_no_mutations(self):
        for command in ("inject", "destroy", "deploy", "recover", "run"):
            with self.assertRaises(SystemExit) as exc:
                invoke(command)
            self.assertEqual(exc.exception.code, 2)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        src = Path(__file__).parent / "fixtures" / "http-synthetic.json"
        self.data = json.loads(src.read_text())

    def verify(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.json"
            path.write_text(json.dumps(self.data))
            return invoke("verify", "L01", "--input", str(path), "--json")[0]

    def test_synthetic_recovery(self):
        self.assertEqual(self.verify(), 0)

    def test_http_error_with_successful_curl(self):
        for http in (404, 500, 302, 0):
            self.data["recovery"][1]["http"] = http
            self.assertEqual(self.verify(), 1)

    def test_missing_outage(self):
        self.data["fault"] = self.data["baseline"]
        self.assertEqual(self.verify(), 1)

    def test_no_false_positive_from_bad_cli_flags(self):
        self.data["fault"][0]["curl_exit"] = 2
        self.assertEqual(self.verify(), 1)

    def test_insufficient_samples(self):
        self.data["baseline"].pop()
        self.assertEqual(self.verify(), 2)

    def test_invalid_sample(self):
        self.data["baseline"][0]["curl_exit"] = False
        self.assertEqual(self.verify(), 2)
