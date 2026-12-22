"""aqarat_it.app_api.demo - load / remove the sample data from the home screen (managers only).

The work (hundreds of records and files) runs as a background job; the screen polls `status`. The data itself is
described in `aqarat_it/demo/seed.py`, which also has the bench commands.
"""

import frappe
from frappe import _
from frappe.utils import add_to_date, get_datetime, now_datetime

from aqarat_it.access import require_app
from aqarat_it.api.security import has_any_role, MANAGE, require_manage
from aqarat_it.demo import seed

STALE_HOURS = 2


def _state():
	state = seed.get_state()
	if state.get("state") != "idle" and state.get("at"):
		if get_datetime(state["at"]) < add_to_date(now_datetime(), hours=-STALE_HOURS):  # a dead worker must not block forever
			seed.set_state("idle", "")
			return {"state": "idle", "message": ""}
	return state


@frappe.whitelist()
def status():
	require_app()
	can_manage = has_any_role(MANAGE)
	if not can_manage:
		return {"can_manage": False, "loaded": False, "state": "idle", "message": "", "total": 0, "counts": {}}
	data = seed.status()
	data.update(_state())
	return {"can_manage": True, **data}


@frappe.whitelist(methods=["POST"])
def load():
	require_app()
	require_manage()
	if _state().get("state") != "idle":
		frappe.throw(_("Another demo data job is running."))
	if seed.status()["loaded"]:
		frappe.throw(_("Demo data is already loaded."))
	seed.set_state("loading", "queued")
	frappe.enqueue("aqarat_it.demo.seed.run_load", queue="long", timeout=3600, enqueue_after_commit=True)
	return {"state": "loading"}


@frappe.whitelist(methods=["POST"])
def remove():
	require_app()
	require_manage()
	if _state().get("state") != "idle":
		frappe.throw(_("Another demo data job is running."))
	seed.set_state("removing", "queued")
	frappe.enqueue("aqarat_it.demo.seed.run_remove", queue="long", timeout=3600, enqueue_after_commit=True)
	return {"state": "removing"}
