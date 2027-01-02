"""Prova 62: tutte le versioni e le coppie da sole. Scrive serie, operazioni, registro delle varianti e un riassunto in dati/p062."""
import csv
import json
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import calcola as K
import eventi as E
from forex.ricerca import esame

CAMPI = ['ora_utc', 'versione', 'cosa', 'regola', 'operazioni', 'sharpe', 't_robusto', 'probabilita', 'rendimento_annuo', 'discesa', 'esito']
VERSIONI = {'A': (5, False), 'B': (20, False), 'C': (5, True)}


def registra(versione, cosa, regola, n, e=None, esito=''):
    f = K.QUI / 'varianti.csv'
    nuovo = not f.exists()
    with f.open('a', newline='') as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(CAMPI)
        x = [round(e[c], 4) for c in ('sharpe', 't_robusto', 'probabilita', 'rendimento_annuo', 'discesa_max')] if e else [''] * 5
        w.writerow([datetime.now(timezone.utc).isoformat(timespec='seconds'), versione, cosa, regola, n, *x, e['scritta'] if e else esito])


def misure(r, s):
    op = r['op']
    anni = len(K.CAL) / 260
    op['sorpresa_valuta'] = op.valuta
    per_k = op.groupby('k')[['quota', 'lordo', 'netto']].sum()
    slitt = op[op.uscita > (K.CAL[op.xi].tz_localize(None) + pd.Timedelta('23:59:59'))]
    ora_ny = pd.DatetimeIndex(op.uscita).tz_localize('UTC').tz_convert('America/New_York')
    tardi = op[(ora_ny.hour * 60 + ora_ny.minute) > 16 * 60]
    aperto = float((op.quota * (op.xi - op.d)).sum() / len(K.CAL))
    voci = ['lordo', 'differenza', 'scarto', 'interessi', 'margine', 'netto']
    return {
        'operazioni_per_coppia': int(len(op)), 'sorprese_giocate': int(op.k.nunique()), 'quota_media_aperta': aperto,
        'totali_in_frazione': {c: float(op[c].sum()) for c in voci},
        'l_anno': {c: float(op[c].sum() / anni) for c in voci},
        'interessi_pagati': float(op.interessi[op.interessi < 0].sum()), 'interessi_incassati': float(op.interessi[op.interessi > 0].sum()),
        'per_sorpresa_sul_conto': {c: float(per_k[c].mean()) for c in ('lordo', 'netto')},
        'per_unita_di_valore': {c: float(op[c].sum() / op.quota.sum()) for c in ('lordo', 'netto')},
        'sorprese_in_guadagno_su_100': float((per_k.netto > 0).mean() * 100),
        'per_valuta_della_sorpresa': op.groupby('valuta').netto.sum().round(5).to_dict(),
        'lordo_per_valuta': op.groupby('valuta').lordo.sum().round(5).to_dict(),
        'per_coppia': op.groupby('coppia').netto.sum().round(5).to_dict(),
        'saltate_senza_prezzo': len(r['saltate']), 'volte_ridotte': r['ridotte'], 'leva_massima': r['leva_max'],
        'uscite_tardi': int(len(tardi)), 'netto_uscite_tardi': float(tardi.netto.sum()),
        'chiuse_alla_fine_dei_dati': int((op.xi == K.N - 1).sum()),
    }


def giorni_brutti(x):
    return {g: float(x.get(pd.Timestamp(g), np.nan)) for g in ('2016-10-07', '2019-01-03', '2024-08-05')} | {
        'peggiore': float(x.min()), 'quando': str(x.idxmin().date()), 'migliore': float(x.max())}


def main():
    P = K.prezzi()
    s = E.sorprese()
    risultati, fuori = {}, {}
    for v, (tenuta, solo_c) in VERSIONI.items():
        try:
            risultati[v] = K.simula(P, E.gruppo(s, solo_c), tenuta)
        except Exception as err:
            registra(v, 'gruppo', f'{tenuta} giorni', 0, esito=f'errore: {type(err).__name__}')
            raise
    sh = [esame.sharpe(r['serie']) for r in risultati.values()]
    for v, r in risultati.items():
        tenuta, solo_c = VERSIONI[v]
        e = esame.esame(r['serie'], sh)
        m = misure(r, s)
        registra(v, 'gruppo di 7', f'{tenuta} giorni' + (', solo concordi' if solo_c else ''), m['operazioni_per_coppia'], e)
        r['serie'].rename_axis('giorno').rename('netto').to_csv(K.QUI / f'serie_{v}.csv', float_format='%.9f')
        o = r['op'].sort_values(['entrata', 'coppia'])
        o[['entrata', 'uscita', 'coppia', 'lato', 'quota', 'lordo', 'differenza', 'scarto', 'interessi', 'margine', 'netto']].to_csv(
            K.QUI / f'operazioni_{v}.csv.gz', index=False, float_format='%.8f', compression='gzip')
        doppia = K.simula(P, E.gruppo(s, solo_c), tenuta, doppia=2.0)
        ed = esame.esame(doppia['serie'], sh)
        fuori[v] = {'esame': e, 'misure': m, 'giorni': giorni_brutti(r['serie']),
                    'differenza_doppia': {k: ed[k] for k in ('rendimento_annuo', 'sharpe', 't_robusto', 'scritta', 'per_anno')},
                    'dentro_il_giorno': K.dentro_il_giorno(r, P), 'conto_finale': float(r['conto'][-1])}
    sole = {}
    for cp in K.COPPIE:
        try:
            sole[cp] = K.simula(P, E.sola(s, cp), 5)
        except Exception as err:
            registra('A', cp, '5 giorni, coppia da sola', 0, esito=f'errore: {type(err).__name__}')
            raise
    shc = [esame.sharpe(r['serie']) for r in sole.values()]
    righe = []
    for cp, r in sole.items():
        e = esame.esame(r['serie'], shc)
        m = misure(r, s)
        registra('A', cp, '5 giorni, coppia da sola', m['operazioni_per_coppia'], e)
        righe.append({'coppia': cp, 'operazioni': m['operazioni_per_coppia'], 'rendimento_annuo': e['rendimento_annuo'], 'discesa': e['discesa_max'],
                      'sharpe': e['sharpe'], 't_robusto': e['t_robusto'], 'probabilita': e['probabilita'], 'mesi_in_guadagno': e['mesi_in_guadagno'],
                      'anni_in_perdita': len(e['anni_in_perdita']), **{c + '_l_anno': m['l_anno'][c] for c in ('lordo', 'differenza', 'scarto', 'interessi', 'margine')},
                      'ridotte': m['volte_ridotte'], 'esame': e['scritta'], **{f'anno_{a}': v for a, v in e['per_anno'].items()},
                      **{f'gruppo_{v}_netto': fuori[v]['misure']['per_coppia'].get(cp, '') for v in VERSIONI}})
    pd.DataFrame(righe).to_csv(K.QUI / 'per_coppia.csv', index=False, float_format='%.6f')
    pd.DataFrame({cp: r['serie'] for cp, r in sole.items()}).rename_axis('giorno').to_csv(
        K.QUI / 'serie_coppie_A.csv.gz', float_format='%.9f', compression='gzip')
    (K.PRIVATI / 'riassunto.json').write_text(json.dumps(fuori, indent=1, default=str))
    for v, f in fuori.items():
        print(v, f['esame']['scritta'], 'rend %.4f sharpe %.2f mesi %.1f' % (f['esame']['rendimento_annuo'], f['esame']['sharpe'], f['esame']['mesi_in_guadagno']))
    t = pd.DataFrame(righe)
    print('coppie in guadagno', int((t.rendimento_annuo > 0).sum()), 'passano', int((t.esame == 'esame intero: passa').sum()))


if __name__ == '__main__':
    main()
