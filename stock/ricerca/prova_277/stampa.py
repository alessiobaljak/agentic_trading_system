"""Riepilogo breve di risultati.json."""
import json
R = json.load(open('/home/user/agentic_trading_system/stock/ricerca/prova_277/risultati.json'))
for a in R['V1']['anni']:
    v1, v2, s = R['V1']['anni'][a], R['V2']['anni'][a], R['SPY']['anni'][a]
    print(a, *[f'{x:.3f}' for x in (v1['rendimento'], v2['rendimento'], s['rendimento'], v1['oltre_interessi_composto'], v2['oltre_interessi_composto'], v1['somma_oltre'], v2['somma_oltre'])])
for n in ('V1', 'V2', 'SPY'):
    v = R[n]
    print(n, {k: round(v[k], 4) for k in ('finale', 'totale', 'annuo', 'discesa', 'sharpe_oltre', 'spese', 'scambi')}, {k: round(z, 3) for k, z in v['dalla_prima_entrata'].items()}, v.get('nomi_per_anno'), v.get('anni_in_perdita_composti'))
for n in ('V1', 'V2'):
    v = R[n]; e = v['esame']
    print(n, 't', round(e['in_vigore']['t_robusto'], 3), 'neff', e['in_vigore']['giorni_efficaci'], 'p', round(e['in_vigore']['probabilita'], 3), 'sconto', e['esame']['sconto'],
          'spy', round(e['confronto_spy']['probabilita_di_battere_lo_spy'], 3), 'diff', v['differenza'], 'tronca', v['tronca'])
for x in R['info']:
    print(x['anno'], x['entrata'], x['quotate'], x['private_o_non_quotate'], x['comprate_v1'], x['comprate_v2'], x['universo_a_caso'])
for a, s in R['settori'].items():
    print(a, list(s.items())[:4])
print(R['V1']['uscite'])
