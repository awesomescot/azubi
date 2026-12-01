# Research brief: Sprinter 4x4 camper build estimator (shared by all research agents)

We are building a spreadsheet that estimates parts cost, tool cost and labor hours for a DIY camper conversion.
You research ONE slice of it and write a JSON file. Another process assembles the spreadsheet; do not make one.

## Reference build
- Van: Mercedes Sprinter 2500 4x4 / AWD, 144" wheelbase, high roof, cargo van, diesel. (If a part is wheelbase-specific, pick the 144" high roof version and say so in notes.)
- Builder: first-time DIY builder working alone at home or in a class, USA (California).
- Layout: fixed bed over a rear garage or bed/seat, galley cabinet, 12 V compressor fridge, sink with hot water, diesel air heater tapped to the van's diesel tank, solar, 120 V via inverter-charger and shore power. NO propane, NO pop top, no added belted seats.
- Standardize on common mid-tier equipment that a school would recommend to every student: Victron electrical, MaxxAir fan, 3M Thinsulate, LiFePO4 battery about 300 Ah, about 400 W solar, 2000 W inverter-charger, flat-pack cabinet kit from Infinity Vans (they sell Sprinter kits), Isotherm or similar 12 V fridge, name-brand or well-regarded diesel heater (give a budget alternative in notes only).

## What to produce for each phase you are assigned
1. `tasks`: 4 to 10 work steps in order, each with `hours_low` and `hours_high` for a FIRST-TIME builder (not a pro). Phase totals should land near the range given with your assignment unless you have a reason; say why in `phase_notes`.
2. `supplies`: every part and consumable needed, with a realistic quantity for this van. One specific real product per line (brand + model), not a category.
3. `tools`: every tool needed for the phase. For tools on the COMMON TOOL LIST below, use the exact name from the list and set `"common": true` with no price or url (another agent prices them). For phase-specific tools (e.g. rivet nut tool, lug crimper, PEX crimper), give a specific real product with price and url.

## Price and link rules (important)
- Use WebSearch to find the product, then OPEN the product page (WebFetch) to confirm the page exists and read the current price. Prefer the manufacturer or a specialist van-parts retailer, or Home Depot / Amazon / a marine or RV retailer. Use a direct product page URL, not a search-results URL.
- `price_status` must be exactly one of:
  - `"looked up"`: you opened a page today and read this price on it (the url you give, or say in notes where the price came from).
  - `"estimated"`: you could not read a current price (page blocked, price hidden, sold by quote, varies by store). Give your best estimate and still give the best real URL you found.
- Never invent a URL. Only give URLs that appeared in your search results or that you opened. If you truly found no page, set `url` to "" and `price_status` to "estimated".
- Prices in USD, before tax and shipping. `unit_price` is per `unit`; `qty` is how many units this build needs.
- Do not spend forever: aim for roughly 25 to 45 line items per assignment and stop. If a site blocks fetching, move on and mark the price estimated.

## COMMON TOOL LIST (exact names)
Cordless drill and impact driver kit; Jigsaw; Circular saw with guide rail; Oscillating multi-tool; Random orbit sander; Drill bit set; Step drill bit set; Hole saw kit; Socket and wrench set; Torx and screwdriver bit set; Trim removal tool kit; Tape measure; Speed square and level; Utility knife; Caulk gun; Bar clamps; Shop vacuum; Safety glasses and hearing protection; Respirator; Work gloves; File and deburring tool; Digital multimeter; Wire stripper and ratcheting crimper; Heat gun; Step ladder or work platform

## Output: write ONE JSON file to the path given in your assignment, exactly this shape
```json
{
  "phases": [
    {
      "phase_number": 4,
      "phase_name": "Sound deadening and insulation",
      "phase_notes": "one or two sentences: key assumptions, safety watch-outs",
      "tasks": [
        {"task": "Apply butyl sound deadening to wall and wheel-well panels", "hours_low": 3, "hours_high": 6, "notes": ""}
      ],
      "supplies": [
        {"item": "3M Thinsulate SM600L, 60 in wide", "spec": "walls, ceiling, doors", "qty": 50, "unit": "linear ft", "unit_price": 0.0, "price_status": "looked up", "vendor": "Vendor name", "url": "https://...", "notes": ""}
      ],
      "tools": [
        {"item": "Utility knife", "common": true, "notes": ""},
        {"item": "Astro Pneumatic 1442 rivet nut setter kit", "common": false, "qty": 1, "unit_price": 0.0, "price_status": "looked up", "vendor": "", "url": "https://...", "notes": ""}
      ]
    }
  ]
}
```
Validate the file with `python3 -c "import json;json.load(open(PATH))"` before finishing. Your final message should be 5 lines or fewer: the file path, the count of items, and how many prices are looked up vs estimated, plus anything surprising (e.g. a product is discontinued).
