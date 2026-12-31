app_name = "aqarat_it"
app_title = "Aqarat IT Help Desk"
app_publisher = "Aqarat"
app_description = "Aqarat IT Help Desk - tickets, asset management, device handovers and technical reports (Arabic / English)"
app_email = "it@aqarat.local"
app_license = "MIT"

# Apps screen (the launcher) -> web app at /it-helpdesk
add_to_apps_screen = [
	{
		"name": "aqarat_it",
		"logo": "/assets/aqarat_it/images/app-icon.svg",
		"title": "Aqarat IT Help Desk",
		"route": "/it-helpdesk",
		"has_permission": "aqarat_it.access.has_app_permission",
	}
]

# Employees see their own devices and handovers and the published FAQ; IT staff see everything their role allows.
permission_query_conditions = {
	"Device Asset": "aqarat_it.permissions.device_query",
	"Asset Handover": "aqarat_it.permissions.handover_query",
	"Help Desk Question": "aqarat_it.permissions.question_query",
}
has_permission = {
	"Device Asset": "aqarat_it.permissions.device_permission",
	"Asset Handover": "aqarat_it.permissions.handover_permission",
}

# ── Installation / Migration ─────────────────────────────────────────────────
before_install = "aqarat_it.install.ensure_roles"
before_migrate = "aqarat_it.install.ensure_roles"
after_install = "aqarat_it.install.after_install"
after_migrate = "aqarat_it.setup.after_migrate"

# Web app: frontend/ -> aqarat_it/public/frontend, page www/it-helpdesk.html
website_route_rules = [
	{"from_route": "/it-helpdesk-print", "to_route": "it-helpdesk-print"},
	{"from_route": "/it-helpdesk", "to_route": "it-helpdesk"},
	{"from_route": "/it-helpdesk/<path:app_path>", "to_route": "it-helpdesk"},
]

# ── Scheduled Tasks ──────────────────────────────────────────────────────────
scheduler_events = {
	"daily": ["aqarat_it.tasks.refresh_warranty_status", "aqarat_it.tasks.refresh_contract_status"],
	"cron": {
		"0 8 * * *": ["aqarat_it.tasks.overdue_tickets_digest"],
		"0 8 * * 1": ["aqarat_it.tasks.warranty_digest", "aqarat_it.tasks.contract_digest"],
	},
}

# Hijri dates in print formats and e-mails.
jinja = {"methods": ["aqarat_it.hijri.hijri_date", "aqarat_it.hijri.both_dates", "aqarat_it.printing.handover_receipt", "aqarat_it.printing.technical_report", "aqarat_it.printing.asset_card"]}
# Desk buttons on the main forms.
doctype_js = {
	"Device Asset": "public/js/aqarat_it.js",
	"Support Ticket": "public/js/aqarat_it.js",
}
