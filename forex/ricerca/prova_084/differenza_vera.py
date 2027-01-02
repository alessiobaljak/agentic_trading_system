"""Prova 84, misura a parte: euro-dollaro e sterlina-dollaro con i due prezzi delle offerte. Non è una variante: serve a capire da dove viene il ritorno.
    FOREX_GIUDIZIO=84 PYTHONPATH=. python3 -m forex.ricerca.prova_084.differenza_vera"""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import anni_di_ricerca as ar, esame, offerte, spese
from forex.ricerca.prova_084 import motore84 as M, ricette as R, segnale84 as S

COPPIE, MIN = ("EURUSD", "GBPUSD"), np.timedelta64(1, "m")
G, T = M.tempo()
I, I17 = M.a_ora(19), T.max(axis=1).astype(int).to_numpy()
GG, ADESSO = T.index, G[np.maximum(I, 0)]
ORIGINALE = M.mercato
Q = {c: offerte.minuti(c)[["c", "ac"]] for c in COPPIE}


def ultimo(c, t, vecchio=60):
    """(vendita, acquisto) dell'ultimo minuto di offerte finito in t, vecchio al più `vecchio` minuti."""
    q = Q[c]; i = q.index.as_unit("ns").asi8; x = pd.DatetimeIndex(t).as_unit("ns").asi8; k = np.searchsorted(i, x) - 1; k1 = np.maximum(k, 0)
    ok = (k >= 0) & (i[k1] >= x - vecchio * 60_000_000_000); return np.where(ok, q["c"].to_numpy()[k1], np.nan), np.where(ok, q["ac"].to_numpy()[k1], np.nan)


def punti_e_quote(tipo):
    """tipo: 'vendita' (come la ricetta 3), 'vendita_offerte', 'mezzo_offerte' nelle sole gambe di euro e sterlina."""
    def nuovo(c):
        e, cc = ORIGINALE(c)
        if c not in COPPIE or tipo == "vendita": return e, cc
        b, a = ultimo(c, G); return e, np.log(b if tipo == "vendita_offerte" else (a + b) / 2)
    S.mercato = nuovo
    try: z = R.dall_orologio(); x, v = R.voluti(3)
    finally: S.mercato = ORIGINALE
    return z[:, :2], x[:, :2]


def conto(x, ordini, spese_accese=True):
    """ordini: 'motore' (prezzo di vendita, differenza della tabella a chi compra) oppure 'veri' (i due prezzi delle offerte)."""
    A = 1.0; u = np.zeros(2); prec = None; netto, giri, lordo_m, salta = [], 0.0, 0.0, 0
    dati = []
    for j, c in enumerate(COPPIE):
        t1 = ADESSO + pd.Timedelta(minutes=1)
        if ordini == "motore":
            e, cc = ORIGINALE(c); p = np.exp(e[np.maximum(I, 0)]); m = pd.Series(np.exp(cc)).ffill().to_numpy()[I17]; compra, vendi = p * (1 + spese.differenza(c, t1) - spese.RICARICO), p.copy(); com = spese.RICARICO
        else:
            b, a = ultimo(c, t1, 1)
            for k in range(2, 6):
                b2, a2 = ultimo(c, ADESSO + pd.Timedelta(minutes=k), 1); a = np.where(np.isfinite(a), a, a2); b = np.where(np.isfinite(b), b, b2)
            p = (a + b) / 2; compra, vendi, com = a, b, spese.RICARICO
            b17, a17 = ultimo(c, G[I17] + pd.Timedelta(minutes=0), 10 ** 7); m = (a17 + b17) / 2
            if not spese_accese: compra, vendi = p.copy(), p.copy()
        dati.append((p, m, compra, vendi, com, spese.notte(c, GG, 1), spese.notte(c, GG, -1), spese.scarto(c)))
    fine = max(q.index[-1] for q in Q.values())
    for t in range(len(GG)):
        A0 = A; g = 0.0
        if ADESSO[t] > fine: break
        for j in range(2):
            p, m, compra, vendi, com, nc, nv, sc = (d[t] if isinstance(d, np.ndarray) else d for d in dati[j])
            if I[t] >= 0 and np.isfinite(p):
                if prec is not None and np.isfinite(prec[j]): g += u[j] * (p - prec[j])
                n = np.round(x[t, j] * A0 / p / .1) * .1; du = n - u[j]
                if spese_accese:
                    if ordini == "motore": g -= max(du, 0) * (compra - p + com * p) + abs(du) * sc * p
                    else: g -= max(du, 0) * (compra - p) + max(-du, 0) * (p - vendi) + abs(du) * p * (com / 2 + sc)
                giri += abs(du) * p / A0 / 2; u[j] = n; da = p
            else:
                salta += 1; da = prec[j] if prec is not None else np.nan
            if np.isfinite(da) and np.isfinite(m): g += u[j] * (m - da)
            q = u[j] * m if np.isfinite(m) else 0.0
            if spese_accese: g += (nc if q > 0 else nv) * abs(q)
        prec = np.array([dati[0][1][t], dati[1][1][t]]); A = A0 + g; netto.append(g / A0)
    return pd.Series(netto, index=GG[:len(netto)]), giri, salta


def riassumi(x):
    k = (1 + x).cumprod(); n = esame.giorni_efficaci(x.to_numpy()); a = {int(y): round(100 * float(v), 1) for y, v in ((1 + x).groupby(x.index.year).prod() - 1).items()}
    return dict(annuo=float(k.iloc[-1] ** (260 / len(x)) - 1), sharpe=esame.sharpe(x), t=float(esame.sharpe(x) * np.sqrt(n / 260)), somma=float(x.sum()), anni=a)


if __name__ == "__main__":
    fuori = []
    def metti(**k): fuori.append(k)
    Z = {k: punti_e_quote(k) for k in ("vendita", "vendita_offerte", "mezzo_offerte")}
    z0 = Z["vendita"][0]
    assert np.allclose(Z["vendita"][1], R.voluti(3)[0][:, :2])
    for nome, ordini, acc in [("vendita", "motore", True), ("vendita", "veri", True), ("vendita_offerte", "veri", True), ("mezzo_offerte", "motore", True), ("mezzo_offerte", "veri", True), ("vendita", "veri", False), ("vendita_offerte", "veri", False), ("mezzo_offerte", "veri", False)]:
        x, giri, salta = conto(Z[nome][1], ordini, acc)
        for per, s in [("2016-2024", x), ("2016-2020", x[:"2020"]), ("2021-2024", x["2021":])]:
            metti(parte="conto_due_coppie", segnale=nome, ordini=ordini, spese=acc, periodo=per, **riassumi(s), coppie_giorno_saltate=salta)
    for j, c in enumerate(COPPIE):
        a, b = z0[:, j], Z["mezzo_offerte"][0][:, j]; m = (a != 0) & (b != 0)
        metti(parte="punti", coppia=c, voce="legame_vendita_mezzo", valore=float(np.corrcoef(a[m], b[m])[0, 1]))
        metti(parte="punti", coppia=c, voce="verso_diverso_su_100", valore=float(100 * (np.sign(a[m]) != np.sign(b[m])).mean()))
        metti(parte="punti", coppia=c, voce="punti_medi_vendita_meno_mezzo", valore=float((a[m] - b[m]).mean()))
        valido = (I >= 0) & GG.isin(ar.calendario())
        orari = {"19:00": ADESSO, "19:01": ADESSO + pd.Timedelta(minutes=1)}
        tab = spese.differenza(c, ADESSO + pd.Timedelta(minutes=1)) - spese.RICARICO
        soglie = {q: np.quantile(np.abs(a[valido & (a != 0)]), q) for q in (.9, .95)}
        scelte = {"tutti": valido, "punti_alti_10": valido & (np.abs(a) >= soglie[.9]), "punti_alti_5": valido & (np.abs(a) >= soglie[.95]), "punti_alti_10_compra": valido & (a >= soglie[.9]), "punti_alti_10_vende": valido & (a <= -soglie[.9])}
        for ora, t in orari.items():
            v, q = ultimo(c, t, 5); d = q / v - 1
            for gruppo, sel in scelte.items():
                for per, p in [("2016-2024", sel), ("2016-2020", sel & (GG.year <= 2020)), ("2021-2024", sel & (GG.year >= 2021))] + ([(str(y), sel & (GG.year == y)) for y in range(2016, 2025)] if gruppo in ("tutti", "punti_alti_10") else []):
                    k = p & np.isfinite(d)
                    if k.sum() == 0: continue
                    metti(parte="differenza", coppia=c, ora=ora, gruppo=gruppo, periodo=per, giorni=int(k.sum()), misurata_media=float(1e4 * d[k].mean()), misurata_mediana=float(1e4 * np.median(d[k])), misurata_90=float(1e4 * np.quantile(d[k], .9)), tabella_media=float(1e4 * tab[k].mean()), misurata_sopra_tabella_su_100=float(100 * (d[k] > tab[k]).mean()))
    pd.DataFrame(fuori).to_csv(ar.DATI / "p084" / "giudizio_differenza_vera.csv", index=False); print("righe", len(fuori))
