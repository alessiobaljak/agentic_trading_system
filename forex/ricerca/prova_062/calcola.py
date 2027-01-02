"""Prova 62: prezzi agli istanti della regola e motore del conto. I prezzi estratti stanno solo in forex/ricerca/dati/p062."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, '/home/user/agentic_trading_system')
from forex.ricerca import dati, spese
from forex.ricerca.coppie import INCROCI, PRINCIPALI, TUTTE

QUI = Path('/home/user/agentic_trading_system/forex/ricerca/prova_062')
PRIVATI = Path('/home/user/agentic_trading_system/forex/ricerca/dati/p062')
CAL = dati.calendario()
N = len(CAL)
COPPIE = PRINCIPALI + INCROCI
NY, LON = 'America/New_York', 'Europe/London'
CONTO = 10_000.0
BANCHE = {'BCE': 'Europe/Berlin', 'FED': NY, 'BOE': LON, 'BOJ': 'Asia/Tokyo', 'RBA': 'Australia/Sydney',
          'SNB': 'Europe/Zurich', 'RIKSBANK': 'Europe/Stockholm', 'NORGES': 'Europe/Oslo'}


def _utc(ore: int, minuti: int, fuso: str) -> pd.DatetimeIndex:
    return (CAL + pd.Timedelta(hours=ore, minutes=minuti)).tz_localize(fuso).tz_convert('UTC').tz_localize(None).as_unit('ns')


def estrai(coppia: str) -> dict:
    """Per ogni giorno di calendario: prezzo e ora di entrata (8:05 Londra, entro 5 minuti), di uscita (dalle 15:55 di New York) e chiusura."""
    m = dati.minuti(coppia)
    t = m.index.as_unit('ns').asi8
    o, c = m['o'].to_numpy(), m['c'].to_numpy()
    te, tx = _utc(8, 5, LON).asi8, _utc(15, 55, NY).asi8
    i = np.searchsorted(t, te)
    ok = (i < len(t)) & (t[np.minimum(i, len(t) - 1)] <= te + 300 * 10**9)
    ep = np.where(ok, o[np.minimum(i, len(t) - 1)], np.nan)
    et = np.where(ok, t[np.minimum(i, len(t) - 1)], te)
    j = np.searchsorted(t, tx)
    dopo = j < len(t)
    xp = np.where(dopo, o[np.minimum(j, len(t) - 1)], c[-1])
    xt = np.where(dopo, t[np.minimum(j, len(t) - 1)], t[-1])
    g = (pd.to_datetime(xt).tz_localize('UTC').tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
    xi = np.minimum(CAL.searchsorted(g), N - 1)
    chiusura = dati.giorni(coppia)['c'].reindex(CAL).ffill().bfill().to_numpy()
    return {'ep': ep, 'et': et.astype('int64'), 'xp': xp, 'xt': xt.astype('int64'), 'xi': xi.astype('int64'), 'c': chiusura}


def prezzi() -> dict:
    """Una coppia alla volta; il risultato si tiene in un file privato."""
    f = PRIVATI / 'estratti.npz'
    if not f.exists():
        tutto = {}
        for cp in COPPIE:
            for k, v in estrai(cp).items():
                tutto[f'{cp}|{k}'] = v
            dati._giorni.cache_clear()
        np.savez_compressed(f, **tutto)
    z = np.load(f)
    out = {}
    for k in z.files:
        cp, n = k.split('|')
        out.setdefault(cp, {})[n] = z[k]
    return out


def cambio(P: dict, coppia: str, quando: str) -> np.ndarray:
    """Dollari per un'unità della seconda valuta, per ogni giorno: quando = ep, xp o c."""
    v = coppia[3:]
    if v == 'USD':
        return np.ones(N)
    cp, inv = (v + 'USD', False) if v + 'USD' in TUTTE else ('USD' + v, True)
    x = P[cp][quando].copy()
    x = np.where(np.isnan(x), np.roll(P[cp]['c'], 1), x)
    return 1 / x if inv else x


_BC = None


def forti(istanti) -> np.ndarray:
    """Vero a non più di 5 minuti dalle ore fisse del README o da una riunione di banca centrale."""
    global _BC
    t = pd.DatetimeIndex(istanti).tz_localize('UTC')
    out = np.zeros(len(t), bool)

    def vicino(fuso, ore, minuti):
        x = t.tz_convert(fuso)
        return np.abs(x.hour * 60 + x.minute + x.second / 60 - (ore * 60 + minuti)) <= 5

    for h, mi in ((8, 30), (10, 0), (14, 0)):
        out |= vicino(NY, h, mi)
    anno = t.tz_convert(LON).year
    out |= vicino(LON, 7, 0) & (anno >= 2020)
    out |= vicino(LON, 9, 30) & (anno < 2020)
    out |= vicino(LON, 12, 0)
    nuova = t >= pd.Timestamp('2022-07-01', tz='UTC')
    out |= vicino('Europe/Berlin', 13, 45) & ~nuova
    out |= vicino('Europe/Berlin', 14, 15) & nuova
    if _BC is None:
        b = pd.read_csv('/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv')
        _BC = np.sort(np.array([pd.Timestamp(f'{r.data} {r.ora_locale}').tz_localize(BANCHE[r.banca]).tz_convert('UTC').value
                                for r in b.itertuples()], dtype='int64'))
    v = t.as_unit('ns').asi8
    i = np.searchsorted(_BC, v)
    for k in (i - 1, i):
        out |= np.abs(v - _BC[np.clip(k, 0, len(_BC) - 1)]) <= 300 * 10**9
    return out


_NOTTI = {}


def notti(coppia: str, lato: int) -> tuple:
    """(interesse totale per notte, sola parte del margine) per ogni giorno di calendario."""
    if (coppia, lato) not in _NOTTI:
        tot = spese.notte(coppia, CAL, lato)
        quante = np.where(CAL.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
        m = max(spese.MARGINE.get(coppia[:3], spese.MARGINE_BASE), spese.MARGINE.get(coppia[3:], spese.MARGINE_BASE))
        _NOTTI[coppia, lato] = (tot, -m / 360 * quante)
    return _NOTTI[coppia, lato]


def simula(P: dict, eventi: list, tenuta: int, doppia: float = 1.0) -> dict:
    """eventi: dizionari con k (numero della sorpresa), d (giorno di entrata), coppia, lato, quota, valuta."""
    per_giorno = {}
    saltate = []
    for e in eventi:
        if np.isnan(P[e['coppia']]['ep'][e['d']]):
            saltate.append(e)
        else:
            per_giorno.setdefault(e['d'], []).append(e)
    usate = sorted({e['coppia'] for e in eventi})
    cv = {cp: {q: cambio(P, cp, q) for q in ('ep', 'xp', 'c')} for cp in usate}
    # differenza e scarto a tutti gli istanti possibili
    diff, slip = {}, {}
    for cp in usate:
        for q in ('et', 'xt'):
            t = pd.to_datetime(P[cp][q])
            f = forti(t)
            diff[cp, q] = spese.differenza(cp, t, f) * doppia
            slip[cp, q] = spese.scarto(cp) * np.where(f, 3.0, 1.0)
    cassa, prima = CONTO, CONTO
    aperte, chiuse = [], []
    netto, conto = np.zeros(N), np.zeros(N)
    ridotte, leva_max = 0, 0.0
    for d in range(N):
        nuove = per_giorno.get(d, [])
        if nuove:
            gia = sum(p['N'] * P[p['coppia']]['c'][d - 1] / p['pin'] * cv[p['coppia']]['c'][d - 1] / p['cin'] for p in aperte) if d else 0.0
            voglia = sum(e['quota'] for e in nuove) * prima
            scala = 1.0
            if voglia > max(5 * prima - gia, 0) * (1 + 1e-9):
                scala = max(5 * prima - gia, 0) / voglia
                ridotte += 1
            leva_max = max(leva_max, (gia + voglia * scala) / prima)
            for e in nuove:
                if scala == 0:
                    continue
                cp = e['coppia']
                uscita = min(d + tenuta - 1, N - 1)
                aperte.append(dict(e, N=e['quota'] * prima * scala, E=prima, pin=P[cp]['ep'][d], tin=P[cp]['et'][d],
                                   cin=cv[cp]['ep'][d], u=uscita, xi=int(P[cp]['xi'][uscita]), nuovo=d, int_d=0.0, marg=0.0))
        escono = [p for p in aperte if p['xi'] == d]
        ordini = {}
        for p in aperte:
            if p['nuovo'] == d:
                ordini.setdefault((p['coppia'], p['tin']), [0.0, 0.0])[0 if p['lato'] > 0 else 1] += p['N']
        for p in escono:
            ordini.setdefault((p['coppia'], int(P[p['coppia']]['xt'][p['u']])), [0.0, 0.0])[1 if p['lato'] > 0 else 0] += p['N']

        def paga(cp, t):
            b, s = ordini[cp, t]
            return max(b - s, 0) / b if b else 0.0

        for p in aperte:
            if p['nuovo'] == d:
                cp = p['coppia']
                s = slip[cp, 'et'][d]
                if p['lato'] > 0:
                    p['din'] = diff[cp, 'et'][d] * paga(cp, p['tin'])
                    p['pin_s'] = p['pin'] * (1 + s)
                    p['pin_e'] = p['pin_s'] * (1 + p['din'])
                else:
                    p['din'] = 0.0
                    p['pin_s'] = p['pin_e'] = p['pin'] * (1 - s)
        for p in escono:
            cp, u = p['coppia'], p['u']
            pout, tout, s = P[cp]['xp'][u], int(P[cp]['xt'][u]), slip[cp, 'xt'][u]
            if p['lato'] > 0:
                ps = pe = pout * (1 - s)
                dout = 0.0
            else:
                ps = pout * (1 + s)
                dout = diff[cp, 'xt'][u] * paga(cp, tout)
                pe = ps * (1 + dout)
            conv = cv[cp]['xp'][u] / p['cin']
            lordo = p['lato'] * (pout / p['pin'] - 1) * conv
            con_scarto = p['lato'] * (ps / p['pin_s'] - 1) * conv
            tutto = p['lato'] * (pe / p['pin_e'] - 1) * conv
            cassa += p['N'] * tutto + p['int_d'] + p['marg']
            q = p['N'] / p['E']
            chiuse.append(dict(k=p['k'], coppia=cp, valuta=p['valuta'], lato=p['lato'], quota=q, d=p['nuovo'], xi=d,
                               entrata=pd.Timestamp(p['tin']), uscita=pd.Timestamp(tout), lordo=lordo * q,
                               differenza=(con_scarto - tutto) * q, scarto=(lordo - con_scarto) * q,
                               interessi=p['int_d'] / p['E'], margine=p['marg'] / p['E'],
                               netto=tutto * q + (p['int_d'] + p['marg']) / p['E'],
                               N=p['N'], E=p['E'], pin_e=p['pin_e'], cin=p['cin'], pe=pe, conv_x=cv[cp]['xp'][u], tin=p['tin'], tout=tout))
        aperte = [p for p in aperte if p['xi'] != d]
        valore = cassa
        for p in aperte:
            tot, marg = notti(p['coppia'], p['lato'])
            p['int_d'] += p['N'] * (tot[d] - marg[d])
            p['marg'] += p['N'] * marg[d]
            valore += p['N'] * p['lato'] * (P[p['coppia']]['c'][d] / p['pin_e'] - 1) * cv[p['coppia']]['c'][d] / p['cin'] + p['int_d'] + p['marg']
        netto[d] = valore / prima - 1
        conto[d] = prima = valore
    assert not aperte
    return {'serie': pd.Series(netto, index=CAL), 'conto': conto, 'op': pd.DataFrame(chiuse), 'saltate': saltate,
            'ridotte': ridotte, 'leva_max': leva_max, 'cv': cv}


def dentro_il_giorno(r: dict, P: dict) -> tuple:
    """La perdita peggiore rispetto alla sera prima, minuto per minuto (cambio in dollari della sera; interessi esclusi)."""
    griglia = np.zeros((N, 1440), dtype='float64')
    inizio = (CAL - pd.Timedelta(hours=7)).tz_localize(NY, ambiguous=True, nonexistent='shift_forward').tz_convert('UTC').tz_localize(None).as_unit('ns').asi8
    op = r['op']
    for cp, g in op.groupby('coppia'):
        m = dati.minuti(cp)
        t, c = m.index.as_unit('ns').asi8, m['c'].to_numpy()
        conv = r['cv'][cp]['c']
        chiusure = P[cp]['c']
        for p in g.itertuples():
            lato = p.lato
            finale = p.N * lato * (p.pe / p.pin_e - 1) * p.conv_x / p.cin
            for d in range(p.d, p.xi + 1):
                ore = inizio[d] + np.arange(1440) * 60 * 10**9
                i = np.searchsorted(t, ore, side='right') - 1
                v = p.N * lato * (c[i] / p.pin_e - 1) * conv[d] / p.cin
                base = 0.0 if d == p.d else p.N * lato * (chiusure[d - 1] / p.pin_e - 1) * conv[d - 1] / p.cin
                delta = np.where(t[i] >= inizio[d], v - base, 0.0)
                delta = np.where(ore < p.tin, 0.0, delta)
                delta = np.where(ore >= p.tout, finale - base, delta)
                griglia[d] += delta
        del m
    prima = np.concatenate([[CONTO], r['conto'][:-1]])
    rel = griglia.min(axis=1) / prima
    return float(rel.min()), CAL[int(rel.argmin())].date()
