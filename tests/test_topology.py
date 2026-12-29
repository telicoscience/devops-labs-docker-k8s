import json
import unittest
from unittest.mock import patch

from k8s_lab import catalog, topology
from test_cli import invoke


class ArchitectureTests(unittest.TestCase):
    def test_profiles_cover_the_catalog_offline(self):
        rows = catalog.load()
        self.assertEqual({r["slug"] for r in rows}, set(topology.LAYOUTS))
        with patch("subprocess.Popen", side_effect=AssertionError), \
                patch("socket.socket", side_effect=AssertionError):
            for row in rows:
                with self.subTest(lab=row["id"]):
                    code, stdout, _ = invoke("topology", row["id"], "--json")
                    self.assertEqual(code, 0)
                    spec = json.loads(stdout)
                    self.assertEqual(spec["mode"], "design-only")
                    self.assertTrue(spec["control"] and spec["target"])
                    self.assertEqual(spec["rollback"], row["steps"]["Recovery"])

    def test_compose_is_independent(self):
        spec = topology.describe(catalog.lookup("01"))
        self.assertEqual((spec["profile"], spec["workers"]), ("compose", 0))
        self.assertEqual(spec["extras"], [])

    def test_worker_failure_has_an_independent_watchdog(self):
        spec = topology.describe(catalog.lookup("node"))
        self.assertGreaterEqual(spec["workers"], 2)
        self.assertIn("host resume watchdog", spec["extras"])

    def test_policy_is_explicit(self):
        spec = topology.describe(catalog.lookup("network"))
        self.assertEqual(spec["profile"], "kind-policy")
        self.assertIn("policy-enforcing CNI", spec["extras"])

    def test_unknown_scenario_is_an_error(self):
        self.assertEqual(invoke("topology", "L00")[0], 2)

    def test_dependency_cycle(self):
        rows = catalog.load()
        rows[1]["depends_on"] = [rows[2]["issue"]]
        with self.assertRaisesRegex(ValueError, "cycle"):
            catalog.validate({"schema_version": 1, "scenarios": rows})

    def test_dependency_in_later_sprint(self):
        rows = catalog.load()
        rows[0]["depends_on"] = [rows[-1]["issue"]]
        with self.assertRaisesRegex(ValueError, "later sprint"):
            catalog.validate({"schema_version": 1, "scenarios": rows})
