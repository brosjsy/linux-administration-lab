"""Structural checks for lab files. Runtime checks require the respective tools."""
import unittest
from pathlib import Path

import yaml

OPS = Path(__file__).resolve().parents[1] / "lab" / "ops"


def config(name):
    return yaml.safe_load((OPS / name).read_text())


class LabConfigTest(unittest.TestCase):
    def test_loopback_and_health(self):
        services = config("compose.yaml")["services"]
        for svc in services.values():
            for binding in svc["ports"]:
                self.assertTrue(binding.startswith("127.0.0.1::"))
        self.assertIn("/ready", services["status"]["healthcheck"]["test"][-1])
        self.assertTrue(services["status"]["read_only"])
        self.assertIn("USER 10001:10001", (OPS / "Dockerfile").read_text())

    def test_scrape_and_alerts(self):
        prom = config("monitoring/prometheus.yml")
        job, = prom["scrape_configs"]
        self.assertEqual(job["static_configs"][0]["targets"], ["status:8080"])
        rules, = prom["rule_files"]
        alerts = config("monitoring/" + Path(rules).name)["groups"][0]["rules"]
        self.assertEqual({a["alert"] for a in alerts}, {"LabNotReady", "LabUnreachable"})
        for alert in alerts:
            self.assertIn(job["job_name"], alert["expr"])

    def test_service_matches_pods(self):
        deploy, service = yaml.safe_load_all((OPS / "k8s/status.yaml").read_text())
        template = deploy["spec"]["template"]
        labels = template["metadata"]["labels"]
        self.assertEqual(deploy["spec"]["selector"]["matchLabels"], labels)
        self.assertEqual(service["spec"]["selector"], labels)
        app, = template["spec"]["containers"]
        self.assertEqual(service["spec"]["ports"][0]["targetPort"], app["ports"][0]["name"])
        self.assertEqual(app["readinessProbe"]["httpGet"]["path"], "/ready")
        self.assertEqual(app["livenessProbe"]["httpGet"]["path"], "/live")

    def test_guest_unit(self):
        guest = config("cloud-config.yaml")
        role, unit = guest["write_files"]
        self.assertIn(role["path"], unit["content"])
        self.assertEqual(guest["runcmd"][-1][-1], Path(unit["path"]).name)
