"""Il programma che impara (prova 87): pesi e segni dei flussi decisi solo dai dati degli anni gia' finiti.

Per ogni anno da scambiare, una regressione lineare con freno (`FRENO`), rifatta una volta sola all'inizio dell'anno, su tutti gli anni prima dal 2006:
  risposta   la somma dei rendimenti dei 21 giorni dopo di ogni coppia, divisi per l'oscillazione, ai cambi ufficiali della Banca centrale europea (14:15 di Francoforte)
  ingressi   i flussi dei tre gruppi di fondi (Europa comprata dagli americani, America comprata dagli europei, Cina comprata dagli americani) su sei finestre, 5-126 giorni,
             come si conoscevano alle 8:05 di Londra di quel giorno
  coppie     tutte insieme, con gli stessi pesi: Europa su tutte le coppie dell'euro e del suo blocco, America solo dove c'e' il dollaro, Cina su australiano, neozelandese e canadese
Nessun segno e' scritto a mano. La previsione si divide per la sua oscillazione negli anni di addestramento."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_087 import base, segnali as s

CINA = ["FXI", "MCHI", "GXC"]
# coppia come si scambia -> (valuta lunga, valuta corta, gruppi di fondi che la riguardano); il lato e' quello della coppia scritta "valuta contro l'altra"
COPPIE = {"EURUSD": ("EUR", None, "EA"), "GBPUSD": ("GBP", None, "EA"), "USDSEK": ("SEK", None, "EA"), "USDNOK": ("NOK", None, "EA"), "EURAUD": ("EUR", "AUD", "E"), "EURCAD": ("EUR", "CAD", "E"),
          "EURJPY": ("EUR", "JPY", "E"), "EURNZD": ("EUR", "NZD", "E"), "AUDUSD": ("AUD", None, "C"), "NZDUSD": ("NZD", None, "C"), "USDCAD": ("CAD", None, "C")}
FRENO, AVANTI, DAL, FINESTRE = 1e5, 21, 2006, s.FINESTRE


def _flussi(giorni: pd.DatetimeIndex) -> dict:
    """(gruppo, finestra) -> somma degli ultimi giorni portata alla stessa scala, nota alle 8:05 di Londra, tagliata a 3."""
    z = {"E": s.tipico(s.EUROPA), "A": s.tipico(s.AMERICA), "C": s.tipico(CINA)}; out = {}
    for g, x in z.items():
        for h in FINESTRE: out[g, h] = base.noti((x.rolling(h, min_periods=max(1, h // 2)).sum() / (1.5 * h ** .5)).dropna(), giorni).clip(-3, 3).fillna(0)
    return out


def _tabella(f: dict, riguarda: str) -> np.ndarray:
    """Una colonna per gruppo e finestra; zero dove il gruppo non riguarda la coppia."""
    return np.column_stack([v.to_numpy() * (1.0 if g in riguarda else 0.0) for (g, h), v in f.items()])


def previsioni() -> pd.DataFrame:
    """Giorno di calendario() -> previsione per coppia (positiva = compra la coppia scritta), in oscillazioni tipiche della previsione."""
    p = base.bce().ffill(limit=3); rb = (p.shift(-1) / p - 1).loc[f"{DAL}":].fillna(0); fb = _flussi(rb.index); X, Y = {}, {}
    for c, (a, b, r) in COPPIE.items():
        y = rb[a] - (rb[b] if b else 0); y = (y / y.rolling(120, min_periods=40).std().shift(2).bfill()).replace([np.inf, -np.inf], 0).clip(-5, 5).fillna(0)
        X[c], Y[c] = _tabella(fb, r), (y.rolling(AVANTI).sum().shift(-AVANTI + 1) / AVANTI ** .5).to_numpy()
    g = ar.calendario(); fg = _flussi(g); out = pd.DataFrame(0.0, index=g, columns=list(COPPIE))
    for anno in range(g[0].year, g[-1].year + 1):
        tr = np.asarray(rb.index < pd.Timestamp(f"{anno}-01-01") - pd.Timedelta(days=int(AVANTI * 1.6) + 5)); A = np.vstack([X[c][tr] for c in COPPIE]); B = np.concatenate([Y[c][tr] for c in COPPIE]); ok = ~np.isnan(B); A, B = A[ok], B[ok]
        w = np.linalg.solve(A.T @ A + FRENO * np.eye(A.shape[1]), A.T @ B); scala = (A @ w).std(); q = np.asarray(g.year == anno)
        for c, (_, _, r) in COPPIE.items(): out.loc[q, c] = (_tabella(fg, r)[q] @ w) / scala * (-1 if c.startswith("USD") else 1)
    return out
