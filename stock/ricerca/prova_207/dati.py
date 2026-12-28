"""Prova 207: serie di ogni evento (solo dal giorno dell'8-K, solo barre con scambi) e operabilità al giorno d'ingresso. Nessun rendimento."""
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_190 import eventi as V
from stock.ricerca.rettifiche import correggi
from stock.ricerca.prova_207.eventi import D

VERSIONI = {"V0": dict(n=21, H=252), "V1": dict(n=5, H=252), "V2": dict(n=63, H=252), "V3": dict(n=21, H=126)}
MIN_PREZZO, MIN_SCAMBI, MIN_QUOTA, VUOTO = 5.0, 1e6, 0.75, 10


def leggi(nome):
    d = pd.read_csv(D / "barre" / nome)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.ora)); d = d[~d.index.duplicated() & (d.Volume > 0)]
    return vault.taglia(d[["Open", "Close", "Volume"]])


def serie(acc):
    """(grezza, corretta, quale lettura) della società dell'evento."""
    for v in ("allora", "oggi"):
        r = leggi(f"{acc}_raw_{v}.csv.gz")
        if len(r): return r, leggi(f"{acc}_all_{v}.csv.gz"), v
    return None, None, "nessuna"


def carica():
    """cal; eventi con simbolo; tavole sedute x eventi (una colonna per evento): chiusura corretta, chiusura grezza, volume."""
    cal = V.calendario(); e = pd.read_csv(D / "eventi_base.csv", keep_default_na=False); e = e[e.simbolo != ""].reset_index(drop=True)
    n = len(cal); CA = np.full((n, len(e)), np.nan); CR = CA.copy(); VR = CA.copy(); letture = []
    for j, r in enumerate(e.itertuples()):
        raw, adj, v = serie(r.acc); letture.append(v)
        if raw is None: continue
        g = pd.Timestamp(r.accettato).normalize(); assert raw.index.min() >= g and raw.index.max() <= vault.FINE_SVILUPPO
        x = raw.reindex(cal); a = adj.reindex(cal)
        c = pd.DataFrame({r.simbolo: a.Close.to_numpy()}, index=cal); o = pd.DataFrame({r.simbolo: a.Open.to_numpy()}, index=cal)
        c, _ = correggi(c, o)
        CA[:, j], CR[:, j], VR[:, j] = c[r.simbolo], x.Close, x.Volume
    e["lettura"] = letture
    return cal, e, CA, CR, VR


def seduta_zero(accettato, cal):
    """Indice dell'ultima seduta con data non successiva al giorno di accettazione: la seduta n è questo indice più n."""
    return int(cal.searchsorted(pd.Timestamp(accettato).normalize(), "right")) - 1


def operabile(n, i0, CR, VR, giorni):
    """(stato, indice d'ingresso, mediana) usando solo le sedute fino al giorno d'ingresso compreso. CR, VR: colonne di un titolo."""
    e = i0 + n
    if e >= giorni: return "dopo il 31/12/2024", None, np.nan
    c, v = CR[i0 + 1:e], VR[i0 + 1:e]; ok = np.isfinite(c)
    if not ok.any() and not np.isfinite(CR[e]): return "mai scambiata", e, np.nan
    med = float(np.median(np.where(ok, c * v, 0.0)))
    if not np.isfinite(CR[e]): return "nessuno scambio il giorno d'ingresso", e, med
    if ok.mean() < MIN_QUOTA: return "scambi in meno di tre quarti delle sedute", e, med
    if CR[e] < MIN_PREZZO: return "prezzo sotto 5", e, med
    if med < MIN_SCAMBI: return "controvalore sotto 1 milione", e, med
    return "ok", e, med


def lista(v, cal, e, CR, VR):
    L = []
    for j, r in enumerate(e.itertuples()):
        i0 = seduta_zero(r.accettato, cal); stato, i, med = operabile(VERSIONI[v]["n"], i0, CR[:, j], VR[:, j], len(cal))
        L.append(dict(col=j, stato=stato, e=i, mediana=med, simbolo=r.simbolo, acc=r.acc, cik=r.cik, anno=int(cal[i].year) if i is not None else None))
    return L
