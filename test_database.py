import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from database.db import get_connection, init_db


class DatabaseTests(unittest.TestCase):
    def test_sample_data_and_rules(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            init_db(path)
            init_db(path)  # dobara chalane se duplicate na ho
            with closing(get_connection(path)) as db:
                count = db.execute("SELECT COUNT(*) FROM devices").fetchone()[0]
                self.assertEqual(count, 6)
                with self.assertRaises(sqlite3.IntegrityError):
                    db.execute("INSERT INTO devices (name, vlan_id) "
                               "VALUES ('Wrong-PC', 99)")


if __name__ == "__main__":
    unittest.main()