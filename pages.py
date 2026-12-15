from contextlib import closing

from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, url_for)

from database.db import get_connection
from services.device_service import delete_device, list_devices, save_device
from services.ip_service import check_ip_settings, get_vlan, subnet_summary
from services.vlan_service import delete_vlan, list_vlans, save_vlan

pages = Blueprint("pages", __name__)


def open_db():
    return closing(get_connection(current_app.config["DB_PATH"]))


def show_page(title):
    return render_template("page.html", title=title)


@pages.route("/")
def dashboard():
    with open_db() as db:
        rows = list_vlans(db)
        vlans = [{"id": r["vlan_id"], "name": r["name"],
                  "devices": r["devices"]} for r in rows]
        activities = [r["message"] for r in db.execute(
            "SELECT message FROM activities ORDER BY id DESC LIMIT 5")]
    return render_template(
        "dashboard.html", title="Dashboard", vlans=vlans,
        activities=activities, department_count=len(vlans),
        total_devices=sum(v["devices"] for v in vlans))


@pages.route("/vlans", methods=["GET", "POST"])
def vlans():
    edit_id = request.args.get("edit", type=int)
    form = {}
    with open_db() as db:
        if request.method == "POST":
            with db:
                error = save_vlan(db, request.form, edit_id)
            if error is None:
                flash("VLAN saved.", "success")
                return redirect(url_for("pages.vlans"))
            flash(error, "error")
            form = request.form
        rows = list_vlans(db)
    if request.method == "GET" and edit_id is not None:
        form = next((r for r in rows if r["vlan_id"] == edit_id), {})
    return render_template("vlans.html", title="VLAN Management",
                           vlans=rows, form=form, edit_id=edit_id)


@pages.route("/vlans/<int:vlan_id>/delete", methods=["POST"])
def remove_vlan(vlan_id):
    with open_db() as db, db:
        error = delete_vlan(db, vlan_id)
    flash(error or "VLAN deleted.", "error" if error else "success")
    return redirect(url_for("pages.vlans"))


@pages.route("/devices", methods=["GET", "POST"])
def devices():
    edit_id = request.args.get("edit", type=int)
    form = {}
    with open_db() as db:
        if request.method == "POST":
            with db:
                error = save_device(db, request.form, edit_id)
            if error is None:
                flash("Device saved.", "success")
                return redirect(url_for("pages.devices"))
            flash(error, "error")
            form = request.form
        rows = list_devices(db)
        vlan_rows = list_vlans(db)
    if request.method == "GET" and edit_id is not None:
        form = next((r for r in rows if r["id"] == edit_id), {})
    return render_template("devices.html", title="Device Management",
                           devices=rows, vlans=vlan_rows, form=form,
                           edit_id=edit_id)


@pages.route("/devices/<int:device_id>/delete", methods=["POST"])
def remove_device(device_id):
    with open_db() as db, db:
        error = delete_device(db, device_id)
    flash(error or "Device deleted.", "error" if error else "success")
    return redirect(url_for("pages.devices"))


@pages.route("/ip", methods=["GET", "POST"])
def ip_management():
    result = None
    with open_db() as db:
        if request.method == "POST":
            vlan = get_vlan(db, request.form.get("vlan_id", ""))
            if vlan is None:
                result = (False, "Please select a valid VLAN.")
            else:
                error, _ = check_ip_settings(
                    db, vlan, request.form.get("ip_address", ""),
                    request.form.get("subnet_mask", ""),
                    request.form.get("gateway", ""))
                result = (error is None,
                          error or "IP settings are valid and the IP is free.")
        return render_template(
            "ip.html", title="IP Management", result=result,
            form=request.form, vlans=list_vlans(db),
            summary=subnet_summary(db), devices=list_devices(db))


@pages.route("/topology")
def topology():
    return show_page("Network Topology")


@pages.route("/connectivity")
def connectivity():
    return show_page("Connectivity Testing")


@pages.route("/reports")
def reports():
    return show_page("Reports")


@pages.route("/settings")
def settings():
    return show_page("Settings")