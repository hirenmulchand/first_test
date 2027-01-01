# -*- coding: utf-8 -*-
import openpyxl, json, io
wb = openpyxl.load_workbook('/tmp/claude-0/s/337423557486/scratchpad/bees/overarching.xlsx', data_only=True)

SECT = ['Retail','Offices','Hospitality','Industrial','Storage','Health','Education',
        'Emergency Services','Military','Community, arts & leisure']

# ---- Table B.3: consumption GWh by end use, fuel, sector --------------------
ws = wb['Table B.3']
rows = [r for r in ws.iter_rows(max_row=24, values_only=True)]
cons = {}          # enduse -> 'elec'/'nonelec' -> sector -> GWh
cur = None
for r in rows[2:]:
    if not r or r[0] == 'Total': 
        if r and r[0] == 'Total': break
        continue
    if r[0]: cur = str(r[0]).strip()
    fuel = (str(r[1]).strip() if r[1] else '')
    kind = 'elec' if fuel == 'Electricity' else 'nonelec'
    if not cur: continue
    d = cons.setdefault(cur, {'elec': {}, 'nonelec': {}})
    for j, s in enumerate(SECT):
        v = r[2 + j]
        v = v if isinstance(v, (int, float)) else 0
        d[kind][s] = d[kind].get(s, 0) + v

# ---- Table 4.4: national capex and GWh saved per measure type ---------------
ws = wb['Table 4.4']
cap = {}
for r in ws.iter_rows(max_row=30, values_only=True):
    if not r or not r[1] or not isinstance(r[1], str): continue
    name = r[1].strip()
    gwh, cost = r[5], r[6]
    if isinstance(gwh, (int, float)) and isinstance(cost, (int, float)) and gwh > 0:
        cap[name] = {'gwh': gwh, 'cost_k': cost, 'gbp_per_kwh_yr': (cost * 1000.0) / (gwh * 1e6)}

# ---- Table 4.5: GWh saved per measure type per sector -----------------------
ws = wb['Table 4.5']
sav = {}
for r in ws.iter_rows(max_row=30, values_only=True):
    if not r or not r[1] or not isinstance(r[1], str): continue
    name = r[1].strip()
    vals = {}
    any_num = False
    for j, s in enumerate(SECT):
        v = r[3 + j]
        if isinstance(v, (int, float)): vals[s] = v; any_num = True
        else: vals[s] = 0.0
    if any_num: sav[name] = vals

print('=== Derived capex, GBP per annual kWh saved (national, all sectors) ===')
for k in sorted(cap, key=lambda x: cap[x]['gbp_per_kwh_yr']):
    print('  %-42s £%.3f   (%s GWh, £%sm)' % (k, cap[k]['gbp_per_kwh_yr'], format(cap[k]['gwh'], ',.0f'), format(cap[k]['cost_k']/1000.0, ',.0f')))

# pools each measure type is measured against
POOL = {
 'Lighting':                            [('Lighting','elec')],
 'Ventilation':                         [('Fans','elec')],
 'Air conditioning and cooling':        [('Cooling & humidification','elec'),('Cooling & humidification','nonelec')],
 'Cooled storage':                      [('Cooled storage','elec')],
 'Building fabric':                     [('Heating','elec'),('Heating','nonelec')],
 'Space heating':                       [('Heating','elec'),('Heating','nonelec')],
 'Hot water':                           [('Hot water','elec'),('Hot water','nonelec')],
 'Small appliances':                    [('ICT equipment','elec'),('Small power','elec')],
 'Building services distribution systems': [('Other','elec'),('Other','nonelec')],
 'Building instrumentation and control':'ALL',
 'Carbon and Energy Management':        'ALL',
}
MINE = ['Retail','Offices','Hospitality','Industrial','Storage','Health','Education','Community, arts & leisure']

def pool_gwh(measure, s):
    p = POOL[measure]
    if p == 'ALL':
        return sum(cons[u][k].get(s,0) for u in cons for k in ('elec','nonelec'))
    return sum(cons[u][k].get(s,0) for (u,k) in p if u in cons)

print('\n=== Savings as a fraction of the end use attacked ===')
print('%-40s %s' % ('measure', ' '.join('%9s' % s[:9] for s in MINE)))
frac = {}
for m in POOL:
    if m not in sav: continue
    frac[m] = {}
    cells = []
    for s in MINE:
        pg = pool_gwh(m, s)
        f = (sav[m][s] / pg) if pg > 0 else None
        frac[m][s] = f
        cells.append('%9s' % ('--' if f is None else '%.1f%%' % (100*f)))
    print('%-40s %s' % (m[:40], ' '.join(cells)))

json.dump({'cons': cons, 'cap': cap, 'sav': sav, 'frac': frac},
          io.open('/tmp/claude-0/s/337423557486/scratchpad/bees_derived.json','w'), indent=1)
print('\nwritten bees_derived.json')
