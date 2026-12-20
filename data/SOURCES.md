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

## Identified, not yet used

- **[Building Energy Efficiency Survey (BEES)](https://www.gov.uk/government/publications/building-energy-efficiency-survey-bees)** — DESNZ/DECC, England and Wales,
  2014–15 data, ten sectors. The correct UK replacement for the ComStock end-use
  splits, and the single most valuable remaining source. Published as PDF reports
  rather than machine-readable tables, so it needs extraction from the overarching
  report's Table 3.1 and Appendix B.
- **[ND-NEED](https://www.gov.uk/government/collections/non-domestic-buildings-energy-use-project)** — consumption and intensity by building use, updated far more
  recently than BEES, but carries no end-use breakdown.
- **[Fossil fuel price assumptions](https://www.gov.uk/government/collections/fossil-fuel-price-assumptions)** and the Green Book supplementary guidance — official
  projections to 2050 in real terms. These should replace the flat energy-inflation
  input, which is currently a single user-entered percentage.

## The gap no open dataset closed

Capex per annual kWh saved, incremental maintenance, and asset life, for every
measure except solar. These drive payback and IRR more strongly than anything the
sources above correct, and they remain unsourced guesses. UK measure costs sit in
commercial databases (BSRIA, SPONS, supplier quotes), not in open data. Treat the
capex column as the weakest part of the model regardless of how well sourced the
energy side becomes.
