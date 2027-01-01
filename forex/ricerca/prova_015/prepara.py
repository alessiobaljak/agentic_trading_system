"""Prova 015: per ogni coppia, tutte le operazioni candidate (un candidato per candela con segnale) e i prezzi di valutazione.
Uso: python3 -m forex.ricerca.prova_015.prepara [differenza_moltiplicata]"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

OUT = Path(__file__).parents[1] / "dati" / "p015"
PASSI = {"A": 1, "B": 2, "C": 4}
MIN = np.timedelta64(1, "m")
NOTIZIE = [("America/New_York", [510, 600, 840]), ("Europe/London", [420, 720]), ("Europe/Berlin", [855])]
BDAY = pd.bdate_range("2016-01-01", "2024-12-31")


def alle_17(giorni):
    return (giorni + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None).to_numpy("datetime64[ns]")


T17 = alle_17(BDAY)
T_CAL = alle_17(dati.calendario())
FINE = T17[-1]


def notizie(idx):
    m = np.zeros(len(idx), bool)
    u = idx.tz_localize("UTC")
    for zona, ore in NOTIZIE:
        t = u.tz_convert(zona)
        x = (t.hour * 60 + t.minute).to_numpy()
        for o in ore:
            m |= np.abs(x - o) <= 5
    return m


def conversione(valuta):
    """(inizi dei minuti, apertura, chiusura, inverti) della coppia col dollaro."""
    if valuta == "USD":
        return None
    c = valuta + "USD" if valuta + "USD" in TUTTE else "USD" + valuta
    d = dati.minuti(c)
    return d.index.to_numpy("datetime64[ns]"), d["o"].to_numpy(), d["c"].to_numpy(), c.startswith("USD")


def cambio(conv, istanti):
    if conv is None:
        return np.ones(len(istanti))
    t, o, c, inv = conv
    i = np.maximum(np.searchsorted(t, istanti, "right") - 1, 0)
    v = np.where(t[i] == istanti, o[i], c[i])
    return 1 / v if inv else v


def primo(a, da, a_fine, soglia, sotto):
    i = da
    passo = 512
    while i < a_fine:
        pezzo = a[i:min(i + passo, a_fine)]
        hit = pezzo <= soglia if sotto else pezzo >= soglia
        k = int(hit.argmax())
        if hit[k]:
            return i + k
        i += passo
        passo *= 2
    return -1


def canale(cand, n):
    h, l, c = cand["h"], cand["l"], cand["c"]
    pc = c.shift(1)
    tr = np.maximum(h - l, np.maximum((h - pc).abs(), (l - pc).abs()))
    tr.iloc[0] = h.iloc[0] - l.iloc[0]
    s = tr.copy()
    s.iloc[:19] = np.nan
    s.iloc[19] = tr.iloc[:20].mean()
    atr = s.ewm(alpha=1 / 20, adjust=False).mean()
    su = (c > h.shift(1).rolling(55).max()).to_numpy()
    giu = (c < l.shift(1).rolling(55).min()).to_numpy()
    esci_lungo = (c < l.shift(1).rolling(20).min()).to_numpy()
    esci_corto = (c > h.shift(1).rolling(20).max()).to_numpy()
    return atr.to_numpy(), su, giu, esci_lungo, esci_corto


def candele(d, n):
    """Candele valide da n ore; colonna fine in ora di Greenwich."""
    ny = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
    chiave = ny.floor(f"{n}h")
    g = d.groupby(chiave).agg(dati.AGG)
    g["minuti"] = d.groupby(chiave).size()
    g = g[g["minuti"] >= 15 * n]
    fine_ny = g.index + pd.Timedelta(hours=n - 7)
    g["fine"] = fine_ny.tz_localize("America/New_York", ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
    g["alle17"] = (fine_ny.hour == 17) & (fine_ny.minute == 0)
    return g


def una(args):
    coppia, mult = args
    d = dati.minuti(coppia)
    d = d[d.index.to_numpy("datetime64[ns]") < FINE]
    t = d.index.to_numpy("datetime64[ns]")
    o, h, l, c = (d[k].to_numpy() for k in "ohlc")
    news = notizie(d.index)
    diff = spese.differenza(coppia, d.index) * mult * np.where(news, 3.0, 1.0)
    alta_acq = h * (1 + diff)
    scarto = spese.scarto(coppia) * np.where(news, 3.0, 1.0)
    conv = conversione(coppia[3:])
    cal_i = np.searchsorted(t, T_CAL, "left") - 1
    out = {"Pd": np.where(cal_i >= 0, c[np.maximum(cal_i, 0)], np.nan), "cd": cambio(conv, t[np.maximum(cal_i, 0)])}
    orarie = d["c"].resample("h").last().dropna()
    out["ht"] = (orarie.index + pd.Timedelta(hours=1)).to_numpy("datetime64[ns]")
    out["hp"] = orarie.to_numpy()
    last = np.searchsorted(t, out["ht"], "left") - 1
    out["hc"] = cambio(conv, t[last])
    for v, n in PASSI.items():
        g = candele(d, n)
        atr, su, giu, el, ec = canale(g, n)
        fine = g["fine"].to_numpy("datetime64[ns]")
        alle17 = g["alle17"].to_numpy()
        flag = {1: np.flatnonzero(el), -1: np.flatnonzero(ec)}
        righe, senza = [], []
        for j in np.flatnonzero(su | giu):
            lato = 1 if su[j] else -1
            previsto = fine[j] + (60 * MIN if alle17[j] else 0 * MIN)
            ie = np.searchsorted(t, previsto, "left")
            if previsto >= FINE:
                continue
            if ie >= len(t) or t[ie] - previsto > 30 * MIN:
                fineset = ie >= len(t) or t[ie] - previsto > np.timedelta64(30, "h")
                senza.append((fine[j], fineset))
                continue
            prezzo = o[ie] * (1 + diff[ie]) if lato > 0 else o[ie]
            livello = prezzo - lato * 2 * atr[j]
            k = np.searchsorted(flag[lato], np.searchsorted(fine, t[ie], "right"), "left")
            ix = len(t)
            quando = None
            if k < len(flag[lato]):
                quando = fine[flag[lato][k]]
                ix = np.searchsorted(t, quando, "left")
            s = primo(l, ie, ix, livello, True) if lato > 0 else primo(alta_acq, ie, ix, livello, False)
            ritardo = False
            if s >= 0:
                motivo, mercato, iu = 1, False, s
                x = min(o[s], livello) if lato > 0 else max(o[s], livello / (1 + diff[s]))
            elif ix < len(t):
                motivo, mercato, iu = 0, True, ix
                x = o[ix]
                ritardo = t[ix] - quando > 30 * MIN
            else:
                motivo, mercato, iu = 2, False, len(t) - 1
                x = c[iu]
            righe.append((fine[j], t[ie], t[iu], mercato, lato, o[ie], x, 2 * atr[j] / prezzo, diff[ie], diff[iu],
                          scarto[ie], scarto[iu], motivo, ritardo))
        nomi = "sig t_in t_out mercato lato pe px dist d_in d_out s_in s_out motivo ritardo".split()
        r = pd.DataFrame(righe, columns=nomi)
        r["c_in"] = cambio(conv, r["t_in"].to_numpy("datetime64[ns]"))
        r["c_out"] = cambio(conv, r["t_out"].to_numpy("datetime64[ns]"))
        r.to_pickle(OUT / f"cand_{coppia}_{v}_{int(mult)}.pkl")
        out[f"senza_{v}"] = np.array([s for s, w in senza if not w], "datetime64[ns]")
        out[f"n_valide_{v}"] = np.array([len(g), (fine <= FINE).sum()])
    np.savez(OUT / f"marche_{coppia}_{int(mult)}.npz", **out)
    return coppia


if __name__ == "__main__":
    mult = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    with Pool(2, maxtasksperchild=4) as p:
        for i, _ in enumerate(p.imap_unordered(una, [(c, mult) for c in TUTTE])):
            if i % 12 == 11:
                print("fatte", i + 1, flush=True)
