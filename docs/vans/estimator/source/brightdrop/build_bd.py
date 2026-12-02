import json, glob, sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

R = os.path.dirname(os.path.abspath(__file__)) + "/research"
OUT = sys.argv[1]

SHEETS = {1: "1 Design", 2: "2 Strip and Prep", 3: "3 Fan and Windows", 4: "4 Insulation",
          5: "5 Wiring Rough-in", 6: "6 Floor", 7: "7 Walls and Ceiling", 8: "8 Core Electrical",
          9: "9 Solar and Shore", 10: "10 Heater", 11: "11 Cabinets", 12: "12 Water",
          13: "13 Fridge and Cooking", 14: "14 Finish", 15: "15 Commissioning"}

phases = {}
for f in sorted(glob.glob(R + "/phases_*.json")):
    for p in json.load(open(f))["phases"]:
        phases[int(p["phase_number"])] = p
common = {t["item"].strip().lower(): t for t in json.load(open(R + "/common_tools.json"))["tools"]}

# ---- apply second-pass price confirmations
_ct = json.load(open(R + "/common_tools.json"))["tools"]
p2 = {"n": 0, "looked": 0}
for f in sorted(glob.glob(R + "/pass2_out_*.json")):
    for u in json.load(open(f)):
        pid = str(u["id"]).split(":")
        try:
            if pid[0] == "common":
                t = _ct[int(pid[1])]
            else:
                t = phases[int(pid[0])][pid[1]][int(pid[2])]
        except Exception:
            print("BAD ID", u["id"]); continue
        p2["n"] += 1
        if pid[0] != "common" and u.get("item"):
            t["item"] = u["item"]
        for k in ("qty", "unit", "unit_price", "price_status", "vendor", "url"):
            if u.get(k) not in (None, ""):
                t[k] = u[k]
        if u.get("notes"):
            t["notes"] = u["notes"]
        if str(u.get("price_status", "")).startswith("looked"):
            p2["looked"] += 1
common = {t["item"].strip().lower(): t for t in _ct}
VEH = json.load(open(R + "/vehicle.json")) if os.path.exists(R + "/vehicle.json") else None

FONT = "Arial"
f_title = Font(name=FONT, size=16, bold=True, color="FFFFFF")
f_h = Font(name=FONT, size=10, bold=True, color="FFFFFF")
f_sec = Font(name=FONT, size=11, bold=True, color="1F3864")
f_b = Font(name=FONT, size=10, bold=True)
f_n = Font(name=FONT, size=10)
f_in = Font(name=FONT, size=10, color="0000FF")
f_link = Font(name=FONT, size=10, color="0563C1", underline="single")
f_x = Font(name=FONT, size=10, color="008000")
fill_title = PatternFill("solid", fgColor="1F3864")
fill_h = PatternFill("solid", fgColor="2F5597")
fill_sec = PatternFill("solid", fgColor="D9E2F3")
fill_tot = PatternFill("solid", fgColor="F2F2F2")
fill_est = PatternFill("solid", fgColor="FFF2CC")
thin = Side(style="thin", color="BFBFBF")
box = Border(left=thin, right=thin, top=thin, bottom=thin)
wrap = Alignment(wrap_text=True, vertical="top")
USD = '$#,##0.00;($#,##0.00);"-"'
USD0 = '$#,##0;($#,##0);"-"'
HRS = '0.0'

wb = Workbook()
summ = wb.active
summ.title = "Summary"
readme = wb.create_sheet("Read Me")

def status(s):
    return "Looked up" if str(s or "").strip().lower().startswith("looked") else "Estimated"

def hdr(ws, r, labels):
    for c, l in enumerate(labels, 1):
        x = ws.cell(r, c, l); x.font = f_h; x.fill = fill_h; x.border = box
        x.alignment = Alignment(wrap_text=True, vertical="center")

def sec(ws, r, text, ncol=10):
    for c in range(1, ncol + 1):
        ws.cell(r, c).fill = fill_sec
    ws.cell(r, 1, text).font = f_sec

def num(v, d=0.0):
    try:
        return float(v)
    except Exception:
        return d

bought = {}   # common tool name -> phase first bought
stats = {"looked": 0, "est": 0, "lines": 0}
top = {}

for n in range(1, 16):
    p = phases[n]
    ws = wb.create_sheet(SHEETS[n])
    ws.sheet_view.showGridLines = False
    for c, w in enumerate([46, 36, 9, 13, 12, 13, 13, 22, 14, 60], 1):
        ws.column_dimensions[get_column_letter(c)].width = w
    for c in range(1, 11):
        ws.cell(1, c).fill = fill_title
    ws.cell(1, 1, f"Step {n}: {p['phase_name']}").font = f_title
    ws.row_dimensions[1].height = 28
    ws.merge_cells("A2:J2")
    ws["A2"] = p.get("phase_notes", ""); ws["A2"].font = f_n; ws["A2"].alignment = wrap
    ws.row_dimensions[2].height = max(30, 15 * (len(p.get("phase_notes", "")) // 150 + 1))
    ws["A3"].hyperlink = "#'Summary'!A1"; ws["A3"] = "Back to Summary"; ws["A3"].font = f_link

    # ---- TIME
    r = 13
    sec(ws, r, "TIME: work steps for a first-time builder (edit the blue hours)"); r += 1
    hdr(ws, r, ["Task", "Notes", "Hours low", "Hours high", "Midpoint"]); r += 1
    t0 = r
    for t in p["tasks"]:
        ws.cell(r, 1, t["task"]).font = f_n
        ws.cell(r, 2, t.get("notes", "")).font = f_n
        ws.cell(r, 3, num(t["hours_low"])).font = f_in
        ws.cell(r, 4, num(t["hours_high"])).font = f_in
        ws.cell(r, 5, f"=AVERAGE(C{r}:D{r})").font = f_n
        for c in range(1, 6):
            ws.cell(r, c).border = box; ws.cell(r, c).alignment = wrap
        for c in (3, 4, 5):
            ws.cell(r, c).number_format = HRS
        r += 1
    t1 = r - 1
    ws.cell(r, 1, "Time subtotal (hours)").font = f_b
    for c, col in ((3, "C"), (4, "D"), (5, "E")):
        x = ws.cell(r, c, f"=SUM({col}{t0}:{col}{t1})"); x.font = f_b; x.number_format = HRS
    for c in range(1, 6):
        ws.cell(r, c).fill = fill_tot; ws.cell(r, c).border = box
    time_row = r
    r += 2

    # ---- SUPPLIES
    sec(ws, r, "SUPPLIES: parts and consumables (edit the blue quantities and prices)"); r += 1
    hdr(ws, r, ["Item", "Spec / use", "Qty", "Unit", "Unit price", "Line total", "Price status", "Vendor", "Link", "Notes"]); r += 1
    s0 = r
    for s in p["supplies"]:
        st = status(s.get("price_status"))
        stats["lines"] += 1; stats["looked" if st == "Looked up" else "est"] += 1
        ws.cell(r, 1, s["item"]).font = f_n
        ws.cell(r, 2, s.get("spec", "")).font = f_n
        ws.cell(r, 3, num(s.get("qty"), 1)).font = f_in
        ws.cell(r, 4, s.get("unit", "each")).font = f_n
        ws.cell(r, 5, num(s.get("unit_price"))).font = f_in
        ws.cell(r, 6, f"=C{r}*E{r}").font = f_n
        ws.cell(r, 7, st).font = f_in
        ws.cell(r, 8, s.get("vendor", "")).font = f_n
        if s.get("url"):
            x = ws.cell(r, 9, "Open link"); x.hyperlink = s["url"]; x.font = f_link
        ws.cell(r, 10, s.get("notes", "")).font = f_n
        ws.cell(r, 5).number_format = USD; ws.cell(r, 6).number_format = USD
        for c in range(1, 11):
            ws.cell(r, c).border = box; ws.cell(r, c).alignment = wrap
        r += 1
    s1 = r - 1
    ws.cell(r, 1, "Supplies subtotal").font = f_b
    x = ws.cell(r, 6, f"=SUM(F{s0}:F{s1})"); x.font = f_b; x.number_format = USD
    for c in range(1, 11):
        ws.cell(r, c).fill = fill_tot; ws.cell(r, c).border = box
    sup_row = r
    r += 2

    # ---- TOOLS
    sec(ws, r, "TOOLS: set \"Buy in this step?\" to No for anything you already own or can borrow"); r += 1
    hdr(ws, r, ["Tool", "Suggested product", "Qty", "Buy in this step?", "Unit price", "Line total", "Price status", "Vendor", "Link", "Notes"]); r += 1
    k0 = r
    seen = set()
    for t in p["tools"]:
        name = t["item"].strip()
        key = name.lower()
        if key in seen:
            continue
        seen.add(key)
        note = t.get("notes", "") or ""
        if key in common:
            c_ = common[key]
            product, price, st, vendor, url = c_.get("product", ""), num(c_.get("unit_price")), status(c_.get("price_status")), c_.get("vendor", ""), c_.get("url", "")
            qty = num(c_.get("qty"), 1)
            if c_.get("notes"):
                note = (note + " " + c_["notes"]).strip()
            if key in bought:
                buy = "No"; note = (f"Counted in step {bought[key]}. " + note).strip()
            else:
                buy = "Yes"; bought[key] = n
                stats["lines"] += 1; stats["looked" if st == "Looked up" else "est"] += 1
        else:
            product, price, st, vendor, url = t.get("product", ""), num(t.get("unit_price")), status(t.get("price_status")), t.get("vendor", ""), t.get("url", "")
            qty = num(t.get("qty"), 1)
            if key in bought:
                buy = "No"; note = (f"Counted in step {bought[key]}. " + note).strip()
            else:
                buy = "Yes"; bought[key] = n
                stats["lines"] += 1; stats["looked" if st == "Looked up" else "est"] += 1
        ws.cell(r, 1, name).font = f_n
        ws.cell(r, 2, product).font = f_n
        ws.cell(r, 3, qty).font = f_in
        ws.cell(r, 4, buy).font = f_in
        ws.cell(r, 5, price).font = f_in
        ws.cell(r, 6, f'=IF(D{r}="Yes",C{r}*E{r},0)').font = f_n
        ws.cell(r, 7, st).font = f_in
        ws.cell(r, 8, vendor).font = f_n
        if url:
            x = ws.cell(r, 9, "Open link"); x.hyperlink = url; x.font = f_link
        ws.cell(r, 10, note).font = f_n
        ws.cell(r, 5).number_format = USD; ws.cell(r, 6).number_format = USD
        for c in range(1, 11):
            ws.cell(r, c).border = box; ws.cell(r, c).alignment = wrap
        r += 1
    k1 = r - 1
    ws.cell(r, 1, "Tools to buy in this step, subtotal").font = f_b
    x = ws.cell(r, 6, f"=SUM(F{k0}:F{k1})"); x.font = f_b; x.number_format = USD
    for c in range(1, 11):
        ws.cell(r, c).fill = fill_tot; ws.cell(r, c).border = box
    tool_row = r

    # ---- top block
    sec(ws, 4, "STEP TOTALS", 2)
    rows = [("Supplies cost", f"=F{sup_row}", USD),
            ("Tools to buy in this step", f"=F{tool_row}", USD),
            ("Step cost total", "=B5+B6", USD),
            ("Hours, low", f"=C{time_row}", HRS),
            ("Hours, high", f"=D{time_row}", HRS),
            ("Hours, midpoint", f"=E{time_row}", HRS),
            ("Prices still estimated (count)", f'=COUNTIF(G{s0}:G{s1},"Estimated")+COUNTIFS(G{k0}:G{k1},"Estimated",D{k0}:D{k1},"Yes")', "0")]
    for i, (l, fm, nf) in enumerate(rows):
        a = ws.cell(5 + i, 1, l); a.font = f_b; a.border = box
        b = ws.cell(5 + i, 2, fm); b.font = f_b; b.number_format = nf; b.border = box
        b.alignment = Alignment(horizontal="left")
    # validation + conditional formatting
    dv1 = DataValidation(type="list", formula1='"Looked up,Estimated"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"Yes,No"', allow_blank=False)
    ws.add_data_validation(dv1); ws.add_data_validation(dv2)
    dv1.add(f"G{s0}:G{s1}"); dv1.add(f"G{k0}:G{k1}"); dv2.add(f"D{k0}:D{k1}")
    for a, b in ((s0, s1), (k0, k1)):
        ws.conditional_formatting.add(f"E{a}:G{b}", FormulaRule(formula=[f'$G{a}="Estimated"'], fill=fill_est))
    ws.conditional_formatting.add(f"A{k0}:J{k1}", FormulaRule(formula=[f'$D{k0}="No"'], font=Font(name=FONT, size=10, color="808080")))
    ws.freeze_panes = "B4"
    ws.sheet_properties.tabColor = "2F5597"
    top[n] = (len(p["tasks"]), s1 - s0 + 1, k1 - k0 + 1)

# ---------------- Vehicle
VEH_DEFAULT = 0
vs = wb.create_sheet("Vehicle", 1)
vs.sheet_view.showGridLines = False
for c, w in enumerate([6, 50, 13, 13, 18, 13, 13, 14, 13, 18, 14, 70], 1):
    vs.column_dimensions[get_column_letter(c)].width = w
for c in range(1, 13):
    vs.cell(1, c).fill = fill_title
vs["A1"] = "Vehicle: new, leftover and used BrightDrop 400 and 600 options"; vs["A1"].font = f_title
vs.row_dimensions[1].height = 28
vs.merge_cells("A2:L2")
vs["A2"] = (VEH or {}).get("notes", ""); vs["A2"].font = f_n; vs["A2"].alignment = wrap
vs.row_dimensions[2].height = max(30, 15 * (len(vs["A2"].value or "") // 170 + 1))
vs["A3"].hyperlink = "#'Summary'!A1"; vs["A3"] = "Back to Summary"; vs["A3"].font = f_link
opts = [{"label": "No vehicle cost (you already own the van)", "condition": "", "years": "", "mileage": "", "price_low": 0, "price_high": 0, "price_typical": 0, "price_status": "", "source": "", "url": "", "notes": "Use this to see the build cost on its own."}]
opts += (VEH or {}).get("options", [])
opts.append({"label": "Your own van or a specific listing", "condition": "", "years": "", "mileage": "", "price_low": 0, "price_high": 0, "price_typical": 0, "price_status": "", "source": "", "url": "", "notes": "Type the price of a van you are looking at into the Price used column."})
r0 = 12
sec(vs, r0 - 2, "VEHICLE OPTIONS (edit the blue \"Price used\" column; pick the option number on the Summary sheet)", 12)
hdr(vs, r0 - 1, ["#", "Option", "Condition", "Years", "Mileage", "Price low", "Price high", "Price used", "Price status", "Source", "Link", "Notes"])
for i, o in enumerate(opts):
    r = r0 + i
    vs.cell(r, 1, i).font = f_b
    vs.cell(r, 2, o["label"]).font = f_n
    vs.cell(r, 3, (o.get("condition") or "").capitalize()).font = f_n
    vs.cell(r, 4, str(o.get("years", ""))).font = f_n
    vs.cell(r, 5, str(o.get("mileage", ""))).font = f_n
    vs.cell(r, 6, num(o.get("price_low"))).font = f_n
    vs.cell(r, 7, num(o.get("price_high"))).font = f_n
    vs.cell(r, 8, num(o.get("price_typical"))).font = f_in
    vs.cell(r, 9, status(o["price_status"]) if o.get("price_status") else "").font = f_in
    vs.cell(r, 10, o.get("source", "")).font = f_n
    if o.get("url"):
        x = vs.cell(r, 11, "Open link"); x.hyperlink = o["url"]; x.font = f_link
    vs.cell(r, 12, o.get("notes", "")).font = f_n
    for c in (6, 7, 8):
        vs.cell(r, c).number_format = USD0
    for c in range(1, 13):
        vs.cell(r, c).border = box; vs.cell(r, c).alignment = wrap
    if o.get("label", "").startswith("Near-new 400") and not VEH_DEFAULT:
        VEH_DEFAULT = i
r1 = r0 + len(opts) - 1
vs.conditional_formatting.add(f"H{r0}:I{r1}", FormulaRule(formula=[f'$I{r0}="Estimated"'], fill=fill_est))
vs.conditional_formatting.add(f"A{r0}:L{r1}", FormulaRule(formula=[f"$A{r0}='Summary'!$C$9"], font=Font(name=FONT, size=10, bold=True)))
# purchase costs
pc = {c["item"].lower(): c for c in (VEH or {}).get("purchase_costs", [])}
tax = next((num(c["value"]) for k, c in pc.items() if c.get("kind") == "rate"), 0.0925)
fees = 2035
sec(vs, 4, "SELECTED VEHICLE", 5)
sel = [("Selected option", f"=INDEX(B{r0}:B{r1},MATCH('Summary'!C9,A{r0}:A{r1},0))", "@"),
       ("Vehicle price", f"=INDEX(H{r0}:H{r1},MATCH('Summary'!C9,A{r0}:A{r1},0))", USD0),
       ("Sales or use tax", "=C6*E7", USD0),
       ("Registration, title and dealer fees", "=IF(C6>0,E8,0)", USD0),
       ("Vehicle total", "=SUM(C6:C8)", USD0)]
for i, (l, fm, nf) in enumerate(sel):
    a = vs.cell(5 + i, 2, l); a.font = f_b; a.border = box
    b = vs.cell(5 + i, 3, fm); b.font = f_b; b.number_format = nf; b.border = box
    b.alignment = Alignment(horizontal="left")
vs["D7"] = "Tax rate:"; vs["D7"].font = f_n
vs["E7"] = tax; vs["E7"].font = f_in; vs["E7"].number_format = "0.00%"; vs["E7"].fill = PatternFill("solid", fgColor="FFFF00")
vs["D8"] = "Fees ($):"; vs["D8"].font = f_n
vs["E8"] = fees; vs["E8"].font = f_in; vs["E8"].number_format = USD0; vs["E8"].fill = PatternFill("solid", fgColor="FFFF00")
vs["F7"] = "Assumption: about 8.6% in San Francisco, 9.1% to 10.75% elsewhere in the Bay Area. Use tax applies to private and out-of-state purchases too."; vs["F7"].font = f_n
vs["F8"] = "Assumption: about $950 first-year registration and title, $85 doc fee and $1,000 to transport a van from Southern California or out of state, since few are sold in the Bay Area. No federal or state EV purchase incentive was found to apply; a PG&E pre-owned EV rebate of up to $1,000 may."; vs["F8"].font = f_n
r = r1 + 3
ex = (VEH or {}).get("example_listings", [])
if ex:
    sec(vs, r, "EXAMPLE LISTINGS seen 27 November 2026 (single listings expire; use the option links above for current ones)", 12); r += 1
    hdr(vs, r, ["", "Band", "Year", "Miles", "Location", "Asking price", "", "", "Seen on", "", "Link", ""]); r += 1
    for e in ex:
        vs.cell(r, 2, e.get("band_label", "")).font = f_n
        vs.cell(r, 3, e.get("year")).font = f_n
        x = vs.cell(r, 4, e.get("miles")); x.font = f_n; x.number_format = "#,##0"
        vs.cell(r, 5, e.get("location", "")).font = f_n
        x = vs.cell(r, 6, num(e.get("price"))); x.font = f_n; x.number_format = USD0
        vs.cell(r, 9, "Listing page" if e.get("seen") == "page" else "Search result").font = f_n
        if e.get("url"):
            x = vs.cell(r, 11, "Open link"); x.hyperlink = e["url"]; x.font = f_link
        for c in range(1, 13):
            vs.cell(r, c).border = box; vs.cell(r, c).alignment = wrap
        r += 1
ls = (VEH or {}).get("listing_search_urls", [])
if ls:
    r += 1
    sec(vs, r, "WHERE TO LOOK: current listings near San Francisco", 12); r += 1
    hdr(vs, r, ["", "Site", "", "", "", "", "", "", "", "", "Link", "Notes"]); r += 1
    for e in ls:
        vs.cell(r, 2, e.get("site", "")).font = f_n
        x = vs.cell(r, 11, "Open link"); x.hyperlink = e["url"]; x.font = f_link
        vs.cell(r, 12, e.get("notes", "")).font = f_n
        for c in range(1, 13):
            vs.cell(r, c).border = box; vs.cell(r, c).alignment = wrap
        r += 1
ca = (VEH or {}).get("cautions", [])
if ca:
    r += 1
    sec(vs, r, "BEFORE YOU BUY OR DRILL: BrightDrop cautions", 12); r += 1
    for c_ in ca:
        vs.merge_cells(start_row=r, start_column=2, end_row=r, end_column=12)
        x = vs.cell(r, 2, c_); x.font = f_n; x.alignment = wrap
        vs.row_dimensions[r].height = 15 * (len(c_) // 190 + 1) + 4
        r += 1
vs.freeze_panes = "C4"
vs.sheet_properties.tabColor = "548235"

# ---------------- Summary
ws = summ
ws.sheet_view.showGridLines = False
for c, w in enumerate([6, 44, 15, 15, 15, 12, 12, 12, 13, 13, 14], 1):
    ws.column_dimensions[get_column_letter(c)].width = w
for c in range(1, 12):
    ws.cell(1, c).fill = fill_title
ws["A1"] = "BrightDrop Camper Build Estimator"; ws["A1"].font = f_title
ws.row_dimensions[1].height = 30
ws["A2"] = "Reference build: Chevrolet BrightDrop 400 electric van (117.5 in cargo floor, 83.7 in wide, 82 in high). Every number here updates when you edit a step sheet or pick a different vehicle."
ws["A2"].font = f_n
ws["A3"] = "Carried-over parts were priced 23 November 2026 for the Sprinter estimator; BrightDrop-specific parts and vehicle prices were checked 27 November 2026. See the Read Me sheet."; ws["A3"].font = f_n

sec(ws, 5, "ASSUMPTIONS (edit the blue cells)", 11)
assum = [("Sales tax rate", 0.0925, "0.00%", "Assumption: roughly the Bay Area combined rate. Set to your county's rate."),
         ("Shipping and contingency allowance", 0.10, "0.0%", "Assumption: covers freight on large items, wrong parts and extra trips to the store."),
         ("Working hours per build day", 6, "0.0", "Assumption: productive hours in a day for a first-time builder."),
         ("Vehicle option number", VEH_DEFAULT, "0", "Pick a row number from the Vehicle sheet. 0 means no vehicle cost (you already own the van).")]
for i, (l, v, nf, note) in enumerate(assum):
    r = 6 + i
    ws.cell(r, 2, l).font = f_b
    x = ws.cell(r, 3, v); x.font = f_in; x.number_format = nf; x.fill = PatternFill("solid", fgColor="FFFF00"); x.border = box
    ws.cell(r, 4, note).font = f_n

dvv = DataValidation(type="whole", operator="between", formula1="0", formula2=str(len(opts) - 1))
ws.add_data_validation(dvv); dvv.add("C9")
r = 11
sec(ws, r, "COST AND TIME BY STEP", 11); r += 1
hdr(ws, r, ["#", "Build step (click to open)", "Supplies ($)", "Tools to buy ($)", "Step total ($)", "Hours low", "Hours high", "Hours mid", "Days low", "Days high", "Estimated prices left"])
ws.row_dimensions[r].height = 30
r += 1
a0 = r
for n in range(1, 16):
    sn = SHEETS[n]; q = f"'{sn}'!"
    ws.cell(r, 1, n).font = f_n
    x = ws.cell(r, 2, phases[n]["phase_name"]); x.hyperlink = f"#'{sn}'!A1"; x.font = f_link
    for c, ref, nf in ((3, "B5", USD0), (4, "B6", USD0), (5, "B7", USD0), (6, "B8", HRS), (7, "B9", HRS), (8, "B10", HRS), (11, "B11", "0")):
        y = ws.cell(r, c, f"={q}{ref}"); y.font = f_x; y.number_format = nf
    ws.cell(r, 9, f"=F{r}/$C$8").number_format = HRS
    ws.cell(r, 10, f"=G{r}/$C$8").number_format = HRS
    ws.cell(r, 9).font = f_n; ws.cell(r, 10).font = f_n
    for c in range(1, 12):
        ws.cell(r, c).border = box
    r += 1
a1 = r - 1
ws.cell(r, 2, "Subtotal, all steps").font = f_b
for c in range(3, 12):
    col = get_column_letter(c)
    x = ws.cell(r, c, f"=SUM({col}{a0}:{col}{a1})"); x.font = f_b
    x.number_format = USD0 if c <= 5 else ("0" if c == 11 else HRS)
for c in range(1, 12):
    ws.cell(r, c).fill = fill_tot; ws.cell(r, c).border = box
tr = r
r += 2
sec(ws, r, "WHOLE BUILD", 11); r += 1
lines = [("Supplies, all steps", f"=C{tr}", USD0),
         ("Tools to buy, all steps", f"=D{tr}", USD0),
         ("Sales tax", f"=(C{tr}+D{tr})*C6", USD0),
         ("Shipping and contingency", f"=(C{tr}+D{tr})*C7", USD0),
         ("TOTAL BUILD COST (van not included)", f"=SUM(C{r}:C{r+3})", USD0),
         ("Vehicle: selected option from the Vehicle sheet", "='Vehicle'!C6", USD0),
         ("Vehicle sales tax and fees", "='Vehicle'!C7+'Vehicle'!C8", USD0),
         ("TOTAL WITH VEHICLE", f"=SUM(C{r+4}:C{r+6})", USD0),
         ("Total hours, low", f"=F{tr}", HRS),
         ("Total hours, high", f"=G{tr}", HRS),
         ("Total hours, midpoint", f"=H{tr}", HRS),
         ("Build days, low to high", f'=TEXT(I{tr},"0")&" to "&TEXT(J{tr},"0")&" days"', "@")]
for i, (l, fm, nf) in enumerate(lines):
    a = ws.cell(r + i, 2, l); a.font = f_b; a.border = box
    b = ws.cell(r + i, 3, fm); b.font = f_b; b.number_format = nf; b.border = box
    if l.startswith("TOTAL"):
        a.fill = fill_sec; b.fill = fill_sec
        a.font = Font(name=FONT, size=12, bold=True); b.font = Font(name=FONT, size=12, bold=True)
ws.freeze_panes = "A4"
ws.sheet_properties.tabColor = "1F3864"

# ---------------- Read Me
ws = readme
ws.sheet_view.showGridLines = False
ws.column_dimensions["A"].width = 28; ws.column_dimensions["B"].width = 110
ws["A1"] = "How to use this estimator"; ws["A1"].font = Font(name=FONT, size=16, bold=True, color="1F3864")
rows = [
    ("What it is", "A cost and time estimate for a full DIY camper build on a Chevrolet BrightDrop 400 electric van, one sheet per build step, in build order. The Summary sheet adds everything up."),
    ("Reference build", "Chevrolet BrightDrop 400. Same layout and equipment as the Sprinter 4x4 estimator, changed only where the van forces it: composite walls and roof, a battery pack under the floor, no alternator and no fuel tank. Fixed bed, galley, 12 V fridge, sink with hot water, diesel air heater with its own small tank, about 300 Ah lithium, about 400 W solar, 2000 W inverter-charger, shore power, flat-pack galley and bench with a custom bed and upper cabinet. No propane, no pop top, no added belted seats. The Summary shows the build cost alone and the total with the vehicle you pick."),
    ("Cells to edit", "Blue text is an input: quantities, unit prices, hours, the price status and the Yes/No on tools. Black and green cells are formulas, so leave those alone. The three yellow cells on the Summary sheet are the build-wide assumptions."),
    ("Price status", "\"Looked up\" means the price was read from the linked product page on 23 or 27 November 2026. \"Estimated\" means a current price could not be read (hidden, quoted, or the page blocked), so the number is a best guess. Estimated prices are shaded yellow. When you confirm one, change the status to Looked up and the shading clears."),
    ("Tools", "Each step lists every tool it needs. A tool is only costed in the first step that uses it. Later steps show it greyed out with \"Buy in this step?\" set to No. Set any tool you already own or can borrow to No and the totals drop."),
    ("Time", "Hours are for a first-time builder working mostly alone, with a low and a high figure per task. The midpoint is the average of the two. Replace them with your own times as you build. Build days on the Summary divide hours by the working hours per day you set there."),
    ("Adding a line", "Insert a row inside a table (not on the subtotal row), then copy the formulas in the Line total column down from the row above. The subtotals pick it up."),
    ("Links", "Each \"Open link\" goes to the product page the price came from. Prices and stock change, so check before ordering."),
    ("Vehicle", "The Vehicle sheet lists new and used van options. Type the option number into the yellow \"Vehicle option number\" cell on the Summary and the vehicle price, tax and fees are added to the total. Edit the \"Price used\" column to match a van you are looking at. Option 0 leaves the vehicle out."),
    ("Sales tax and contingency", "Applied on the Summary to supplies and tools together. Both rates are assumptions to adjust."),
    ("BrightDrop differences", "Nobody sells BrightDrop-specific camper windows, cabinet kits, tanks or window covers, so those lines are universal parts and the fit is custom. Expect more time than the hours shown if you have not worked with composite panels. Never drill the floor over the battery pack or disturb orange high-voltage cables. The Vehicle sheet lists more cautions."),
    ("Safety note", "This is a cost and time estimate, not an installation guide. Follow each manufacturer's instructions, particularly for the heater, 120 V wiring and the battery system."),
]
for i, (a, b) in enumerate(rows):
    r = 3 + i
    ws.cell(r, 1, a).font = f_b; ws.cell(r, 1).alignment = wrap
    ws.cell(r, 2, b).font = f_n; ws.cell(r, 2).alignment = wrap
    ws.row_dimensions[r].height = 15 * (len(b) // 105 + 1) + 6

# ---------------- To Confirm
tc = wb.create_sheet("To Confirm", 3)
tc.sheet_view.showGridLines = False
for c, w in enumerate([24, 60, 9, 16, 12, 13, 22, 14, 70], 1):
    tc.column_dimensions[get_column_letter(c)].width = w
for c in range(1, 10):
    tc.cell(1, c).fill = fill_title
tc["A1"] = "Prices still estimated, as of 27 November 2026"; tc["A1"].font = f_title
tc["A2"] = "A snapshot, largest first. These have a product link but the price could not be read from the page. Edit prices on the step sheets, not here."; tc["A2"].font = f_n
hdr(tc, 4, ["Step sheet", "Item", "Qty", "Unit", "Unit price", "Line total", "Vendor", "Link", "Notes"])
todo = []
for n in range(1, 16):
    w = wb[SHEETS[n]]
    for row in w.iter_rows(min_row=13):
        if row[6].value == "Estimated" and row[3].value != "No" and isinstance(row[4].value, (int, float)):
            q = row[2].value or 0
            todo.append((q * row[4].value, SHEETS[n], row[0].value, q, row[3].value if row[3].value != "Yes" else "each", row[4].value, row[7].value, row[8].hyperlink.target if row[8].hyperlink else "", row[9].value))
todo.sort(key=lambda t: -t[0])
for i, t in enumerate(todo):
    r = 5 + i
    x = tc.cell(r, 1, t[1]); x.hyperlink = f"#'{t[1]}'!A1"; x.font = f_link
    tc.cell(r, 2, t[2]).font = f_n; tc.cell(r, 3, t[3]).font = f_n; tc.cell(r, 4, t[4]).font = f_n
    x = tc.cell(r, 5, t[5]); x.font = f_n; x.number_format = USD
    x = tc.cell(r, 6, t[0]); x.font = f_n; x.number_format = USD
    tc.cell(r, 7, t[6]).font = f_n
    if t[7]:
        x = tc.cell(r, 8, "Open link"); x.hyperlink = t[7]; x.font = f_link
    tc.cell(r, 9, t[8]).font = f_n
    for c in range(1, 10):
        tc.cell(r, c).border = box; tc.cell(r, c).alignment = wrap
tc.freeze_panes = "A5"
print("todo", len(todo), round(sum(t[0] for t in todo)))
for t in todo[:14]: print(round(t[0]), t[1], str(t[2])[:70])

wb.save(OUT)
print(json.dumps({"stats": stats, "pass2": p2, "veh_default": VEH_DEFAULT}))
