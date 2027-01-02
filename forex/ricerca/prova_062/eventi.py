"""Prova 62: dalle sorprese alle operazioni."""
import numpy as np
import calendario
import calcola as K

CONTRO = {'EUR': 'EURUSD', 'GBP': 'GBPUSD', 'AUD': 'AUDUSD', 'NZD': 'NZDUSD', 'JPY': 'USDJPY', 'CAD': 'USDCAD', 'CHF': 'USDCHF'}


def sorprese():
    s = calendario.sorprese(calendario.leggi())
    s['d'] = K.CAL.searchsorted(s.giorno, side='right')
    return s[s.d < K.N]


def gruppo(s, solo_c=False):
    out = []
    for k, r in enumerate(s.itertuples()):
        if solo_c and not r.c:
            continue
        coppie = list(CONTRO.values()) if r.valuta == 'USD' else [CONTRO[r.valuta]]
        for cp in coppie:
            lato = r.verso if cp[:3] == r.valuta else -r.verso
            out.append(dict(k=k, d=int(r.d), coppia=cp, lato=int(lato), quota=1 / len(coppie), valuta=r.valuta))
    return out


def sola(s, cp):
    return [dict(k=k, d=int(r.d), coppia=cp, lato=int(r.verso if cp[:3] == r.valuta else -r.verso), quota=1.0, valuta=r.valuta)
            for k, r in enumerate(s.itertuples()) if r.valuta in (cp[:3], cp[3:])]
