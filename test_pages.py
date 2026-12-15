import unittest

from app import create_app


class PageTests(unittest.TestCase):
    def test_all_pages_open(self):
        client = create_app().test_client()
        urls = ["/", "/vlans", "/devices", "/ip", "/topology",
                "/connectivity", "/reports", "/settings"]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(client.get(url).status_code, 200)


if __name__ == "__main__":
    unittest.main()