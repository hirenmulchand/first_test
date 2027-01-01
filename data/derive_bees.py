# -*- coding: utf-8 -*-
import json, io
d = json.load(io.open('/tmp/claude-0/s/337423557486/scratchpad/bees_derived.json'))
cons, cap, sav = d['cons'], d['cap'], d['sav']
ALL10 = ['Retail','Offices','Hospitality','Industrial','Storage','Health','Education',
         'Emergency Services','Military','Community, arts & leisure']
MINE = [('retail','Retail','Retail'), ('office','Offices','Offices'),
        ('hospitality','Hospitality','Hospitality'), ('industrial','Industrial','Industrial'),
        ('storage','Storage','Warehouse & storage'), ('health','Health','Health'),
        ('education','Education','Education'), ('leisure','Community, arts & leisure','Community, arts & leisure')]
POOL = {
 'Lighting': [('Lighting','elec')],
 'Ventilation': [('Fans','elec')],
 'Air conditioning and cooling': [('Cooling & humidification','elec'),('Cooling & humidification','nonelec')],
 'Cooled storage': [('Cooled storage','elec')],
 'Building fabric': [('Heating','elec'),('Heating','nonelec')],
 'Space heating': [('Heating','elec'),('Heating','nonelec')],
 'Hot water': [('Hot water','elec'),('Hot water','nonelec')],
 'Small appliances': [('ICT equipment','elec'),('Small power','elec')],
 'Building services distribution systems': [('Other','elec'),('Other','nonelec')],
 'Building instrumentation and control': 'ALL',
 'Carbon and Energy Management': 'ALL',
}
def pool_gwh(m, s):
    p = POOL[m]
    if p == 'ALL': return sum(cons[u][k].get(s,0) for u in cons for k in ('elec','nonelec'))
    return sum(cons[u][k].get(s,0) for (u,k) in p if u in cons)

MIN_POOL, MAX_FRAC = 100.0, 0.90
out_frac, notes = {}, []
for m in POOL:
    if m not in sav: continue
    natS = sum(sav[m][s] for s in ALL10)
    natP = sum(pool_gwh(m, s) for s in ALL10)
    nat = natS / natP if natP > 0 else 0.0
    out_frac[m] = {'_national': round(nat, 4)}
    for key, bees, _lab in MINE:
        pg, sv = pool_gwh(m, bees), sav[m][bees]
        f = sv / pg if pg > 0 else None
        if f is None or pg < MIN_POOL or f > MAX_FRAC:
            notes.append('%s / %s: pool %.0f GWh, raw %s -> national %.1f%%'
                         % (m, bees, pg, ('n/a' if f is None else '%.0f%%' % (100*f)), 100*nat))
            out_frac[m][key] = round(nat, 4)
        else:
            out_frac[m][key] = round(f, 4)

print('=== substituted cells (denominator < %d GWh or fraction > %d%%) ===' % (MIN_POOL, MAX_FRAC*100))
for n in notes: print('   ', n)

# sector end-use shares
ORDER = ['Lighting','Cooling & humidification','Fans','Cooled storage','ICT equipment',
         'Small power','Catering','Other','Heating','Hot water']
sectors = {}
for key, bees, lab in MINE:
    e = {u: cons[u]['elec'].get(bees,0) for u in ORDER if u in cons}
    g = {u: cons[u]['nonelec'].get(bees,0) for u in ORDER if u in cons}
    te, tg = sum(e.values()), sum(g.values())
    sectors[key] = {'name': lab, 'bees': bees, 'total_gwh': round(te+tg,1),
        'elecShare': round(100*te/(te+tg), 1),
        'elec': {u: round(v/te, 4) for u,v in e.items() if v > 0},
        'gas':  {u: round(v/tg, 4) for u,v in g.items() if v > 0}}
print('\n=== sector electricity share of site energy (BEES) ===')
for k,v in sectors.items(): print('   %-28s %5.1f%%   (%s GWh stock)' % (v['name'], v['elecShare'], format(v['total_gwh'],',.0f')))

json.dump({'sectors': sectors, 'frac': out_frac,
           'capex': {m: round(cap[m]['gbp_per_kwh_yr'], 3) for m in cap}},
          io.open('/tmp/claude-0/s/337423557486/scratchpad/bees_final.json','w'), indent=1)
print('\nwritten bees_final.json')
