import ipaddress
import re


def log(db, message):
    db.execute("INSERT INTO activities (message) VALUES (?)", (message,))


def list_vlans(db):
    return db.execute("""
        SELECT v.vlan_id, d.name, v.network, v.gateway, v.department_id,
               (SELECT COUNT(*) FROM devices x
                WHERE x.vlan_id = v.vlan_id) AS devices
        FROM vlans v JOIN departments d ON d.id = v.department_id
        ORDER BY v.vlan_id
    """).fetchall()


def save_vlan(db, form, old_id=None):
    """Return an error message, or None if the VLAN was saved."""
    name = form.get("name", "").strip()
    number = form.get("vlan_id", "").strip()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 -]{1,29}", name):
        return "Department name must be 2-30 characters and start with a letter."
    if not number.isdecimal() or not 2 <= int(number) <= 1001:
        return "VLAN ID must be between 2 and 1001."
    try:
        network = ipaddress.IPv4Network(form.get("network", "").strip())
    except ValueError:
        return "Enter a valid network, for example 192.168.40.0/24."
    if not 16 <= network.prefixlen <= 30:
        return "Prefix length must be between /16 and /30."

    vlan_id = int(number)
    current = None
    for row in list_vlans(db):
        if row["vlan_id"] == old_id:
            current = row
            continue
        if row["vlan_id"] == vlan_id:
            return "This VLAN ID already exists."
        if row["name"].lower() == name.lower():
            return "This department already exists."
        if network.overlaps(ipaddress.IPv4Network(row["network"])):
            return f"Network overlaps with VLAN {row['vlan_id']}."

    gateway = str(network.network_address + 1)
    if old_id is None:
        cursor = db.execute("INSERT INTO departments (name) VALUES (?)", (name,))
        db.execute("INSERT INTO vlans VALUES (?, ?, ?, ?)",
                   (vlan_id, cursor.lastrowid, str(network), gateway))
        log(db, f"{name} VLAN {vlan_id} added")
        return None

    if current is None:
        return "VLAN not found."
    changed = vlan_id != old_id or str(network) != current["network"]
    if current["devices"] and changed:
        return "This VLAN has devices; only the department name can be changed."
    db.execute("UPDATE departments SET name = ? WHERE id = ?",
               (name, current["department_id"]))
    if changed:
        db.execute("UPDATE vlans SET vlan_id = ?, network = ?, gateway = ? "
                   "WHERE vlan_id = ?",
                   (vlan_id, str(network), gateway, old_id))
    log(db, f"VLAN {vlan_id} updated")
    return None


def delete_vlan(db, vlan_id):
    for row in list_vlans(db):
        if row["vlan_id"] == vlan_id:
            if row["devices"]:
                return "Remove the devices from this VLAN first."
            db.execute("DELETE FROM vlans WHERE vlan_id = ?", (vlan_id,))
            db.execute("DELETE FROM departments WHERE id = ?",
                       (row["department_id"],))
            log(db, f"VLAN {vlan_id} deleted")
            return None
    return "VLAN not found."