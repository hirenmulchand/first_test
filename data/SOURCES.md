# Data sources

Open datasets evaluated for the assumptions in `index.html`. Extracted values, with
their caveats, are in `sourced-assumptions.json`. Nothing here has been wired into
the calculator yet — the defaults in `index.html` are still the original placeholders.

## Retrieved and verified

| Dataset | Publisher | Licence | What it fixes |
|---|---|---|---|
| [Quarterly Energy Prices, Table 3.4.1 / 3.4.2](https://www.gov.uk/government/statistical-data-sets/gas-and-electricity-prices-in-the-non-domestic-sector) | DESNZ | OGL v3.0 | Electricity and gas tariffs, by consumption band, quarterly |
| [PVGIS 5.3 PVcalc API](https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis_en) | EU Commission JRC | Free, attribution | Solar yield per kWp by location |
| [Solar PV cost data](https://www.gov.uk/government/statistics/solar-pv-cost-data) | DESNZ, from MCS | OGL v3.0 | Solar capex per kW — but only to 50 kW |
| [ComStock end-use load profiles](https://data.openei.org/s3_viewer?bucket=oedi-data-lake&prefix=nrel-pds-building-stock%2Fend-use-load-profiles-for-us-building-stock%2F) | NREL / US DOE | Public domain | End-use load splits and measured upgrade savings |
| [Electrification of Heat](https://es.catapult.org.uk/report/electrification-of-heat-summary-reports-and-datasets/) | Energy Systems Catapult | Open (UKDS SN 9050) | Measured heat pump SPF in service |

ComStock aggregates are reachable without credentials over plain HTTPS, for example
`https://oedi-data-lake.s3.amazonaws.com/nrel-pds-building-stock/end-use-load-profiles-for-us-building-stock/2025/comstock_amy2018_release_1/metadata_and_annual_results_aggregates/national/full/csv/upgrade0_agg.csv.gz`
(a gzipped tar holding one CSV, around 290 MB; stream it rather than storing it).
`upgrades_lookup.json` in the release root maps upgrade ids to names.

## BEES, now the backbone of the model

[**Building Energy Efficiency Survey**](https://www.gov.uk/government/publications/building-energy-efficiency-survey-bees) — DECC/DESNZ, 2014–15, England and Wales,
Open Government Licence v3.0. It ships **machine-readable Excel tables**, contrary
to the earlier note here that it was PDF-only; `Overarching_report_excel_tables_publish.xlsx`
carries every table used:

| Table | What it gives | Where it lands |
|---|---|---|
| B.3 | Consumption GWh by end use, fuel and sector | `SECTORS` load splits, `elecShare` |
| 4.5 | Technical abatement potential GWh by measure type and sector | `MEASURES[].frac`, per sector |
| 4.4 | Capital cost and GWh saved by measure type | `MEASURES[].capexRate`, £ per annual kWh saved |

`extract_bees.py` pulls the three tables; `derive_bees.py` turns them into
`bees-derived.json`, which is what the page's data block was generated from. Rerun
both to refresh.

**The reliability rule.** Some sector cells rest on denominators of 10–60 GWh,
where the source's rounding makes the ratio meaningless — Hospitality small
appliances came out at 200%. Any cell with a pool under 100 GWh, or a ratio over
90%, falls back to the England-and-Wales figure. Six cells were substituted; the
script prints which.

**Limits to respect.** 2014–15 vintage, so lighting headroom is overstated for a
site that has already relit. Capex figures are national averages, not quotes.
Savings are *technical* potential, not what is cost-effective at one site. England
and Wales only. BEES covers building services, so industrial process load and
compressed air are absent — hence the `process` pool defaulting to zero. BEES sums
its measure types without netting interactions; the model applies them in sequence
instead, so it runs below BEES's own totals.
- **[ND-NEED](https://www.gov.uk/government/collections/non-domestic-buildings-energy-use-project)** — consumption and intensity by building use, updated far more
  recently than BEES, but carries no end-use breakdown.
- **[Fossil fuel price assumptions](https://www.gov.uk/government/collections/fossil-fuel-price-assumptions)** and the Green Book supplementary guidance — official
  projections to 2050 in real terms. These should replace the flat energy-inflation
  input, which is currently a single user-entered percentage.

## Asset lives — Salix

[**Public Sector Decarbonisation Scheme Phase 4 Guidance Notes**](https://www.salixfinance.co.uk/sites/default/files/2024-09/Phase%204%20PSDS%20Guidance%20Notes.pdf),
Salix Finance, Appendix 1. The column is the **persistence factor**: Salix defines it
as the lifetime of the technology *averaged to allow for degradation*, and derives it
from Carbon Trust work. Low carbon heating rows carry a plain lifetime instead.

This is the source BEES used for its own lifetimes — the Technical Annex says "the
lifetimes of measures were sourced predominantly from Salix" — so lives and savings
now share one lineage rather than being bolted together from unrelated studies.

| Measure | Years | Salix row |
|---|---|---|
| Lighting | 13 | LED – same fitting (new fitting is 25) |
| Building fabric | 30 | Roof insulation (fabric spans 27–60) |
| Space heating plant | 20 | Thermal stores / electric boiler |
| Cooling | 14.44 | Energy efficient chillers (plant alone 8.21) |
| Ventilation | 14.25 | Fans – high efficiency (AHU fans 23.75) |
| Hot water | 12 | Efficient taps / electric point-of-use |
| Services distribution | 25 | Heating and hot water distribution |
| Building controls | **8.42** | BEMS |
| Heat pumps | 20 | Air source heat pump (air to water) |
| Solar PV | 22.5 | Solar PV |

### The three Salix does not list

| Measure | Years | Source |
|---|---|---|
| Cooled storage | 10 | [EIA Appendix C](https://www.eia.gov/analysis/studies/buildings/equipcosts/pdf/appendix-c.pdf), walk-in refrigeration **compressor** life (the insulated box lasts 12) |
| Small appliances & ICT | 9 | [Nubbe et al., LBNL 2020](https://eta-publications.lbl.gov/sites/default/files/geb_technologies_data_report_final_v5_clean_ag_0.pdf) p.88, via [DOE Scout](https://github.com/trynthink/scout) "office equipment" |
| Compressed air | 10.26 | Salix "Variable speed drives" — **a mapping, not a measurement** |
| Energy management | 7 | [DNV GL for Energy Trust of Oregon, 2020](https://www.energytrust.org/wp-content/uploads/2020/04/DNVGL_2019_Persistence_Study_Report_FINAL-w-SR.pdf) — median measure life by survival analysis |

Energy management is not an asset, so what it needs is a **persistence** figure:
how long the savings hold before the work must be done again. That is the same
quantity Salix's persistence factor measures, and DNV GL measured it directly —
a Kaplan-Meier survival analysis of 252 O&M and strategic energy management
activities across 75 participants, engagements completed 2010–17, retention
established by customer interview. Median seven years; sensitivity runs gave five
to seven depending on method; no significant difference between standalone O&M,
first-year SEM and continuous SEM.

It replaced an assumed three years, and the study is blunt about why that number
had stood: the earlier literature review "revealed a dearth of research on the
lifetime of O&M activities". US industrial sites and one programme, so treat the
transfer to a UK commercial site with care; the 2017 review's three years remains
the general commercial figure.

Cooled storage is corroborated rather than just picked: DOE's Scout model reads
the same EIA table and records that it takes "average compressor life where
broken out", landing on 10.0 for walk-in and reach-in refrigerators and freezers
and for supermarket display cases. Scout gives the ICT figure as the mean of the
LBNL study's low and high average life.

Compressed air is the weak one and is labelled as such in the page. Salix has no
compressed air row; EIA and Scout are buildings-only; and the Danish Energy
Agency's industrial catalogue, which looked like the natural home, turns out to
cover process *heat* — heat pumps and boilers — not compressed air systems. A
variable speed drive on the compressor is what such a project usually amounts to,
so the VSD persistence factor stands in for it. Its saving is unsourced too.

BEMS at 8.42 years is the one that bites: shorter than the 12 assumed before, and
short enough that a 15-year appraisal now rebuys it. Every measure now has a sourced life.

**Caveat.** These are scheme appraisal conventions for assessing public sector grant
applications, not measured equipment survival, and they are applied here to private
sector assets.

## Solar maintenance — NREL ATB

[**Annual Technology Baseline 2025**](https://oedi-data-lake.s3.amazonaws.com/ATB/electricity/csv/2025/v2.0.0/ATBe.csv)
v2.0.0, Commercial PV (rooftop), Moderate case: fixed O&M $17.18/kW-yr against capex
$1,666/kW, so **1.03% of capex a year**. Taken as a ratio deliberately, so that no
exchange rate enters the model — only the US cost *structure* is borrowed, not its
dollar values. It nearly confirms the 1.0% placeholder it replaces. Upstream:
Ramasamy et al., NREL, [doi:10.2172/2005540](https://doi.org/10.2172/2005540).

## Maintenance — EIA buildings equipment report

[**Updated Buildings Sector Appliance and Equipment Costs and Efficiencies**](https://www.eia.gov/analysis/studies/buildings/equipcosts/),
Guidehouse and Leidos for the US EIA — Appendix A (heating, cooling, water
heating) and Appendix C (lighting, ventilation, refrigeration). Public domain.

The model needs the **change** in maintenance a measure causes, not the cost of
running the equipment: a site replacing an old chiller was already maintaining a
chiller. EIA answers that directly, because it publishes maintenance alongside
installed cost at several efficiency levels — and **maintenance does not move
with efficiency** in any commercial table checked:

| Equipment | Annual maintenance | Installed cost over the same range |
|---|---|---|
| Centrifugal and screw chillers | $3/kBtu/h, flat | $73 → $98/kBtu/h |
| Gas-fired boilers | $2,100/yr ($2,140 condensing) | $30,470 → $55,230 |
| Rooftop heat pumps | $380/yr, flat | $12,900 → $18,860 |
| Air handling units | **$1,054/yr, constant or variable air volume** | $83,083 → $124,995 |
| Walk-in refrigeration | $740/yr, flat | $20,100 → $27,694 |
| Water heaters | $320 → $330 (the one exception) | $8,410 → $8,710 |

The air handling unit row is the clearest: VAV adds a variable frequency drive,
ten VAV boxes and ten controllers, costs about 50% more to install, and carries
*identical* maintenance. So a like-for-like efficiency upgrade is charged **no**
incremental upkeep. That is a sourced zero, not an omission.

**Fuel switching is different.** A rooftop heat pump costs $4.22/kBtu/h a year
against a gas boiler's $2.63 — different kit, different servicing. The
difference, $1.59 on an installed cost of $143/kBtu/h, is **1.12% of heat pump
capex a year**, replacing a 2.0% placeholder.

**Lighting is set to zero for a different reason.** EIA defines lighting
maintenance as lamp replacement, which this model already charges as capex at end
of asset life; counting it here too would double-count. A fluorescent-to-LED
maintenance *saving* could not be extracted cleanly, because EIA's lamp tables
assume different operating hours (2,920 h/y for T8, 3,541 for LED replacement
lamps), so the per-lumen figures are not comparable across tables.

**Where the zero is too generous.** EIA compares one piece of kit against another
of the same kind. Where a BEES measure type quietly adds plant that was not there
before — heat recovery under space heating, VSDs under ventilation — that plant
does need servicing, and the model will not charge for it.

## Still unsourced

BEES closed the capex gap this file previously called unclosable, by publishing
cost and saving side by side in table 4.4. What remains:

- **Upkeep for building controls, energy management and compressed air.** EIA covers
  none of the three, and a controls contract is a genuinely new recurring cost rather
  than a like-for-like swap, so the sourced zero would be wrong for them. They keep
  placeholder rates and are marked "unsourced upkeep" in the measure list. BEES states
  outright that its model counts energy benefits only and that reduced maintenance
  costs are "not considered", so it cannot help here; UK figures live in commercial
  databases (BSRIA, CIBSE Guide M, SPONS).
- The compressed air / process measure, absent from BEES entirely.
- Solar £/kWp above 50 kW, and heat pump capex.
- Heat pumps as a fuel switch: BEES predates them as a mainstream measure, so its
  abatement tables carry nothing for them.

## Superseded

NREL ComStock supplied the load splits and measure savings before BEES replaced
them. Its figures stay in `sourced-assumptions.json` for comparison — its LED
saving of 33% of interior lighting against BEES's 47–58% is the sharpest
disagreement, and the gap is mostly baseline vintage: ComStock models a partly
converted 2025 stock, BEES a 2014–15 one.

## Corrections to this file

**BEES measure interaction.** This file and the page previously said BEES sums its
measure types without netting their interactions, and that the model therefore
re-sequenced them against a declining pool. That was wrong. The BEES Technical Annex
describes the abatement model installing measures *in sequence, ranked by internal
rate of return, with dependence and exclusivity applied*, so every published saving
is already net of the others. Re-sequencing discounted the same interaction twice.
Fractions are now taken against the baseline end use; the pool is still drawn down so
heat pumps and solar see the reduced load, and a measure is capped with a warning
where it asks for more than remains. The default Offices case moved from roughly 30%
to 37% portfolio IRR as a result.

**BEES format.** An earlier version of this file said BEES was PDF-only and needed
table extraction. It publishes Excel tables.

## A wrinkle the energy management life exposed

Lengthening that life from 5 to 7 years slightly **lowered** portfolio IRR in the
industrial all-measures case, from -5.1% to -5.3%. That is the wrong direction, so
it was worth chasing down. It is not a bug: the cash flow has a single sign change
and a unique IRR, and in isolation the measure behaves monotonically (IRR 70.4% at
a 3-year life, 77.9% at 5, 79.7% at 7, 80.4% at 15).

The cause is the horizon. With a 7-year life the rebuys land in years 8 and 15, and
a replacement charged in the final year of a 15-year appraisal earns almost nothing
back, because the model credits no residual value for the life left in the asset. A
measure whose life divides the horizon badly is penalised.

The page now flags this per measure whenever the last replacement falls in the final
two years, and says to lengthen the horizon to see the measure fairly. The deeper
fix would be a terminal value credit for unused asset life, which the model does not
have.
