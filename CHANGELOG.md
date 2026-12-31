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

## 1.3.0
- **Device handovers can include several devices**: a table of devices, each with its own condition and notes; submitting updates every device. The receipt, the handover log report and the asset's handover list follow.
- **Department is a list**: new DocType *Help Desk Department* (Reference data → Departments), filled from the ERPNext departments on every migrate; the handover's Department field picks from it.
- A patch moves existing handovers into the new table and their departments into the list.

## 1.4.0
- **Vendors**: logo, bank account (bank, holder, IBAN, account number, SWIFT, bank document attachment) and an invoices table where every invoice has its file; totals of invoiced and unpaid amounts. Logos show beside the vendor in lists.
- New tab **Technicians**: a profile for every user with the Technician level (kept in step by Settings and on migrate): availability, specialization, phone, photo, open and resolved tickets and technical reports.
- File upload in the web forms (10 MB; images, PDF, Office files); the uploaded file is attached to the saved record.
- Fix: the cost totals of a technical report now show on its page.

## 1.5.0
- **Interactive guide**: an animated tour that highlights the real screens (menu, search, quick links, forms) and opens them by itself; it starts once for each new user and can be repeated from *Take the tour* or the **Guide** page.
- Guide page with role-aware lessons (submit a ticket, requests, work the queue, handovers, assets and technical reports, contracts and vendors, reports, settings) and a colour legend.
- Arrow keys / Esc, RTL aware, reduced-motion friendly.

## 1.6.0
- Device handover form: the devices table now comes before the notes; new options *Send an e-mail to the recipient* and *Send an e-mail to the employee in charge of recording devices as custody* (custody officer, default set in Settings > General). The e-mails carry the receipt as a PDF.
- **Arabic everywhere**: ticket and device categories and departments have an Arabic name (Departments / categories tabs) and show in Arabic when the app is in Arabic, in lists, pickers and detail pages. Status, type and other values are translated on every screen. The language switch now also sets the user's language, so messages, e-mails and printouts follow it.
- Department is a list (Help Desk Department) in tickets, hardware and access requests and assets too.
- Profile picture: falls back to the ERPNext employee photo, fixes relative paths and shows the initials if the image cannot load; user pictures in Settings.

## 1.6.1
- Fix: a new asset could not be saved with the status *Assigned* because the form had no way to say who it is assigned to. The form now has **Assigned to**, and the message explains what to do.
- Removed the last texts inherited from the Legal app (search hint, data exchange and sample data descriptions); logo shows "عقارات / الدعم الفني" without repeating the name.

## 1.6.2
- **Departments** are the company's list: executive, general, administrative, marketing and sales, government relations, legal, finance, investment portfolios, projects, engineers, conveyances, IT, and the Madinah, Makkah and Riyadh branches. A patch loads them, merges "IT" and "قانوني" into their official names and deletes unused departments. Copying the ERPNext departments is now an option in Settings (off).
- Lists no longer show a "Draft" badge on documents that are not submittable, and the document number is hidden when it equals the title.

## 1.6.3
- Fix: saving a new device handover failed with "'fields'" (a form section holding only the devices table was read as a section of fields).
- Departments have an **English name** (filled for the company's departments); in English the app shows it in lists, pickers and pages, in Arabic the department name as it is.

## 1.6.4
- Fix: printing a handover or a technical report failed (error 417); the receipt called a function that Frappe's print templates do not provide. The names of the technician and of the IT officer are now read from the user record.

## 1.6.5
- Printing no longer depends on Frappe's print templates. The *Print* button of a handover or a technical report opens `/it-helpdesk-print`, a page built by the app (Arabic and English, device table, signature lines) that opens the browser's print dialog; the Print Formats of Desk use the same builder, and the e-mail attachment is a PDF made by it.

## 1.6.6
- A patch replaces the stored copy of the two Print Formats with the short one, so Desk's Print no longer runs the old template that failed ("'NoneType' object is not callable": some Frappe helpers are not available inside print templates).

## 1.7.0
- **Companies**: new list *Help Desk Company* with the four companies (Aqarat, Adaar, Saudi Real Estate Development, Alesayi Hospitality), each with its logo and an asset number prefix (Reference data → Companies).
- **Company field** on assets, device handovers and technical reports (the report takes it from the device; a handover takes it from its devices and must not mix companies). Lists, search and the reports have a Company column and filter.
- **Separate asset numbers per company**: leave *Asset tag* empty and it is numbered per company and category (AQ-LTP-0001, AD-LTP-0001, ...); the same number may exist in two companies. Existing records go to the first company (patch).
- The receipt and the technical report print the logo and the names of the company of the document.

## 1.7.1
- **Asset card**: a printable page for every asset, same design as the handover receipt and the technical report, with the logo and names of its company, identification, assignment, purchase and warranty, specifications and the latest handovers and technical reports (Print button of the asset; Print Format *Aqarat IT - Asset Card* in Desk).
- The company logo is shown beside every asset, handover and technical report in the lists.

## 1.7.2
- A device can be *Assigned* to a username alone (shared or room devices such as "Vip Room"), without an ERPNext user.
- Importing assets that carry their own numbers (AQA-DSK-0051) moves the company's counter, so the next automatic number does not collide.
- The prefix of Aqarat is AQA, as in the existing asset numbers (patch).
