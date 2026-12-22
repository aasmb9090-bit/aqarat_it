"""Serves the React single-page app at /it-helpdesk (and /it-helpdesk/<path> via website_route_rules).

The app is built by `frontend/` (vite build) into aqarat_it/public/frontend and loaded from /assets/aqarat_it/frontend/.
Vite writes hashed file names and a manifest; this page reads the manifest to find the entry script and its CSS.
Never add a ?v= query to the entry script: lazy chunks import it without one and the browser would load React twice.
"""

import glob
import json
import os
import re
from urllib.parse import quote

import frappe
from frappe import _

from aqarat_it.access import has_app_permission

no_cache = 1

ASSET_BASE = "/assets/aqarat_it/frontend/"


def _entry():
	"""Find the built entry script and CSS.

	1. .vite/manifest.json (hidden folder: easily lost by zip / git / copy tools)
	2. index.html that vite writes next to it (not hidden)
	3. assets/index-*.js and assets/index-*.css
	"""
	root = frappe.get_app_path("aqarat_it", "public", "frontend")

	manifest_path = os.path.join(root, ".vite", "manifest.json")
	if os.path.exists(manifest_path):
		try:
			with open(manifest_path, encoding="utf-8") as fh:
				manifest = json.load(fh)
			entry = manifest.get("index.html") or next((m for m in manifest.values() if m.get("isEntry")), None)
			if entry:
				return ASSET_BASE + entry["file"], [ASSET_BASE + css for css in entry.get("css", [])]
		except (OSError, ValueError):
			pass

	index_path = os.path.join(root, "index.html")
	if os.path.exists(index_path):
		with open(index_path, encoding="utf-8") as fh:
			html = fh.read()
		js = re.search(r'<script[^>]+src="[^"]*?(assets/[^"/]+\.js)"', html)
		css = re.findall(r'<link[^>]+href="[^"]*?(assets/[^"/]+\.css)"', html)
		if js:
			return ASSET_BASE + js.group(1), [ASSET_BASE + c for c in css]

	assets = os.path.join(root, "assets")
	if os.path.isdir(assets):
		js = sorted(glob.glob(os.path.join(assets, "index-*.js")))
		css = sorted(glob.glob(os.path.join(assets, "index-*.css")))
		if js:
			return (
				ASSET_BASE + "assets/" + os.path.basename(js[-1]),
				[ASSET_BASE + "assets/" + os.path.basename(c) for c in css],
			)
	return None, []


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.local.flags.redirect_location = "/login?redirect-to=" + quote(frappe.request.path)
		raise frappe.Redirect
	if not has_app_permission():
		frappe.throw(_("You do not have access to the IT Help Desk."), frappe.PermissionError)

	context.csrf_token = frappe.sessions.get_csrf_token()
	frappe.db.commit()

	lang = (frappe.local.lang or "en").split("-")[0]
	context.lang = lang
	context.dir = "rtl" if lang in ("ar", "he", "fa", "ur") else "ltr"
	context.entry_js, context.entry_css = _entry()
	return context
