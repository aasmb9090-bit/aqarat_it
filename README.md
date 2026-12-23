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

## Access levels (linked to the ERPNext users)
Settings → *Users and access* lists the ERPNext users and sets one of four levels; they are ordinary Frappe roles, so they hold in Desk too.

| Level | Role | May |
|---|---|---|
| Administrator (المسؤول) | `IT Manager` | everything, including Settings |
| Limited Administrator (مسؤول بصلاحيات محددة) | `IT Supervisor` + capability roles | only what is ticked: tickets / assets / contracts and vendors / reports / users |
| Technician (الفني) | `IT Agent` | works tickets, devices, handovers and technical reports; reads contracts |
| User (المستخدم) | `Help Desk User` | submits tickets and requests; sees own tickets, devices and receipts |

System Manager is always an administrator. "Give access to all employees" gives the User level to every ERPNext user linked to an active Employee.

## Settings tab (administrators)
- **Users and access** – set the level, add a user (creates the ERPNext account), disable an account.
- **Workflow** – the buttons and allowed status changes of tickets, hardware requests and access requests (who may do each step); enforced in Desk too.
- **Report setup** – who may run each report, or switch it off.
- **Notifications** – which e-mails are sent (new ticket, status change, assignment, new request, handover receipt, weekly and daily lists).
- **General** – contact details and the notice shown before submitting.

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
