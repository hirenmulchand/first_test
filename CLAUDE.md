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

- **Every coefficient is a placeholder, not a quotation.** The capex rates,
  savings fractions, tariffs and load splits are illustrative figures chosen to be
  plausible for UK commercial sites, not values from a verified dataset. Do not
  present them as sourced, and do not add a figure to this file that implies a
  source it does not have.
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
