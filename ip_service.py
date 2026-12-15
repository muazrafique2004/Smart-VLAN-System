import ipaddress

from services.vlan_service import list_vlans


def get_vlan(db, vlan_id):
    if not str(vlan_id).isdecimal():
        return None
    return db.execute(
        "SELECT vlan_id, network, gateway FROM vlans WHERE vlan_id = ?",
        (int(vlan_id),)).fetchone()


def check_ip_settings(db, vlan, ip_text, mask_text, gateway_text, device_id=None):
    """Return (error, settings). If error is None, the settings are valid."""
    network = ipaddress.IPv4Network(vlan["network"])
    vlan_gateway = ipaddress.IPv4Address(vlan["gateway"])

    try:
        ip = ipaddress.IPv4Address(ip_text.strip())
    except ValueError:
        return "Invalid IP address, for example 192.168.10.11.", None
    if ip not in network:
        return f"IP {ip} is not inside network {network} of VLAN {vlan['vlan_id']}.", None
    if ip in (network.network_address, network.broadcast_address):
        return "The network or broadcast address cannot be assigned to a device.", None
    if ip == vlan_gateway:
        return "This IP is reserved for the router gateway.", None

    mask_text = mask_text.strip() or str(network.netmask)
    try:
        mask = ipaddress.IPv4Network(f"0.0.0.0/{mask_text}").netmask
    except ValueError:
        return "Invalid subnet mask, for example 255.255.255.0.", None
    if mask != network.netmask:
        return f"Subnet mask must be {network.netmask}.", None

    gateway_text = gateway_text.strip() or str(vlan_gateway)
    try:
        gateway = ipaddress.IPv4Address(gateway_text)
    except ValueError:
        return "Invalid gateway, for example 192.168.10.1.", None
    if gateway != vlan_gateway:
        return f"Gateway must be {vlan_gateway}.", None

    owner = db.execute(
        "SELECT d.name FROM ip_configurations i "
        "JOIN devices d ON d.id = i.device_id "
        "WHERE i.ip_address = ? AND d.id IS NOT ?",
        (str(ip), device_id)).fetchone()
    if owner:
        return f"IP {ip} is already assigned to {owner['name']}.", None

    return None, {"ip": str(ip), "mask": str(mask), "gateway": str(gateway)}


def subnet_summary(db):
    used = {}
    for row in db.execute("SELECT x.vlan_id FROM ip_configurations i "
                          "JOIN devices x ON x.id = i.device_id"):
        used[row["vlan_id"]] = used.get(row["vlan_id"], 0) + 1
    summary = []
    for v in list_vlans(db):
        network = ipaddress.IPv4Network(v["network"])
        usable = network.num_addresses - 2
        count = used.get(v["vlan_id"], 0)
        summary.append({
            "vlan_id": v["vlan_id"], "name": v["name"], "network": v["network"],
            "mask": str(network.netmask), "gateway": v["gateway"],
            "usable": usable, "used": count,
            "free": usable - 1 - count,  # 1 address is used by the router gateway
        })
    return summary