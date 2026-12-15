import sqlite3
import sys
from importlib.metadata import version

print("Python:", sys.version.split()[0])
print("Virtual environment active:", sys.prefix != sys.base_prefix)
print("Flask:", version("flask"))
print("SQLite:", sqlite3.sqlite_version)
print("Setup check complete")