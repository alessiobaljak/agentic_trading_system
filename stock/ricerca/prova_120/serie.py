"""Prova 120: carica le 20 serie dell'elenco (e il pool delle 98 per il controllo a elenco a caso) e ne fa i componenti del conto.
Legge solo file già salvati. Nessuno scarico. Contabilità come la 118 (`prova_118/prova.py`, `rendimento`)."""
import math
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g1
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.vault import taglia
from stock.ricerca.prova_118 import prova as P118

R = Path(__file__).resolve().parents[1]
INI_COMUNE = pd.Timestamp("2016-11-28")
FINE_SVIL = pd.Timestamp("2024-12-31")
INI_RIP, FIN_RIP = pd.Timestamp("2025-01-02"), pd.Timestamp("2026-12-11")
PRESTITO_116 = P118.PRESTITO_116

# n: (file 2016-2024, colonna, tipo)
S20 = {
    13: ("prova_013/risultati/serie_1.csv", "netto", "E"),
    19: ("prova_019/risultati/serie_nette.csv.gz", "VWAP|forma=singolo|soglia=0.75|uscita=rientro|verso=contro|LIMITE", "E"),
    20: ("prova_020/risultati/serie_nette.csv.gz", "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo", "C0"),
    22: ("prova_022/risultati/serie_nette.csv.gz", "RIACQUISTI||tenuta=63|quota=0.1|copertura=pari", "E"),
    34: ("prova_034/risultati/serie_nette.csv.gz", "B premio|R=10|positivo|lungo_o_fuori", "C0"),
    35: ("prova_035/risultati/serie_nette.csv.gz", "A IBS|QQQ|soglia=0.1|uscita=t+2", "C0"),
    36: ("prova_036/risultati/serie_nette.csv.gz", "V2_maggioranza_9_su_17", "C0"),
    40: ("prova_040/risultati/serie_nette.csv.gz", "X2_TLT", "C0"),
    41: ("prova_041/risultati/serie_nette.csv.gz", "V5_ordine_apertura_w36", "C0"),
    50: ("prova_050/risultati/serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori", "C0"),
    55: ("prova_055/risultati/rendimenti_giornalieri.csv", "1", "C0"),
    56: ("prova_056/risultati/rendimenti_giornalieri.csv", "4", "C0"),
    60: ("prova_060/risultati/rendimenti_giornalieri.csv", "V2", "C1"),
    62: ("prova_062/risultati/rendimenti_giornalieri.csv", "V2", "C1"),
    64: ("prova_064/risultati/rendimenti_giornalieri.csv", "V3", "C1"),
    69: ("prova_069/risultati/rendimenti_giornalieri_conto.csv", "V1", "C1"),
    85: ("prova_085/risultati/rendimenti_giornalieri_conto.csv", "V1", "C1"),
    88: ("prova_088/risultati/rendimenti_giornalieri.csv", "V3_sul_conto", "88"),
    96: ("prova_096/risultati/rendimenti_giornalieri.csv", "V4", "C0"),
    116: ("prova_116/risultati/rendimenti_giornalieri.csv", "V5", "C0"),
}
# 2025-2026 (solo riportato): file, colonna, come leggerla ('E' = già oltre i contanti, 'conto' = sul conto, 'x88' = oltre i contanti per la 88)
F26 = {
    13: ("prova_013/risultati/chiuso_2025_2026_serie.csv", "serie", "E"),
    19: ("prova_019/risultati/chiuso_serie_VWAP_075_rientro_limite.csv", "netto", "E"),
    20: ("prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto", "conto"),
    22: ("prova_022/risultati/chiuso_serie_RIACQUISTI_63_completa.csv", "netto", "E"),
    34: ("prova_034/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    35: ("prova_035/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    36: ("prova_036/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    40: ("prova_040/risultati/chiuso_giornaliero.csv", "X2_netto", "conto"),
    41: ("prova_041/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    50: ("prova_050/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    55: ("prova_055/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    56: ("prova_056/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    64: ("prova_064/risultati/chiuso_V3_2016_2026.csv", "netto", "conto"),
    69: ("prova_069/risultati/chiuso_V1_2016_2026.csv", "0", "conto"),
    85: ("prova_085/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    88: ("prova_088/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "E"),
    96: ("prova_096/risultati/chiuso_2025_2026_giornaliero.csv", "netto", "conto"),
    116: ("prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "conto", "conto"),
}
SENZA_2026 = (60, 62)   # nessuna serie giornaliera 2025-2026 salvata: la miscela del 2025-2026 si fa senza di loro

# valori di ELENCO_PROVE.md (Sharpe oltre i contanti, annuo sul conto, discesa) sul 2016-2024 di ogni serie
ATTESI = {13: (1.17, .105, -.091), 19: (.81, .041, -.020), 20: (.91, .099, -.133), 22: (.97, .072, -.059), 34: (1.08, .169, -.168),
          35: (.82, .110, -.132), 36: (.90, .145, -.195), 40: (.98, .165, -.227), 41: (.87, .137, -.200), 50: (.74, .103, -.169),
          55: (.77, .115, -.190), 56: (.74, .123, -.244), 60: (.86, .130, -.213), 62: (.78, .186, -.367), 64: (.83, .077, -.199),
          69: (.92, .220, -.443), 85: (.74, .117, -.268), 88: (1.00, .044, -.026), 96: (.91, .124, -.198), 116: (.79, .141, -.318)}


def leggi(f, col):
    d = pd.read_csv(R / f, index_col=0, parse_dates=True)
    return pd.to_numeric(d[col], errors="coerce")


def serie_2016_2024(n):
    f, col, t = S20[n]
    s = taglia(leggi(f, col)).dropna()
    return s[s.index >= "2016-01-01"]


def contanti_pieni(cal):
    """Contanti: fino al 2024 `contanti_giornalieri`; dal 2025 quelli del periodo chiuso (`chiuso_g1.contanti`, stessa formula, tassi fino a dicembre 2026)."""
    cal = pd.DatetimeIndex(cal)
    a = contanti_giornalieri(cal[cal <= FINE_SVIL])
    b = g1.contanti(cal[cal > FINE_SVIL]) if (cal > FINE_SVIL).any() else pd.Series(dtype=float)
    return pd.concat([x for x in (a, b) if len(x)])


def spy_pieno(cal):
    a = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"].astype(float).pct_change()
    a = taglia(a)
    b = pd.read_csv(DATI / "p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).pct_change()
    b = b[b.index > FINE_SVIL]
    return pd.concat([a, b]).reindex(pd.DatetimeIndex(cal))


def serie_piena(n):
    """Serie grezza 2016-2026 (per la lettura dei tipi come nel file della prova), con la parte 2025-2026 portata allo stesso formato."""
    s = serie_2016_2024(n)
    if n in F26 and n not in SENZA_2026:
        f, col, come = F26[n]
        b = leggi(f, col); b = b[(b.index >= INI_RIP) & (b.index <= FIN_RIP)].dropna()
        if n == 88:   # nel 2016-2024 la colonna è sul conto, nel 2025-2026 oltre i contanti: la si porta sul conto
            b = b + g1.contanti(b.index)
        s = pd.concat([s, b])
    return s


def componenti(n, s, cal, c, tipo=None, pos=None):
    """Componenti del conto di una serie sul calendario: conto (a leva 1), cassa, lunga, lorda, inside. s = serie nel formato del file 2016-2024."""
    tipo = tipo or S20[n][2]
    s = s.reindex(cal); pres = s.notna(); r = s.fillna(0.0)
    z = pd.Series(0.0, index=cal)
    inside = z
    if tipo == "E":
        conto = (r + c).where(pres, 0.0); cassa = c.where(pres, 0.0); lunga = z; lorda = pres.astype(float)
    elif tipo == "88":
        conto = r; cassa = c.where(pres, 0.0); lorda = ((r - c).abs() > 1e-12).where(pres, False).astype(float); lunga = z
    elif tipo == "C0":
        q = ((r != 0) & pres).astype(float)
        conto = r; cassa = z; lunga = q; lorda = q
        if pos is not None:   # 96, 116: quote di posizione (come la 118)
            q = pos.reindex(cal).fillna(0.0); lunga = q; lorda = q
            cassa = c * (1 - q).clip(lower=0)
            if n == 116:
                inside = (q - 1).clip(lower=0) * PRESTITO_116
    elif tipo == "C1":
        fermo = ((r - c).abs() < 1e-10) & pres
        conto = r; cassa = c.where(fermo, 0.0); q = (pres & ~fermo).astype(float); lunga = q; lorda = q
    else:
        raise ValueError(tipo)
    return {"conto": conto, "cassa": cassa, "lunga": lunga, "lorda": lorda, "inside": inside, "presente": pres}


def posizioni(n, cal, c=None, s=None):
    """Quote di posizione per 96 e 116; per il 2025-2026 della 96 (come la 118): quota = giorno non fermo; della 116 la colonna 'quota'."""
    if n == 96:
        p = taglia(pd.read_csv(R / "prova_096/risultati/posizioni.csv", index_col=0, parse_dates=True)).loc["2016-01-01":]
        q = (p["V4_SPY"] + p["V4_TLT"])
        if s is not None:
            b = s[s.index > FINE_SVIL]
            if len(b):
                fermo = ((b - c.reindex(b.index)).abs() < 1e-9)
                q = pd.concat([q, (~fermo).astype(float)])
        return q
    if n == 116:
        q = taglia(pd.read_csv(R / "prova_116/risultati/posizioni.csv", index_col=0, parse_dates=True))["V5_quota"].loc["2016-01-01":]
        b = pd.read_csv(R / F26[116][0], index_col=0, parse_dates=True)["quota"]
        return pd.concat([q, b[(b.index >= INI_RIP) & (b.index <= FIN_RIP)]])
    return None


def misura_serie_leva1(n, s, cal_s, c_s, spy, tipo=None):
    """Misure di una serie a leva 1 sulle sue giornate 2016-2024, come ELENCO_PROVE.md (E: serie + contanti; altro: serie)."""
    tipo = tipo or S20[n][2]
    xc = (s + c_s) if tipo == "E" else s
    return P118.valuta(xc, c_s, spy)
