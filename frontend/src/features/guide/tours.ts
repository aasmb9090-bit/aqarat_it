import { BarChart3, Building2, ClipboardList, Compass, FilePlus2, HandHelping, Laptop, PackageCheck, Settings, Wrench, type LucideIcon } from "lucide-react";
import type { Bootstrap } from "@/lib/api/types";

/** One screen of a tour. `target` is the value of a data-tour attribute; without it the step is a centred card. */
export interface TourStep {
	target?: string;
	/** Screen to show first. The tour opens it by itself. */
	route?: string;
	/** English source text: translated when shown. */
	title: string;
	body: string;
	need?: (b: Bootstrap) => boolean;
}

export interface Tour {
	id: string;
	title: string;
	description: string;
	icon: LucideIcon;
	need: (b: Bootstrap) => boolean;
	steps: TourStep[];
}

const kind = (k: string) => (b: Bootstrap) => b.kinds.some((x) => x.kind === k);
const canCreate = (k: string) => (b: Bootstrap) => b.kinds.some((x) => x.kind === k && x.can_create);
const staff = (b: Bootstrap) => b.user.is_staff;
const all = () => true;
const both = (...needs: ((b: Bootstrap) => boolean)[]) => (b: Bootstrap) => needs.every((n) => n(b));

export const TOURS: Tour[] = [
	{
		id: "welcome",
		title: "Tour of the screen",
		description: "Where everything is: menu, search, language and your quick links.",
		icon: Compass,
		need: all,
		steps: [
			{ route: "/", title: "Welcome to Aqarat IT Help Desk", body: "A short tour of the screen. Use the buttons or the arrow keys. You can leave at any time and reopen it from Guide." },
			{ route: "/", target: "home-hero", title: "Start here", body: "Submit a support request from this page, or open the Guide for step-by-step lessons." },
			{ target: "quick-links", title: "Quick links", body: "One click to what you do most: a new ticket, your tickets, a hardware or access request, the FAQ and how to reach IT." },
			{ target: "home-notice", title: "Before you submit", body: "Describe the problem clearly, attach a screenshot if it helps and never write your password." },
			{ target: "nav:/tickets", title: "Tickets", body: "All support requests. Employees see their own; IT sees everyone's and can filter by status, priority or technician.", need: kind("tickets") },
			{ target: "nav:/hardware-requests", title: "Requests", body: "Hardware and access requests, from submission to approval.", need: kind("hardware-requests") },
			{ target: "nav:/technicians", title: "Technicians", body: "Who is available and how many open tickets each one has.", need: kind("technicians") },
			{ target: "nav:/assets", title: "Assets", body: "Every device with its status, warranty and who has it. Employees see the devices assigned to them.", need: kind("assets") },
			{ target: "nav:/handovers", title: "Device handovers", body: "Issue devices to employees or receive them back. One receipt can include several devices.", need: kind("handovers") },
			{ target: "nav:/contracts", title: "Contracts and vendors", body: "Service contracts with their end dates, and vendors with bank details and invoices.", need: kind("contracts") },
			{ target: "nav:/help", title: "FAQ", body: "Answers to common questions, in Arabic and English." },
			{ target: "nav:/reports", title: "Reports", body: "Inventory, warranties, handovers, technical reports, costs, tickets and contracts.", need: staff },
			{ target: "nav:/settings", title: "Settings", body: "Users and access, workflow, report setup and notifications.", need: (b) => b.user.can_settings },
			{ target: "search", title: "Search", body: "Find a ticket, device, vendor or contract from any screen." },
			{ target: "language", title: "Language", body: "Switch between Arabic and English whenever you like." },
			{ target: "nav:/guide", title: "The Guide", body: "Come back here for lessons that match your role. The tour can be repeated at any time." },
		],
	},
	{
		id: "submit-ticket",
		title: "Submit a ticket",
		description: "Report a problem to IT and follow it until it is solved.",
		icon: FilePlus2,
		need: canCreate("tickets"),
		steps: [
			{ route: "/", target: "home-submit", title: "Submit a ticket", body: "Press this button whenever something is not working." },
			{ route: "/tickets/new", target: "form-body", title: "Describe the problem", body: "Write a short subject, choose the category and priority, pick the device if it is yours, and explain what happens." },
			{ target: "form-save", title: "Send it", body: "Press Save. IT is notified, and you receive an e-mail when the status changes." },
			{ route: "/tickets", target: "scopes", title: "Follow your tickets", body: "Use the filters to see your own tickets, the open ones or the solved ones." },
			{ target: "list", title: "Open a ticket", body: "Click a ticket to see its status, the answer from IT and its history." },
		],
	},
	{
		id: "requests",
		title: "Request a device or access",
		description: "Ask for a new device, or for access to a system, and track the decision.",
		icon: Laptop,
		need: both(canCreate("hardware-requests"), canCreate("access-requests")),
		steps: [
			{ route: "/hardware-requests/new", target: "form-body", title: "Request a device", body: "Say what you need, how many, when and why. The administrators are notified and approve or reject the request." },
			{ route: "/access-requests/new", target: "form-body", title: "Request access", body: "Name the system and the permission level, and explain why you need it." },
			{ route: "/hardware-requests", target: "scopes", title: "Track the decision", body: "'My requests' lists your requests with their status: pending, approved, fulfilled or rejected." },
		],
	},
	{
		id: "handle-ticket",
		title: "Work the ticket queue",
		description: "For technicians: take tickets, move them through the workflow and resolve them.",
		icon: HandHelping,
		need: both(kind("tickets"), staff),
		steps: [
			{ route: "/tickets", target: "scopes", title: "Work the queue", body: "Start with Unassigned and High priority. Overdue shows tickets past their due time." },
			{ target: "list", title: "Open a ticket", body: "On a ticket the buttons follow the workflow: Assign to me, Waiting for the user, Resolve, Close, Reopen." },
			{ title: "Resolve with an answer", body: "When you resolve a ticket you write the resolution and the requester receives it by e-mail. Administrators decide who may do each step in Settings > Workflow." },
			{ route: "/technicians", target: "list", title: "Availability", body: "Set your availability on your technician profile, so the team knows who can take a new ticket.", need: kind("technicians") },
		],
	},
	{
		id: "handover",
		title: "Hand over or receive devices",
		description: "Issue several devices in one receipt, or take them back, with condition and acknowledgement.",
		icon: PackageCheck,
		need: both(canCreate("handovers"), staff),
		steps: [
			{ route: "/handovers", target: "page-actions", title: "Start a handover", body: "Create a new handover to issue devices to an employee or to receive them back." },
			{ route: "/handovers/new", target: "form-body", title: "Fill in the handover", body: "Choose Issue or Return, the employee and the department from the list, then add every device in the table. Add as many rows as you need, each with its own condition." },
			{ target: "form-save", title: "Save, then submit", body: "Save the handover, ask the employee to acknowledge it, then Submit: every device changes status and the employee receives a confirmation." },
			{ route: "/handovers", target: "list", title: "Print the receipt", body: "Open a handover and press Print for the Arabic and English receipt with signature lines." },
		],
	},
	{
		id: "assets",
		title: "Manage assets and technical reports",
		description: "Find devices fast and record inspections, repairs and parts.",
		icon: Wrench,
		need: both(kind("assets"), staff),
		steps: [
			{ route: "/assets", target: "scopes", title: "Find devices fast", body: "In stock, assigned, in repair, needs attention, warranty ending, inspection due." },
			{ target: "list-tools", title: "Search anything", body: "Search by asset tag, name, serial number, user name or IP address." },
			{ target: "list", title: "The device page", body: "Open a device for its handovers, technical reports and tickets, with buttons to issue it or start a report." },
			{ route: "/tech-reports", target: "page-actions", title: "Technical reports", body: "Record an inspection or repair with the condition snapshot and the parts used. The device's health and next inspection update by themselves.", need: canCreate("tech-reports") },
		],
	},
	{
		id: "procurement",
		title: "Contracts and vendors",
		description: "Keep contracts, vendors, bank details and invoices in one place.",
		icon: Building2,
		need: both(kind("contracts"), staff),
		steps: [
			{ route: "/contracts", target: "scopes", title: "Contracts", body: "Active, ending soon and expired contracts. The status follows the calendar, and administrators get a weekly list." },
			{ route: "/vendors/new", target: "form-body", title: "Vendors", body: "Add the logo, contact details, the bank account with its document, and every invoice with its file.", need: canCreate("vendors") },
		],
	},
	{
		id: "reports",
		title: "Reports",
		description: "Run and export the reports of the help desk.",
		icon: BarChart3,
		need: staff,
		steps: [{ route: "/reports", target: "page-header", title: "Reports", body: "Inventory, warranties, handovers, technical reports, maintenance cost, tickets, contracts and vendors. Choose the filters, run it and export." }],
	},
	{
		id: "settings",
		title: "Settings",
		description: "For administrators: give people access, set the workflow and the notifications.",
		icon: Settings,
		need: (b) => b.user.can_settings,
		steps: [
			{ route: "/settings", target: "settings-tabs", title: "The tabs of Settings", body: "Users and access, workflow, report setup, notifications and general details." },
			{ title: "Give people access", body: "Pick an ERPNext user and choose Administrator, Limited Administrator, Technician or User. For a limited administrator, tick what they may manage." },
			{ title: "Workflow", body: "Each rule is a button on a request: from which status, to which status and from which access level. It is enforced in ERPNext too." },
			{ title: "Reports and notifications", body: "Choose who may run each report, which e-mails are sent and who receives the weekly lists." },
		],
	},
];

export const TOUR_ICON_FALLBACK = ClipboardList;
