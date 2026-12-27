"""Sanity checks: every field the registry names exists in its DocType JSON; kinds link to kinds that exist.
Run from the app root: python3 scripts/check_registry.py"""
import glob, importlib.util, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("registry", os.path.join(ROOT, "aqarat_it", "registry.py"))
reg = importlib.util.module_from_spec(spec); spec.loader.exec_module(reg)
docs = {}
raw = {}
for p in glob.glob(os.path.join(ROOT, "aqarat_it", "aqarat_it", "doctype", "*", "*.json")):
    d = json.load(open(p, encoding="utf-8")); raw[d["name"]] = d; docs[d["name"]] = {f["fieldname"] for f in d["fields"]} | {"name", "docstatus", "creation", "modified", "owner"}
errors = []
for key, k in reg.KINDS.items():
    dt = k["doctype"]
    if dt not in docs: errors.append(f"{key}: unknown doctype {dt}"); continue
    names = set(k.get("meta", [])) | set(k.get("search", [])) | {k.get(x) for x in ("party", "party_ar", "date", "amount", "status") if k.get(x)}
    names |= {f[0] for f in k.get("fields", [])} | {f[3] for f in []}
    for f in k.get("fields", []):
        if len(f) > 3 and f[3] not in reg.KINDS: errors.append(f"{key}.{f[0]}: links to unknown kind {f[3]}")
    for s in k.get("form", {}).get("sections", []): names |= set(s.get("fields", []))
    for sc in k["scopes"]: names |= {x[0] for x in sc["filters"]}
    for field in names:
        if field not in docs[dt]: errors.append(f"{key}: field {field} not in {dt}")
    for rel in k.get("related", []):
        if rel["kind"] not in reg.KINDS: errors.append(f"{key}: related kind {rel['kind']} unknown")
        elif rel["link_field"] not in docs[reg.KINDS[rel["kind"]]["doctype"]]: errors.append(f"{key}: related link_field {rel['link_field']} missing")
    for t in k.get("tables", []):
        table = next(f for f in raw[dt]["fields"] if f["fieldname"] == t["field"])
        cols = {f["fieldname"] for f in raw[table["options"]]["fields"]}
        for c in t["columns"]:
            if c[0] not in cols: errors.append(f"{key}: table column {c[0]} missing")
    for sh in k.get("shortcuts", []):
        if sh["kind"] not in reg.KINDS: errors.append(f"{key}: shortcut kind {sh['kind']} unknown")
        else:
            for pf in sh.get("prefill", {}):
                if pf not in docs[reg.KINDS[sh["kind"]]["doctype"]]: errors.append(f"{key}: shortcut prefill {pf} missing in {sh['kind']}")
    for a in k.get("actions", []):
        for field in a.get("set", {}):
            if field not in docs[dt]: errors.append(f"{key}: action {a['key']} sets unknown field {field}")
for block in reg.DASHBOARD["recent"] + reg.USER_DASHBOARD["recent"]:
    if block["kind"] not in reg.KINDS: errors.append(f"dashboard: unknown kind {block['kind']}")
for tile in reg.DASHBOARD["tiles"] + reg.USER_DASHBOARD["tiles"]:
    k = reg.KINDS.get(tile["kind"])
    if not k or tile["scope"] not in {s["key"] for s in k["scopes"]}: errors.append(f"dashboard tile {tile['key']}: bad kind/scope")
print("\n".join(errors) if errors else "registry OK")
sys.exit(1 if errors else 0)
