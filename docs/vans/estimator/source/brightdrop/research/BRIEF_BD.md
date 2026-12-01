# Brief: BrightDrop camper build estimator (shared background)

We already built a cost and time estimator spreadsheet for a DIY camper conversion of a Mercedes Sprinter 4x4 (144 in, high roof, diesel). The owner, who is starting a hands-on van-build school in the San Francisco Bay Area, now wants the same estimator for a Chevrolet BrightDrop electric van (formerly BrightDrop Zevo 400 / 600; sold as Chevrolet BrightDrop 400 / 600). Today is 27 November 2026.

Reference build for the BrightDrop: BrightDrop 400 (the shorter one) unless your research shows the 600 is clearly the more sensible or available choice (say so). Same layout as the Sprinter build: fixed bed, galley cabinet, 12 V compressor fridge, sink with hot water, cabin heat, about 300 Ah LiFePO4 house battery, about 400 W solar, Victron MultiPlus 12/2000 inverter-charger, shore power, flat-pack cabinets, NO propane, no pop top, no added belted seats. First-time DIY builder.

The existing Sprinter data is in /tmp/claude-0/-home-user/d9383c76-7555-5d69-ad22-cd9e0b63703b/scratchpad/research/merged_sprinter.json: {"phases":[{phase_number, phase_name, phase_notes, tasks:[{task,hours_low,hours_high,notes}], supplies:[{item,spec,qty,unit,unit_price,price_status,vendor,url,notes}], tools:[...]}], "common":[...]}. A line id is "<phase_number>:<supplies|tools>:<zero-based index>", e.g. "3:supplies:1".

## Price and link rules
- "looked up" = you opened the page in this session with WebFetch and read the price on it. Anything else (search snippet, memory) = "estimated".
- Never invent a URL. Only URLs you opened or that appeared in search results.
- WebFetch is limited to 100 page fetches per hour shared with one other agent; your personal cap is in your assignment. Count your fetches. WebSearch is not limited the same way: search first, fetch once.
- Do NOT fetch homedepot.com, walmart.com, amazon.com, lowes.com, harborfreight.com, supplyhouse.com, northerntool.com, acmetools.com, campingworld.com (they block or hide prices). Sites that worked before: zoro.com, westmarine.com, defender.com, fisheriessupply.com, shop.explorist.life, signaturesolar.com, vanmadegear.com, thevansmith.com, heatso.com, truecar.com and kbb.com results pages, manufacturer sites.
- If a fetch returns a rate-limit or budget error, stop fetching and write what you have.
- Be honest about what does not exist. The BrightDrop aftermarket for camper parts is thin; "no BrightDrop-specific product found, use universal X" is a valid and useful answer. Do not pretend a Sprinter part fits.
