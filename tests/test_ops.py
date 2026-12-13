"""Run from the repository root with python3 -m unittest discover -s tests -v."""
import http.client
import tempfile
import threading
import unittest
from pathlib import Path

from lab.ops.service import make_server


class ServiceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.marker = Path(tmp.name) / "drain"
        self.server = make_server(("127.0.0.1", 0), self.marker)
        thread = threading.Thread(target=self.server.serve_forever, args=(0.02,))
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def get(self, path, status=200):
        client = http.client.HTTPConnection(*self.server.server_address, timeout=3)
        try:
            client.request("GET", path)
            response = client.getresponse()
            self.assertEqual(response.status, status)
            body = response.read()
            self.assertEqual(len(body), int(response.getheader("Content-Length")))
            return body.decode()
        finally:
            client.close()

    def test_normal(self):
        self.assertEqual(self.get("/"), "linux-ops\n")
        self.assertEqual(self.get("/live"), "alive\n")
        self.assertEqual(self.get("/ready"), "ready\n")

    def test_drain_and_restore(self):
        self.marker.touch()
        self.assertEqual(self.get("/ready", 503), "draining\n")
        self.assertEqual(self.get("/live"), "alive\n")
        self.assertIn("lab_ready 0\n", self.get("/metrics"))
        self.marker.unlink()
        self.assertEqual(self.get("/ready"), "ready\n")
        self.assertIn("lab_ready 1\n", self.get("/metrics"))

    def test_no_file_serving(self):
        self.assertEqual(self.get("/service.py", 404), "unknown route\n")


if __name__ == "__main__":
    unittest.main()
