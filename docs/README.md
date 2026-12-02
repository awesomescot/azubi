# Azubi planning documents

This folder is the source of truth for Azubi's planning documents. Edit the Markdown
files here. The PDFs in `originals/` are kept as a record of what was first written and
are not updated.

## Documents

| Document | What it is | Written | Status |
| --- | --- | --- | --- |
| [Business plan](business/business-plan.md) | Offer, market, space, tools, financials, legal and rollout for the van build school | 18 Nov 2026 | Partly overtaken, see below |
| [Company overview](business/company-overview.md) | The company around the van program: mission, offerings, customers, revenue, legal structure, staffing | 21 Nov 2026 | Draft, uses the old name |
| [Class catalog and test plan](vans/class-catalog-and-test-plan.md) | The ten-class van catalog, series pricing and the two-class pilot | 18 Nov 2026 | Partly overtaken, see below |
| [First design class to-do](vans/first-design-class-todo.md) | Checklist, software options and sign-up notes for the first design class | 18 Nov 2026 | Open |
| [Build-out map](vans/build-out-map.md) | A full camper build in 15 phases, with skills, tools, hazards and gaps against the catalog | 21 Nov 2026 | Open questions unanswered |
| [Build estimators](vans/estimator/README.md) | Line-by-line cost and time workbooks for a Sprinter 4x4 and a BrightDrop 400 | 23 and 27 Nov 2026 | Some prices still estimated |

The website lives at the root of the [azubi repository](https://github.com/awesomescot/azubi),
with its own README.

## What has changed since these were written

The three 18 November documents came first. Later decisions have not been written back
into them yet, so where they disagree with this list, this list wins.

- **Name.** The company is Azubi, with programs Azubi Vans and Azubi Kids. Older documents say "Hands On School", "Hands On Vans" or "Bay Area Van Build School".
- **No roof fan pilot.** The roof fan class was dropped as the pilot. Systems work (electrical, water, heat) leads instead.
- **Modules, not ten single classes.** The series is being regrouped into short modules that can be bought alone. The grouping in the build-out map is a proposal.
- **Timing.** First classes are aimed at spring or summer, held outdoors, so no large shop is needed at the start.
- **Format.** Students bring their own vans. Each job is demonstrated on a demo van, then students do it on theirs.
- **Standard parts.** One partner cabinet kit and one equipment list, with optional items a student can skip.
- **Azubi Kids.** A second program, taken to schools, for grades 2 to 10. It has no planning document here yet.
- **Wording.** Say classes and workshops. Avoid "trade school", "career", "certification" and "apprenticeship" as a program type, because the plan relies on California's exemption for recreational programs.

## Layout

```
docs/
  business/     business plan, company overview
  vans/         class catalog, design class to-do, build-out map
    estimator/  workbooks, read-only Markdown copies, build scripts and research data
  originals/    the first PDFs, unchanged
```
