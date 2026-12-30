"""Link to the ERPNext employee record of a user, when ERPNext is installed (the app works without it)."""

import frappe


def _has_employee():
	return bool(frappe.db.exists("DocType", "Employee"))


def employee_info(user):
	"""{employee_name, department, designation, company} of the active Employee whose user_id is the user, or {}."""
	if not user or not _has_employee():
		return {}
	row = frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, ["employee_name", "department", "designation", "company"], as_dict=True)
	if not row:
		return {}
	if row.department and frappe.db.exists("DocType", "Department"):
		row.department = frappe.db.get_value("Department", row.department, "department_name") or row.department
	return dict(row)


def employee_department(user):
	"""The employee's department, added to the list of departments when it is not there yet."""
	return ensure_department(employee_info(user).get("department")) or None


def ensure_department(name):
	"""The list of departments is the DocType 'Help Desk Department'; a name that is not in it yet is added."""
	name = (name or "").strip()
	if name and not frappe.db.exists("Help Desk Department", name):
		frappe.get_doc({"doctype": "Help Desk Department", "department_name": name}).insert(ignore_permissions=True)
	return name


def sync_departments():
	"""Copy the ERPNext departments (not groups, not disabled) into the list; adds only what is missing."""
	if not frappe.db.exists("DocType", "Department"):
		return 0
	filters = {"is_group": 0}
	if frappe.get_meta("Department").has_field("disabled"):
		filters["disabled"] = 0
	added = 0
	for row in frappe.get_all("Department", filters=filters, fields=["department_name"], limit_page_length=0):
		name = (row.department_name or "").strip()
		if name and not frappe.db.exists("Help Desk Department", name):
			ensure_department(name)
			added += 1
	return added


def sync_technicians(user=None):
	"""Every user with the Technician level has a profile in 'Help Desk Technician'; profiles of users that no longer are one become Inactive.

	Pass a user to sync only that one (after Settings changed the level)."""
	from aqarat_it.api.security import ROLE_TECH

	holders = set(frappe.get_all("Has Role", filters={"role": ROLE_TECH, "parenttype": "User"}, pluck="parent", limit_page_length=0))
	holders = {u for u in holders if u not in ("Administrator", "Guest") and frappe.db.get_value("User", u, "enabled")}
	if user:
		holders &= {user}
	for u in holders:
		if frappe.db.exists("Help Desk Technician", u):
			if frappe.db.get_value("Help Desk Technician", u, "availability") == "Inactive":
				frappe.db.set_value("Help Desk Technician", u, "availability", "Available")
		else:
			frappe.get_doc({"doctype": "Help Desk Technician", "user": u, "availability": "Available", "photo": frappe.db.get_value("User", u, "user_image")}).insert(ignore_permissions=True)
	for name in frappe.get_all("Help Desk Technician", filters={"availability": ["!=", "Inactive"]}, pluck="name", limit_page_length=0):
		if (not user or name == user) and name not in holders:
			frappe.db.set_value("Help Desk Technician", name, "availability", "Inactive")


def _url(value):
	value = (value or "").strip()
	if not value:
		return None
	return value if value.startswith(("http://", "https://", "/")) else "/" + value


def user_photo(user):
	"""The profile picture: the user's own, else the photo of the linked ERPNext employee."""
	image = frappe.db.get_value("User", user, "user_image")
	if not image and _has_employee():
		image = frappe.db.get_value("Employee", {"user_id": user}, "image")
	return _url(image)


def user_photos(users):
	"""{user: picture url} for many users at once."""
	users = list(users)
	if not users:
		return {}
	out = {r.name: _url(r.user_image) for r in frappe.get_all("User", filters={"name": ["in", users]}, fields=["name", "user_image"], limit_page_length=0)}
	missing = [u for u in users if not out.get(u)]
	if missing and _has_employee():
		for r in frappe.get_all("Employee", filters={"user_id": ["in", missing]}, fields=["user_id", "image"], limit_page_length=0):
			if r.image:
				out[r.user_id] = _url(r.image)
	return out


NAME_DOCTYPES = ("Ticket Category", "Device Category", "Help Desk Department")


def english_names():
	"""{record name: English name} of the departments, whose record names are Arabic."""
	out = {}
	for dt in ("Help Desk Department", "Help Desk Company"):
		if frappe.db.exists("DocType", dt) and frappe.db.has_column(dt, "name_en"):
			for r in frappe.get_all(dt, filters={"name_en": ["is", "set"]}, fields=["name", "name_en"], limit_page_length=0):
				out[r.name] = r.name_en
	return out


def arabic_names():
	"""{record name: Arabic name} of the master data, so the app can show categories and departments in Arabic."""
	out = {}
	for dt in NAME_DOCTYPES:
		if not frappe.db.exists("DocType", dt) or not frappe.db.has_column(dt, "name_ar"):
			continue
		for r in frappe.get_all(dt, filters={"name_ar": ["is", "set"]}, fields=["name", "name_ar"], limit_page_length=0):
			out[r.name] = r.name_ar
	return out
