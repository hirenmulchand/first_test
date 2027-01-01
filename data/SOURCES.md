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

## Still unsourced

BEES closed the capex gap this file previously called unclosable, by publishing
cost and saving side by side in table 4.4. What remains:

- Asset lives and maintenance rates for every measure.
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
