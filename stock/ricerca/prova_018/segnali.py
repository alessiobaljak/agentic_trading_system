"""I 37 segnali della prova 18 (regole: REGOLE.md; letture chiuse in VERIFICA.md). Ognuno usa solo dati fino alla chiusura di t.
Un segnale e' una funzione f(pann) -> matrice T x N (NaN dove non c'e'); piu' grande = piu' da comprare."""
from __future__ import annotations

import numpy as np
import pandas as pd

from stock.ricerca.prova_018.fabbrica import Pannello, _giorni_dopo, _pulisci, _roll


def _r(p: Pannello) -> np.ndarray:
    return p.r()


def _n(p: Pannello) -> np.ndarray:          # notte: apertura(t) / chiusura(t-1) - 1
    out = np.full_like(p.C, np.nan)
    out[1:] = p.O[1:] / p.C[:-1] - 1
    return out


def _g(p: Pannello) -> np.ndarray:          # giorno: chiusura(t) / apertura(t) - 1
    return p.C / p.O - 1


def rimbalzo(K):
    return lambda p: -_roll(_r(p), K, "sum")


def tendenza(K, S):
    # somma di r da t-K a t-S, estremi compresi: K-S+1 termini
    return lambda p: _giorni_dopo(_roll(_r(p), K - S + 1, "sum"), S)


def notte(K):
    return lambda p: _roll(_n(p), K, "mean")


def giorno(K):
    return lambda p: -_roll(_g(p), K, "mean")


def notte_meno_giorno(K):
    return lambda p: _roll(_n(p), K, "mean") - _roll(_g(p), K, "mean")


def vol_bassa(K):
    return lambda p: -_roll(_r(p), K, "std")


def lotteria(K):
    return lambda p: -_roll(_r(p), K, "max")


def asimmetria(K):
    return lambda p: -_roll(_r(p), K, "skew")


def _media_precedente(p: Pannello, K: int) -> np.ndarray:
    m = _giorni_dopo(_roll(p.V, K, "mean"), 1)          # da t-K a t-1
    return np.where(m > 0, m, np.nan)


def volume_insolito(K_num):
    def f(p):
        num = p.V if K_num == 1 else _roll(p.V, K_num, "mean")
        segno = np.where(_r(p) > 0, 1.0, -1.0)
        return _pulisci(num / _media_precedente(p, 63) * segno)
    return f


def salto(segno):
    return lambda p: segno * _n(p)


def dal_massimo(K):
    return lambda p: p.C / _roll(p.C, K, "max")


def stagione_mese(p: Pannello) -> np.ndarray:
    """Media di r nello stesso mese di calendario degli anni prima (solo mesi finiti); servono almeno 2 anni con 10 giorni validi."""
    r = _r(p)
    ok = np.isfinite(r)
    anno, mese = p.date.year.to_numpy(), p.date.month.to_numpy()
    out = np.full_like(r, np.nan)
    somma, conta, anni = {}, {}, {}
    for m in range(1, 13):
        somma[m] = np.zeros(r.shape[1]); conta[m] = np.zeros(r.shape[1]); anni[m] = np.zeros(r.shape[1])
    for a in range(anno.min(), anno.max() + 1):
        for m in range(1, 13):
            righe = np.flatnonzero((anno == a) & (mese == m))
            if len(righe) == 0:
                continue
            # il segnale di questo mese usa gli anni PRIMA
            valido = anni[m] >= 2
            media = np.where(valido & (conta[m] > 0), somma[m] / np.where(conta[m] > 0, conta[m], 1), np.nan)
            out[righe] = media
            s = np.where(ok[righe], r[righe], 0.0).sum(0)
            c = ok[righe].sum(0)
            somma[m] += s; conta[m] += c; anni[m] += (c >= 10)
    return out


def stagione_giorno_settimana(p: Pannello) -> np.ndarray:
    """Media di r sulle ultime 52 occorrenze dello stesso giorno della settimana (t compreso), almeno 40 valide."""
    r = pd.DataFrame(_r(p))
    gs = p.date.dayofweek.to_numpy()
    out = np.full(r.shape, np.nan)
    for w in range(5):
        righe = np.flatnonzero(gs == w)
        out[righe] = r.iloc[righe].rolling(52, min_periods=40).mean().to_numpy()
    return out


def beta_basso(p: Pannello) -> np.ndarray:
    rs = pd.Series(np.concatenate([[np.nan], p.spy[1:] / p.spy[:-1] - 1]))
    cov = pd.DataFrame(_r(p)).rolling(252, min_periods=252).cov(rs).to_numpy()
    var = rs.rolling(252, min_periods=252).var().to_numpy()[:, None]
    return -cov / var


def _pct(x: np.ndarray, p: Pannello) -> np.ndarray:
    return pd.DataFrame(np.where(p.ammessi, x, np.nan)).rank(axis=1, pct=True).to_numpy()


def combinazione(p: Pannello) -> np.ndarray:
    a, b, c = (_pct(rimbalzo(5)(p), p), _pct(tendenza(252, 21)(p), p), _pct(vol_bassa(63)(p), p))
    return (a + b + c) / 3          # NaN se manca uno dei tre


def tutti() -> dict:
    """{nome: (famiglia, funzione)}: 37 segnali in 12 famiglie, nell'ordine delle regole."""
    s = {}
    for K in (1, 2, 3, 5, 10):
        s[f"1 rimbalzo K{K}"] = (1, rimbalzo(K))
    for K, S in ((21, 0), (63, 0), (126, 21), (252, 21)):
        s[f"2 tendenza K{K} S{S}"] = (2, tendenza(K, S))
    for K in (5, 21, 63, 252):
        s[f"3 notte K{K}"] = (3, notte(K))
        s[f"3 giorno K{K}"] = (3, giorno(K))
        s[f"3 notte meno giorno K{K}"] = (3, notte_meno_giorno(K))
    for K in (21, 63):
        s[f"4 vol bassa K{K}"] = (4, vol_bassa(K))
    for K in (21, 63):
        s[f"5 lotteria K{K}"] = (5, lotteria(K))
    for K in (63, 252):
        s[f"6 asimmetria K{K}"] = (6, asimmetria(K))
    s["7 volume insolito 1g"] = (7, volume_insolito(1))
    s["7 volume insolito 5g"] = (7, volume_insolito(5))
    s["8 salto rimbalzo"] = (8, salto(-1))
    s["8 salto continuazione"] = (8, salto(+1))
    for K in (63, 252):
        s[f"9 dal massimo K{K}"] = (9, dal_massimo(K))
    s["10 stagione mese"] = (10, stagione_mese)
    s["10 stagione giorno settimana"] = (10, stagione_giorno_settimana)
    s["11 beta basso 252"] = (11, beta_basso)
    s["12 combinazione"] = (12, combinazione)
    return s
