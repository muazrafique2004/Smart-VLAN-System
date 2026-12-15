import tempfile
import unittest
from pathlib import Path

from app import create_app


class VlanTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.client = create_app(Path(folder.name) / "t.db").test_client()

    def test_add_and_delete(self):
        data = {"vlan_id": "40", "name": "Library",
                "network": "192.168.40.0/24"}
        self.assertEqual(self.client.post("/vlans", data=data).status_code, 302)
        self.assertIn(b"Library", self.client.get("/vlans").data)
        self.client.post("/vlans/40/delete")
        self.assertNotIn(b"192.168.40.0", self.client.get("/vlans").data)

    def test_rules(self):
        data = {"vlan_id": "10", "name": "Library",
                "network": "192.168.40.0/24"}
        response = self.client.post("/vlans", data=data)
        self.assertIn(b"pehle se maujood", response.data)
        self.client.post("/vlans/10/delete")
        self.assertIn(b"Students", self.client.get("/vlans").data)


if __name__ == "__main__":
    unittest.main()