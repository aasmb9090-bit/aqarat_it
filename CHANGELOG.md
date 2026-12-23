# Changelog

## 1.0.0
- First release of **Aqarat IT Help Desk**, built on the same structure as the Legal app (Frappe v15, registry-driven React app, shared Desk / web translations).
- Web app at `/it-helpdesk`, Arabic and English with RTL, portal-style home (quick links, "Before you submit" notice).
- Tickets with categories, priorities, SLA due dates, assignment, resolution and e-mail notifications.
- Hardware requests and access requests with approval, fulfilment and a shortcut to issue the device.
- **Asset management**: devices with category, status, health, warranty, specifications and full history.
- **Device handovers** (استلامات الأجهزة): issue / return, condition, accessories, acknowledgement, bilingual printable receipt; submitting updates the asset.
- **Technical reports**: inspection / repair / diagnostic / upgrade / decommission with condition snapshot, parts and cost; the latest report updates the asset's health and next inspection.
- Six script reports (inventory, warranty expiry, handover log, technical reports, maintenance cost by asset, ticket summary), weekly warranty and daily overdue-ticket digests.
- FAQ in both languages, Contact IT page, demo data loader, data import / export.

## 1.1.0
- Assets: **Username** field (filled from the employee when a device is issued, cleared on return).
- New tab **Contract management** (Service Contract) and new tab **Vendors** (Service Vendor); assets now link to a vendor (a patch converts the old free-text supplier).
- Reports: Contract Register, Vendor Summary. Daily contract status refresh and weekly contract digest.

## 1.2.0
- Four access levels on ERPNext users: Administrator, Limited Administrator (capability roles), Technician, User.
- **Settings** tab: users and access, configurable workflow of tickets and requests, report access, notifications, contact details.
- Employee department filled from the ERPNext Employee record; new e-mails (assignment, new request, handover receipt).
