import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).parent / "smart_vlan.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS vlans (
    vlan_id INTEGER PRIMARY KEY CHECK (vlan_id BETWEEN 2 AND 1001),
    department_id INTEGER NOT NULL UNIQUE REFERENCES departments(id),
    network TEXT NOT NULL UNIQUE,
    gateway TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    vlan_id INTEGER NOT NULL REFERENCES vlans(vlan_id)
);
CREATE TABLE IF NOT EXISTS ip_configurations (
    device_id INTEGER PRIMARY KEY REFERENCES devices(id) ON DELETE CASCADE,
    ip_address TEXT NOT NULL UNIQUE,
    subnet_mask TEXT NOT NULL,
    gateway TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS connectivity_tests (
    id INTEGER PRIMARY KEY,
    source_id INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    destination_id INTEGER NOT NULL REFERENCES devices(id) ON DELETE CASCADE,
    success INTEGER NOT NULL CHECK (success IN (0, 1)),
    message TEXT NOT NULL,
    tested_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS activities (
    id INTEGER PRIMARY KEY,
    message TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection(path=DB_PATH):
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")  # enforce table relationships
    return connection


def init_db(path=DB_PATH):
    with closing(get_connection(path)) as db:
        db.executescript(SCHEMA)
        if db.execute("SELECT COUNT(*) FROM departments").fetchone()[0] == 0:
            add_sample_data(db)
            db.commit()


def add_sample_data(db):
    departments = [("Students", 10), ("Faculty", 20), ("Administration", 30)]
    for number, (name, vlan) in enumerate(departments, start=1):
        prefix = f"192.168.{vlan}"
        db.execute("INSERT INTO departments VALUES (?, ?)", (number, name))
        db.execute("INSERT INTO vlans VALUES (?, ?, ?, ?)",
                   (vlan, number, f"{prefix}.0/24", f"{prefix}.1"))
        for pc in (1, 2):
            cursor = db.execute(
                "INSERT INTO devices (name, vlan_id) VALUES (?, ?)",
                (f"{name}-PC{pc}", vlan))
            db.execute("INSERT INTO ip_configurations VALUES (?, ?, ?, ?)",
                       (cursor.lastrowid, f"{prefix}.{10 + pc}",
                        "255.255.255.0", f"{prefix}.1"))
        db.execute("INSERT INTO activities (message) VALUES (?)",
                   (f"{name} VLAN {vlan} added",))