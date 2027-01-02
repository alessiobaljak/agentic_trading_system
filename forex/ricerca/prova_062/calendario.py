"""Prova 62: lettura del calendario, segnale (sorprese) e controlli senza prezzi."""
from pathlib import Path
import numpy as np
import pandas as pd

FONTE = Path('/home/user/agentic_trading_system/forex/ricerca/dati/p061/tmp/scarico/cal_fino2024.csv.gz')
VOCI = {'USD': ['CPI m/m', 'Core CPI m/m'], 'EUR': ['CPI Flash Estimate y/y', 'Core CPI Flash Estimate y/y'],
        'GBP': ['CPI y/y', 'Core CPI y/y'], 'JPY': ['Tokyo Core CPI y/y', 'National Core CPI y/y'],
        'AUD': ['CPI q/q', 'Trimmed Mean CPI q/q'], 'NZD': ['CPI q/q'],
        'CAD': ['CPI m/m', 'Median CPI y/y', 'Trimmed CPI y/y'], 'CHF': ['CPI m/m']}


def numero(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s.astype(str).str.replace(r'[%KMBT,<>\s]', '', regex=True), errors='coerce')


def leggi() -> pd.DataFrame:
    d = pd.read_csv(FONTE, dtype=str)
    u = pd.to_datetime(d['utc'], utc=True, format='ISO8601')
    d['giorno'] = (u.dt.tz_convert('Asia/Tehran') + pd.Timedelta(hours=1)).dt.tz_localize(None).dt.normalize()
    return d[(d.giorno >= '2016-01-01') & (d.giorno <= '2024-12-31')]


def voci(d: pd.DataFrame) -> pd.DataFrame:
    m = np.zeros(len(d), bool)
    for v, nomi in VOCI.items():
        m |= ((d.Currency == v) & d.Event.isin(nomi)).to_numpy()
    x = d[m].copy()
    x['a'], x['f'] = numero(x.Actual), numero(x.Forecast)
    return x


def sorprese(d: pd.DataFrame) -> pd.DataFrame:
    """Una riga per valuta e giorno con somma dei segni non zero; c = vale anche per la versione C."""
    x = voci(d).dropna(subset=['a', 'f'])
    x['s'] = np.sign(x.a - x.f)
    g = x.groupby(['giorno', 'Currency']).s.agg(somma='sum', su=lambda s: int((s > 0).sum()), giu=lambda s: int((s < 0).sum())).reset_index()
    g = g[g.somma != 0].copy()
    g['verso'] = np.sign(g.somma).astype(int)
    una = g.Currency.isin(['NZD', 'CHF'])
    g['c'] = ((g.su == 0) | (g.giu == 0)) & (una | (g.su + g.giu >= 2))
    return g.rename(columns={'Currency': 'valuta'}).reset_index(drop=True)
