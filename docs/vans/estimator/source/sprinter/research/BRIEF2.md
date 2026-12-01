# Second pricing pass brief

A camper van build estimator (Mercedes Sprinter 2500 4x4/AWD, 144 in wheelbase, high roof, diesel, USA) has lines whose price is only an estimate. Your job: confirm real current prices on product pages for the lines in your input file, and fill in missing links.

Each input row: id, phase, item, qty, unit, unit_price (the current estimate, per unit), url (may be empty or may be a page that hides its price), vendor.

## Hard budget
WebFetch is limited to 100 page fetches per hour shared with two other agents. You may use AT MOST 38 WebFetch calls in total. Count them. Plan one fetch per row. WebSearch is not limited the same way, so use search to pick the page before you fetch.
- Known problem sites: homedepot.com and walmart.com pages usually hide the price from fetches. Do NOT fetch them. Instead search for the same product (or a direct equivalent) at a retailer whose page will show a price (manufacturer store, Amazon, Lowes, Zoro, Acme Tools, West Marine, Defender, Fisheries Supply, Explorist.life, Campervan HQ, Nomadic Supply, Vanlife Outfitters, SupplyHouse, McMaster, etc.) and fetch that.
- If a fetch fails or shows no price, do not retry the same site; either try one other retailer if budget allows or leave the row estimated.
- If a fetch returns a rate-limit error, stop fetching immediately and write out what you have.

## Rules
- "looked up" means you opened the page in this session and read the price on it. A price seen only in a search-result snippet is NOT looked up: leave that row "estimated" (you may still improve the estimate and the url from the snippet, and say so in notes).
- Never invent a URL. Only URLs you opened or that appeared in search results.
- The price must match the row's unit (per foot, per pack, per sheet...). If the product is sold in a different pack size, change qty and unit so the line still covers the same need, and explain in notes.
- If the exact product is discontinued or unavailable, choose the closest current equivalent, rename the item, and say so in notes.
- Work the rows in the order given (they are sorted by dollar amount).

## Output
Write one JSON file to the output path in your assignment: a list with one object per input row (every row, including ones you could not confirm):
{"id": "<same id>", "item": "<item name, changed only if the product changed>", "qty": 1, "unit": "each", "unit_price": 0.0, "price_status": "looked up" | "estimated", "vendor": "", "url": "https://...", "link_ok": true | false | null, "notes": "short; what changed and why"}
link_ok: true if you opened the url and it is the right product page, false if you opened it and it is dead or wrong (then replace it), null if not opened.
Validate with python3 -c "import json;json.load(open(PATH))". Final message: 4 lines or fewer with the path, how many rows are now looked up, how many fetches you used, and any big price change (over 30% or over $50).
