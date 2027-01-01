# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A single-file energy retrofit screening calculator for a UK site, aimed at a
portfolio company CFO. `index.html` is the whole application: no build step, no
package manager, no dependencies beyond two Google Fonts stylesheets. Open the
file directly in a browser, or publish it as a Claude artifact.

There are no tests and no lint config. To check a change, open the file and read
the console; the page logs nothing on success, so any console output is a fault.

## Architecture

All logic lives in one `<script>` at the foot of `index.html`, in four layers:

1. **Reference data** — `REGIONS`, `SECTORS`, `MEASURES`, `STATE`. `MEASURES` is
   the spine: each entry names the end-use pools it attacks, the fraction of the
   pool it removes, capex as £ per annual kWh saved, and asset life. Solar and
   heat pumps carry `special` flags and are handled by their own branches.
2. **`compute()`** — the model. Spend is converted to kWh via tariff, apportioned
   across end uses, then measures are applied **in array order against a mutable
   `pool` object**. This sequencing is the whole point: each measure sees the load
   the previous one left behind, which is what stops savings being double-counted.
   Reordering `MEASURES` changes the answer. Solar must stay last so it is sized
   against reduced demand; heat pumps must precede it because they add electrical
   load that solar can then offset.
3. **Finance helpers** — `npv`, `irr` (bisection, returns `null` without a sign
   change), `simplePayback`, `discountedPayback`. `flowsFor()` builds the cash
   flow series and is where escalation, solar degradation, mid-life inverter spend
   and end-of-life replacement are applied.
4. **`render()` and the `build*()` functions** — DOM only. `render()` recomputes
   from scratch on every input event; nothing is cached or incrementally updated.

## Conventions that matter

- **Know which coefficients are sourced and which are not.** `data/SOURCES.md` and
  `data/sourced-assumptions.json` record provenance, licence and caveats; keep them
  in step with any change here.
  - *Sourced*: `SECTORS` load splits and `elecShare` (BEES table B.3), every
    `frac` and `capexRate` in `MEASURES` (BEES tables 4.5 and 4.4), tariffs
    (`TARIFF`, DESNZ QEP 3.4.2, by consumption band), solar yields (`REGIONS`,
    PVGIS 5.3), heat pump SCOP (Electrification of Heat).
  - *Placeholders*: asset lives, maintenance rates, the `compressed` measure,
    solar `£/kWp`, heat pump capex. A measure with no `bees` property is
    unsourced and the UI marks it so.
  The BEES data block in `index.html` is **generated**, not hand-written: edit
  `data/extract_bees.py` and `data/derive_bees.py` and regenerate rather than
  retyping numbers into the page.
  Do not present a placeholder as sourced, and do not add a figure that implies a
  source it does not have. When you do source one, add it to the data files and to
  the "Sourced" paragraph in the page footer.
- **Tariffs resolve by consumption band, not by a flat rate.** `resolveBand()` picks
  the band whose own price implies a consumption falling inside that band, because
  price and consumption are mutually dependent. Gas prices are *not* monotonic
  across bands in the current release, so never shortcut this to "take the
  cheapest". `STATE.tariffAuto` false hands the fields back to the user.
- **Savings fractions are per sector, capex rates are national.** `MEASURES[].frac`
  is an object keyed by sector, because BEES reports abatement by sector; read it
  through `effFrac(m, sectorKey)`, never directly. `capexRate` is a single national
  average. Changing sector clears any coefficient overrides, since an override
  typed against one sector means nothing in another.
- **`pools: "ALL"`** marks a whole-site measure (BMS, carbon management) that
  attacks every remaining end use in both fuels. Those must stay last among the
  efficiency measures in `MEASURES`, after the specific ones have cut the load
  they would otherwise claim against.
- **Grants are never auto-applied.** The grant panel lists UK programmes with
  their eligibility caveats as reference text only; the model applies nothing the
  user has not typed in. Do not add automatic grant eligibility logic without real
  scheme data.
- The model is **pre-tax** throughout — no capital allowances, no financing cost.
- Heat pumps are allowed to produce a **negative** saving when the electricity-to-gas
  price ratio is wide. That is a real result; do not clamp it to zero.
- Colours come from the CSS custom properties in `:root`, redefined under both
  `@media (prefers-color-scheme: dark)` and `:root[data-theme="dark"]`. Style
  through the tokens, never with raw hex in a rule. The two chart series use the
  validated blue/orange pair and carry direct end labels rather than a legend.
