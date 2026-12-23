# Aqarat IT Help Desk — مكتب المساعدة والدعم الفني

IT help desk, asset management, device handovers and technical reports for Frappe v15, with a bilingual
(Arabic / English, RTL) web app at **`/it-helpdesk`** alongside the usual Desk screens. Same architecture and
environment as the Legal app: a `registry.py` describes screens, forms and actions; the React app renders them.

## What it does
- **Tickets** – subject, category, priority, related device, assignment, due date from the category target, resolution; employees see only their own.
- **Hardware requests / Access requests** – approval workflow; an approved hardware request offers "Issue the device".
- **Assets** – tag, category, brand / model / serial, specs, purchase and warranty (status updates daily), assignment, health, next inspection.
- **Device handovers (استلامات الأجهزة)** – *Issue* or *Return*; submitting changes the asset (Assigned / In Stock / In Repair) and records who has it. Print: *Aqarat IT - Handover Receipt* (Arabic + English, signature lines).
- **Technical reports** – inspection, maintenance, repair, diagnostic, upgrade, decommission; condition snapshot (OS, CPU, RAM, disk and battery health, antivirus, patches, encryption), parts and costs. The latest report updates the asset.
- **Contract management (إدارة العقود)** – service contracts with vendor, period, value, billing cycle, covered devices, status that follows the calendar (Expiring Soon / Expired), renewal shortcut and weekly e-mail digest.
- **Vendors (الموردين)** – supplier register with contact and company details; assets and contracts link to it.
- **Reports** – Asset Inventory, Warranty Expiry, Asset Handover Log, Device Technical Reports, Maintenance Cost by Asset, Ticket Summary, Contract Register, Vendor Summary.
- **FAQ** (Arabic and English answers), **Contact IT**, notices and contacts from *Help Desk Settings*.

## Roles
`IT Manager` (everything) · `IT Agent` (work tickets, assets, handovers, reports) · `IT Viewer` (read) ·
`Help Desk User` (employees: submit tickets and requests, see own tickets, own devices and receipts, FAQ). System Manager always has full access.
Give employees the role **Help Desk User**.

## Install (same bench as Legal)
```bash
bench get-app /path/to/aqarat_it        # or your git URL
bench --site SITE install-app aqarat_it
bench --site SITE migrate
bench build --app aqarat_it             # builds the React app (Node 18+); a built copy is already included
bench restart
```
Open `https://SITE/it-helpdesk`. ERPNext is not required. Set the support e-mail, phone, hours and notices in **Help Desk Settings**.
Sample data: Home (IT Manager) → "Load sample data".

## Development
```bash
cd frontend && npm ci
npm run dev                          # http://localhost:8080/it-helpdesk/ proxied to AQARAT_BENCH_URL
python3 scripts/check_registry.py    # registry vs DocType fields
```
UI text is written as `t("English")`; Arabic lives in `aqarat_it/translations/ar.csv`, shared by Desk and the app.
