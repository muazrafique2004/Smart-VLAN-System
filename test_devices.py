import tempfile
import unittest
from pathlib import Path

from app import create_app


class DeviceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.client = create_app(Path(folder.name) / "t.db").test_client()

    def add(self, name, vlan, ip, mask=""):
        return self.client.post("/devices", data={
            "name": name, "vlan_id": vlan, "ip_address": ip,
            "subnet_mask": mask, "gateway": ""})

    def test_add_and_delete(self):
        self.assertEqual(self.add("Students-PC3", "10", "192.168.10.30").status_code, 302)
        self.assertIn(b"Students-PC3", self.client.get("/devices").data)
        self.client.post("/devices/7/delete")
        self.assertNotIn(b"Students-PC3", self.client.get("/devices").data)

    def test_ip_rules(self):
        self.assertIn(b"pehle se", self.add("New-PC", "10", "192.168.10.11").data)
        self.assertIn(b"mein nahi hai", self.add("New-PC", "10", "192.168.20.50").data)
        self.assertIn(b"reserved", self.add("New-PC", "10", "192.168.10.1").data)
        self.assertIn(b"Subnet mask 255.255.255.0 honi chahiye",
                      self.add("New-PC", "10", "192.168.10.50", "255.255.0.0").data)

    def test_ip_checker(self):
        data = {"vlan_id": "10", "ip_address": "192.168.10.50"}
        self.assertIn(b"IP free hai".replace(b"IP free", b"aur IP free"),
                      self.client.post("/ip", data=data).data)


if __name__ == "__main__":
    unittest.main()