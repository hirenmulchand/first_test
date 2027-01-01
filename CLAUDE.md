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
2. **`compute()`** — the model. Spend is converted to kWh via tariff and
   apportioned across end uses into a `baseline` object, which is copied to a
   mutable `pool`. Each efficiency measure takes its fraction of the **`baseline`**
   end use — not of the depleted `pool` — because BEES already netted its measures
   against one another, so re-sequencing them would discount the same interaction
   twice. The cut is still removed from `pool`, and capped at what `pool` holds,
   with the shortfall returned as `unmet` so the UI can warn. `pool` therefore still
   governs ordering for the two special measures: solar must stay last so it is
   sized against reduced demand, and heat pumps must precede it because they add
   electrical load that solar can then offset.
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
    Asset lives are Salix PSDS Phase 4 persistence factors (the `salix` property
    names the row taken), which is the same source BEES used for its own lifetimes.
    Three measures Salix omits carry a `lifeSrc` instead: `coldstore` 10 yr (EIA
    Appendix C walk-in refrigeration compressor life, the reading DOE's Scout also
    makes), `appliances` 9 yr (LBNL 2020 via Scout's "office equipment"), and
    `compressed` 10.26 yr, which is Salix's variable speed drive factor standing in
    because nothing covers compressed air — a mapping, and labelled so in the UI.
    `carbonmgmt` 7 yr is a *persistence* figure, not an equipment life: DNV GL's
    Kaplan-Meier survival analysis of 252 energy management activities for Energy
    Trust of Oregon (2020). Every measure now has a sourced life.
    Solar maintenance is NREL ATB 2025, held as a ratio of O&M to capex so no
    exchange rate enters the model. Other `maintRate` values carry a `maintSrc`
    saying where they came from: `eia` is a **sourced zero** — EIA's buildings
    equipment report holds maintenance constant across efficiency levels in every
    commercial table, so a like-for-like upgrade adds none; `eia-lamp` is lighting,
    zero because EIA counts lamp replacement as maintenance and this model already
    charges it as end-of-life capex; `eia-delta` is the heat pump, 1.12%, the
    genuine difference between heat pump and gas boiler servicing; `passive` is
    insulation and pipework. **Do not "fix" a zero `maintRate` that has a
    `maintSrc`** — it is a finding, not a gap.
  - *Placeholders*: `maintRate` for `bms`, `carbonmgmt` and `compressed`, which have
    no `maintSrc` and which EIA does not cover; the `compressed` measure's saving;
    solar `£/kWp`; heat pump capex. A measure with no `bees` property has an unsourced saving, and one
    with neither `salix` nor `lifeSrc` an unsourced life; the UI marks both.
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
  attacks every end use in both fuels. Their saving is still a share of baseline,
  so order no longer changes what they claim — but it does decide who gets capped
  when the pool runs dry, so keep them last among the efficiency measures.
- **Grants are never auto-applied.** The grant panel lists UK programmes with
  their eligibility caveats as reference text only; the model applies nothing the
  user has not typed in. Do not add automatic grant eligibility logic without real
  scheme data.
- **No residual value.** When an asset's life ends inside the horizon the model
  rebuys at full cost and credits nothing for the life left over at the end. A
  measure whose life divides the horizon badly is therefore penalised, and a
  *longer* life can read worse than a shorter one — lengthening `carbonmgmt` from
  5 to 7 years moved the industrial all-measures IRR from −5.1% to −5.3%, because
  the rebuy moved into year 15. `render()` flags this per measure when the last
  replacement lands in the final two years. Do not treat that as a bug to patch by
  clamping; the honest fix is a terminal value credit, which the model lacks.
- The model is **pre-tax** throughout — no capital allowances, no financing cost.
- Heat pumps are allowed to produce a **negative** saving when the electricity-to-gas
  price ratio is wide. That is a real result; do not clamp it to zero.
- Colours come from the CSS custom properties in `:root`, redefined under both
  `@media (prefers-color-scheme: dark)` and `:root[data-theme="dark"]`. Style
  through the tokens, never with raw hex in a rule. The two chart series use the
  validated blue/orange pair and carry direct end labels rather than a legend.
