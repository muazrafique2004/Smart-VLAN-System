import re

from services.ip_service import check_ip_settings, get_vlan
from services.vlan_service import log


def list_devices(db):
    return db.execute("""
        SELECT x.id, x.name, d.name AS department, x.vlan_id,
               i.ip_address, i.subnet_mask, i.gateway
        FROM devices x
        JOIN vlans v ON v.vlan_id = x.vlan_id
        JOIN departments d ON d.id = v.department_id
        LEFT JOIN ip_configurations i ON i.device_id = x.id
        ORDER BY x.vlan_id, x.id
    """).fetchall()


def save_device(db, form, device_id=None):
    """Error ho to message return karta hai, warna None."""
    name = form.get("name", "").strip()
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]{1,29}", name):
        return "Device name 2-30 characters ka ho, letter se shuru ho, spaces na hon."
    if device_id is not None and not db.execute(
            "SELECT 1 FROM devices WHERE id = ?", (device_id,)).fetchone():
        return "Device nahi mila."
    if db.execute("SELECT 1 FROM devices WHERE lower(name) = lower(?) "
                  "AND id IS NOT ?", (name, device_id)).fetchone():
        return "Is naam ka device pehle se maujood hai."

    vlan = get_vlan(db, form.get("vlan_id", ""))
    if vlan is None:
        return "Pehle sahi VLAN chunein."
    error, s = check_ip_settings(
        db, vlan, form.get("ip_address", ""), form.get("subnet_mask", ""),
        form.get("gateway", ""), device_id)
    if error:
        return error

    if device_id is None:
        cursor = db.execute("INSERT INTO devices (name, vlan_id) VALUES (?, ?)",
                            (name, vlan["vlan_id"]))
        device_id = cursor.lastrowid
        log(db, f"Device {name} added to VLAN {vlan['vlan_id']}")
    else:
        db.execute("UPDATE devices SET name = ?, vlan_id = ? WHERE id = ?",
                   (name, vlan["vlan_id"], device_id))
        log(db, f"Device {name} updated")
    db.execute("INSERT OR REPLACE INTO ip_configurations VALUES (?, ?, ?, ?)",
               (device_id, s["ip"], s["mask"], s["gateway"]))
    return None


def delete_device(db, device_id):
    row = db.execute("SELECT name FROM devices WHERE id = ?",
                     (device_id,)).fetchone()
    if row is None:
        return "Device nahi mila."
    db.execute("DELETE FROM devices WHERE id = ?", (device_id,))
    log(db, f"Device {row['name']} deleted")
    return None