from pathlib import Path
import re

CHANGES = {
    "services/vlan_service.py": [
        ("Error ho to message return karta hai, warna None.",
         "Return an error message, or None if the VLAN was saved."),
        ("Department name 2-30 characters ka ho aur letter se shuru ho.",
         "Department name must be 2-30 characters and start with a letter."),
        ("VLAN ID 2 se 1001 tak honi chahiye.",
         "VLAN ID must be between 2 and 1001."),
        ("Network sahi likhein, jaise 192.168.40.0/24.",
         "Enter a valid network, for example 192.168.40.0/24."),
        ("Prefix /16 se /30 tak hona chahiye.",
         "Prefix length must be between /16 and /30."),
        ("Yeh VLAN ID pehle se maujood hai.", "This VLAN ID already exists."),
        ("Yeh department pehle se maujood hai.", "This department already exists."),
        ("Network VLAN {row['vlan_id']} se overlap karta hai.",
         "Network overlaps with VLAN {row['vlan_id']}."),
        ("VLAN nahi mila.", "VLAN not found."),
        ("Is VLAN mein devices hain, sirf department name badal sakte hain.",
         "This VLAN has devices; only the department name can be changed."),
        ("Pehle is VLAN ki devices hatayein.",
         "Remove the devices from this VLAN first."),
    ],
    "services/ip_service.py": [
        ("Error None ho to settings sahi hain.",
         "If error is None, the settings are valid."),
        ("IP address sahi nahi hai, jaise 192.168.10.11.",
         "Invalid IP address, for example 192.168.10.11."),
        ("IP {ip} VLAN {vlan['vlan_id']} ke network {network} mein nahi hai.",
         "IP {ip} is not inside network {network} of VLAN {vlan['vlan_id']}."),
        ("Network ya broadcast address device ko nahi de sakte.",
         "The network or broadcast address cannot be assigned to a device."),
        ("Yeh IP router gateway ke liye reserved hai.",
         "This IP is reserved for the router gateway."),
        ("Subnet mask sahi nahi hai, jaise 255.255.255.0.",
         "Invalid subnet mask, for example 255.255.255.0."),
        ("Subnet mask {network.netmask} honi chahiye.",
         "Subnet mask must be {network.netmask}."),
        ("Gateway sahi nahi hai, jaise 192.168.10.1.",
         "Invalid gateway, for example 192.168.10.1."),
        ("Gateway {vlan_gateway} honi chahiye.",
         "Gateway must be {vlan_gateway}."),
        ("IP {ip} pehle se {owner['name']} ko di gayi hai.",
         "IP {ip} is already assigned to {owner['name']}."),
        ("# 1 address router gateway ka", "# 1 address is used by the router gateway"),
    ],
    "services/device_service.py": [
        ("Error ho to message return karta hai, warna None.",
         "Return an error message, or None if the device was saved."),
        ("Device name 2-30 characters ka ho, letter se shuru ho, spaces na hon.",
         "Device name must be 2-30 characters, start with a letter and have no spaces."),
        ("Device nahi mila.", "Device not found."),
        ("Is naam ka device pehle se maujood hai.",
         "A device with this name already exists."),
        ("Pehle sahi VLAN chunein.", "Please select a valid VLAN."),
    ],
    "routes/pages.py": [
        ("VLAN save ho gaya.", "VLAN saved."),
        ("VLAN delete ho gaya.", "VLAN deleted."),
        ("Device save ho gaya.", "Device saved."),
        ("Device delete ho gaya.", "Device deleted."),
        ("Pehle sahi VLAN chunein.", "Please select a valid VLAN."),
        ("IP settings sahi hain aur IP free hai.",
         "IP settings are valid and the IP is free."),
        ("  # kaam poora ho to save", ""),
    ],
    "database/db.py": [
        ("# relationships lagu karna", "# enforce table relationships"),
    ],
    "app.py": [
        ("# pehli dafa tables aur sample data banata hai",
         "# creates the tables and sample data on first run"),
    ],
    "templates/dashboard.html": [
        ("Database ka data. Yeh live network monitoring nahi hai.",
         "Data from the database. This is not live network monitoring."),
    ],
    "templates/page.html": [
        ("Yeh page agle phases mein banega.", "This page is under development."),
    ],
    "templates/vlans.html": [
        ("VLAN delete karein?", "Delete this VLAN?"),
    ],
    "templates/devices.html": [
        ("Device delete karein?", "Delete this device?"),
        ("khali = auto", "blank = auto"),
    ],
    "templates/ip.html": [
        ("Yeh sirf check karta hai, kuch save nahi karta.",
         "This only checks the settings. Nothing is saved."),
        ("khali = auto", "blank = auto"),
    ],
    "static/css/style.css": [
        ("VLAN stats switch ports jaisi: har box ek device",
         "VLAN statistics drawn like switch ports: each box is one device"),
    ],
    "tests/test_database.py": [
        ("dobara chalane se duplicate na ho",
         "running it twice must not create duplicates"),
    ],
    "tests/test_vlans.py": [
        ('b"pehle se maujood"', 'b"already exists"'),
    ],
    "tests/test_devices.py": [
        ('b"pehle se"', 'b"already assigned"'),
        ('b"mein nahi hai"', 'b"is not inside network"'),
        ('b"Subnet mask 255.255.255.0 honi chahiye"',
         'b"Subnet mask must be 255.255.255.0"'),
        ('b"aur IP free hai"', 'b"the IP is free"'),
        ('b"IP free hai".replace(b"IP free", b"aur IP free")',
         'b"the IP is free"'),
    ],
}

for name, pairs in CHANGES.items():
    path = Path(name)
    if not path.exists():
        print(f"MISSING FILE: {name}")
        continue
    text = path.read_text(encoding="utf-8")
    total = 0
    for old, new in pairs:
        total += text.count(old)
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")
    print(f"{name}: {total} change(s)")

# Bachi hui Roman Urdu dhoondhna
words = re.compile(
    r"\b(hai|hain|nahi|karein|karta|gaya|pehle|sahi|chunein|mein|chahiye|"
    r"jaise|khali|maujood|shuru|yeh|aur|dobara|banata|badal|hatayein|honi|"
    r"liye|lagu|karna|kaam)\b", re.IGNORECASE)
found = False
for path in Path(".").rglob("*"):
    skip = {"venv", "__pycache__"}
    if (path.suffix not in {".py", ".html", ".css", ".js"}
            or skip & set(path.parts) or path.name == "make_english.py"):
        continue
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    for number, line in enumerate(lines, start=1):
        if words.search(line):
            found = True
            print(f"LEFTOVER {path}:{number}: {line.strip()}")
print("\nNo Roman Urdu left." if not found else "\nFix the LEFTOVER lines above.")