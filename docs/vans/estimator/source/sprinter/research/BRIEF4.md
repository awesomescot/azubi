# Brief: give every unlinked line a real, orderable product

A camper van build estimator (Mercedes Sprinter 2500 4x4/AWD, 144 in, high roof, diesel; builder in the San Francisco Bay Area) has lines with no product link. The owner wants every line to point at a specific product he can actually order, at the real price. Your input file lists such lines (id, phase, phase_name, item, spec, qty, unit, unit_price = current guess).

For each row: choose ONE specific real product that does the job, sold online to US buyers, open its product page, and record the price shown and the URL.

## Hard budget
WebFetch is limited to 100 page fetches per hour shared with one other agent. You may use AT MOST 48 WebFetch calls. Count them. WebSearch is not limited the same way: search first, pick a page likely to work, then fetch once.
- Sites whose pages showed prices in earlier rounds: zoro.com, westmarine.com, defender.com, fisheriessupply.com, newegg.com, trutechtools.com, shop.explorist.life, signaturesolar.com, vanmadegear.com, thevansmith.com, bluesea.com, manufacturer stores (acegoo, Renogy, Singer...), A-1 Foam, R.P. Lumber, Reading Lumber.
- Sites that FAILED or hid prices (do not fetch): homedepot.com, walmart.com, amazon.com, lowes.com, harborfreight.com, supplyhouse.com, northerntool.com, rvpartscountry.com, acmetools.com, campingworld.com, toolsource.com, garagesupplyguys.com.
- Good general sources for hardware, electrical and consumables: Zoro, McMaster-Carr (may hide prices), Grainger, Ace Hardware, Menards, Fastenal, Bolt Depot, Albany County Fasteners, Wire & Cable Your Way, Waytek, Del City, Powerwerx, Sailrite (zippers, thread, fabric tools), Uline (cardboard, gloves, rags), Staples, Target.
- If a fetch fails or shows no price, try at most one other retailer, then move on.
- If a fetch returns a rate-limit or budget error, stop fetching and write out what you have.

## Rules
- "looked up" = you opened the product page in this session and read the price. Anything else stays "estimated". Never invent a URL; for rows you could not open, still give the best product-page URL from search results and leave it "estimated" with link_ok null.
- Rename the item to the actual product (brand, model or part number, size or pack count).
- Set qty and unit to match how the product is sold so the line still covers the need (e.g. need 50 bolts, sold in packs of 25: qty 2, unit "pack of 25").
- If the row bundles two different things (e.g. "split loom and zip ties"), link and price the main product on the line, and put the second product's name, price and URL in notes; set unit_price to the main product only and say in notes that the second item is extra.
- Note "out of stock" in notes if the page says so, and prefer an in-stock product.

## Output
Write one JSON list to the output path in your assignment, one object per input row (every row):
{"id": "<same id>", "item": "", "qty": 1, "unit": "each", "unit_price": 0.0, "price_status": "looked up" | "estimated", "vendor": "", "url": "https://...", "link_ok": true | false | null, "notes": ""}
Validate with python3 -c "import json;json.load(open(PATH))". Final message: 4 lines or fewer with the path, rows looked up, fetches used, and anything that needs a human decision.
