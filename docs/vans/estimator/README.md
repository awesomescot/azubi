# Camper build estimators

Line-by-line cost and time estimates for a full DIY camper build, one workbook per van.
Both follow the 15 phases of the [build-out map](../build-out-map.md).

| Van | Workbook (edit this) | Read-only copy | Build cost, van not included | First-timer hours |
| --- | --- | --- | --- | --- |
| Sprinter 2500 4x4/AWD, 144 in, high roof, diesel | [Sprinter 4x4 Build Estimator.xlsx](Sprinter%204x4%20Build%20Estimator.xlsx) | [sprinter-4x4-build-estimator.md](sprinter-4x4-build-estimator.md) | About $36,700 | 196 to 366 |
| Chevrolet BrightDrop 400 | [BrightDrop Build Estimator.xlsx](BrightDrop%20Build%20Estimator.xlsx) | [brightdrop-build-estimator.md](brightdrop-build-estimator.md) | About $31,000 | 193 to 364 |

Build cost includes supplies, tools, 9.25% sales tax and a 10% shipping and contingency
allowance. Sprinter prices were read on 23 November 2026. BrightDrop-specific parts and
vehicle prices were read on 27 November 2026.

## Which file to change

- **To change a quantity, price or hour:** edit the `.xlsx` workbook, then refresh its
  read-only copy (below) so the change shows up in the diff.
- **Do not hand-edit the `.md` copies.** They are overwritten each time.
- **The build scripts recreate a workbook from the research JSON.** Running one overwrites
  any edits made directly in the workbook, so only rebuild when the JSON is what changed.

## Commands

Run from this folder. Needs Python 3 with `openpyxl`.

```bash
# Refresh the read-only copies after editing a workbook in Excel
python3 source/xlsx_to_md.py "Sprinter 4x4 Build Estimator.xlsx" sprinter-4x4-build-estimator.md
python3 source/xlsx_to_md.py "BrightDrop Build Estimator.xlsx" brightdrop-build-estimator.md

# Rebuild a workbook from the research JSON (overwrites workbook edits)
python3 source/sprinter/build_xlsx.py "Sprinter 4x4 Build Estimator.xlsx"
python3 source/brightdrop/build_bd.py "BrightDrop Build Estimator.xlsx"
```

A freshly rebuilt workbook has formulas but no calculated values until it is opened and
saved in Excel, so do that before refreshing the read-only copy.

## What is in `source/`

| Path | What it is |
| --- | --- |
| `source/xlsx_to_md.py` | Writes the read-only Markdown copy of a workbook |
| `source/sprinter/build_xlsx.py` | Builds the Sprinter workbook from `source/sprinter/research/` |
| `source/sprinter/research/` | Phase research, pricing rounds and vehicle prices as JSON, plus the research briefs |
| `source/brightdrop/build_bd.py` | Builds the BrightDrop workbook from `source/brightdrop/research/` |
| `source/brightdrop/research/` | BrightDrop parts and vehicle research, with the Sprinter data it started from |

## Known gaps

- Sprinter: 49 of 281 priced lines (about $900) are still estimates, listed on the workbook's To Confirm sheet. The roof crossbar line links a bracket kit only.
- Sprinter: cabinets default to The Vansmith flat-pack kits because Infinity Vans no longer sells cabinets separately. This swap has not been confirmed.
- BrightDrop: 58 of 281 priced lines (about $2,000) are still estimates. Production of the van has ended and almost no BrightDrop-specific camper parts exist, so the build uses universal parts.
