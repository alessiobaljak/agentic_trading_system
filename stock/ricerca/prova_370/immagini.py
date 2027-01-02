"""Prova 370: universo, decisioni settimanali, immagini 64x60 (una cifra per punto, 480 byte l'una) ed etichette.
Uso: python3 immagini.py                 dati veri  -> dati/p370/vero/
     python3 immagini.py 2019-01-01      prezzi (titoli, fondi, SPY) guastati da quella data -> dati/p370/tmp/alterato/
Riusa il caricamento delle barre di prova_369/mattoni.py (buchi riempiti, correggi(), senza volume zero e titoli di prova)."""
import comune as K
import os, sys
sys.path.insert(0, K.RADICE + "/stock/ricerca/prova_369")
import mattoni as MT
K.limita()                       # mattoni alza il limite a 3 GB: si rimette il nostro
import numpy as np, pandas as pd

ALTO, LARGO, RIGHE_PREZZO, ALTO_VOLUMI, N = 64, 60, 51, 12, 20


def disegna(o, h, l, c, v, m):
    """Finestre n x 20 (piu' vecchio a sinistra). m = media a 20 giorni. Rende le immagini n x 64 x 60 di vero/falso."""
    n = len(c)
    basso = np.fmin(np.fmin(np.nanmin(np.fmin(o, c), 1), np.nanmin(np.where(np.isnan(l), c, l), 1)), m.min(1))
    alto = np.fmax(np.fmax(np.nanmax(np.fmax(o, c), 1), np.nanmax(np.where(np.isnan(h), c, h), 1)), m.max(1))
    ampio = np.where(alto > basso, alto - basso, 1.0)
    def riga(p):                                   # 0 = in alto; il prezzo sta nelle righe 0..50
        x = np.where(alto.reshape((-1,) + (1,) * (p.ndim - 1)) > basso.reshape((-1,) + (1,) * (p.ndim - 1)),
                     (p - basso.reshape((-1,) + (1,) * (p.ndim - 1))) / ampio.reshape((-1,) + (1,) * (p.ndim - 1)), 0.5)
        return np.where(np.isfinite(x), RIGHE_PREZZO - 1 - np.rint(x * (RIGHE_PREZZO - 1)), -99).astype(np.int16)
    img = np.zeros((n, ALTO, LARGO), bool)
    r = np.arange(RIGHE_PREZZO, dtype=np.int16)[None, :, None]
    su, giu = riga(h), riga(l)                                       # barra massimo-minimo (colonna di mezzo)
    img[:, :RIGHE_PREZZO, 1::3] = (r >= su[:, None, :]) & (r <= giu[:, None, :]) & (su[:, None, :] >= 0)
    ii = np.arange(n)[:, None]
    for valori, colonna in ((o, 0), (c, 2)):                         # apertura a sinistra, chiusura a destra
        y = riga(valori); vale = y >= 0
        xx = np.broadcast_to(np.arange(N) * 3 + colonna, (n, N))
        img[np.broadcast_to(ii, (n, N))[vale], y[vale], xx[vale]] = True
    # media a 20 giorni: linea che unisce le colonne di mezzo
    x = np.arange(1, 3 * N - 1)
    sin = (x - 1) // 3; fr = ((x - 1) % 3) / 3.0
    des = np.minimum(sin + 1, N - 1)
    y = riga(m[:, sin] * (1 - fr) + m[:, des] * fr)
    img[np.broadcast_to(ii, y.shape), y, np.broadcast_to(x, y.shape)] = True
    # volumi: 12 righe in basso, riga 51 vuota
    massimo = v.max(1, keepdims=True)
    alte = np.rint(np.nan_to_num(v / np.where(massimo > 0, massimo, 1.0)) * ALTO_VOLUMI).astype(np.int16)
    rv = np.arange(ALTO, dtype=np.int16)[None, :, None]
    img[:, :, 1::3] |= rv >= (ALTO - alte[:, None, :])
    return img


def immagini(d, righe):
    """d: righe ordinate per (serie, data); righe: indici dell'ultima seduta di ogni immagine (almeno 39 righe prima nella stessa serie)."""
    col = d.col.to_numpy()
    assert (righe >= 2 * N - 2).all() and (col[righe] == col[righe - (2 * N - 2)]).all()
    c = d.c_a.to_numpy()
    out = np.empty((len(righe), ALTO * LARGO // 8), np.uint8)
    for a in range(0, len(righe), 4000):
        x = righe[a:a + 4000]
        k = x[:, None] + np.arange(-(2 * N - 2), 1)[None, :]          # 39 chiusure
        cc = c[k]
        cum = np.concatenate([np.zeros((len(x), 1)), np.cumsum(cc / cc[:, :1], 1)], 1)
        media = (cum[:, N:] - cum[:, :-N]) / N * cc[:, :1]
        kk = k[:, -N:]
        img = disegna(d.o_a.to_numpy()[kk], d.h_a.to_numpy()[kk], d.l_a.to_numpy()[kk], c[kk], d.v_a.to_numpy()[kk], media)
        out[a:a + 4000] = np.packbits(img.reshape(len(x), -1), axis=1)
    return out


def blocco_azioni(altera, cartella):
    d, nomi = MT.azioni(altera)
    K.limita()
    giorni = pd.DatetimeIndex(np.unique(d.data.to_numpy()))
    gi = giorni.get_indexer(d.data.to_numpy()).astype(np.int32)
    col = d.col.to_numpy()
    d.drop(columns=["data"], inplace=True)
    tagli = np.r_[np.searchsorted(col, np.arange(0, len(nomi), 500)), len(d)]
    nbarre = np.empty(len(d), np.int32); med = np.empty(len(d))
    for a, b in zip(tagli[:-1], tagli[1:]):                           # a pezzi di 500 serie, per la memoria
        g_ = d.dollari.iloc[a:b].groupby(col[a:b], sort=False)
        nbarre[a:b] = g_.cumcount().to_numpy() + 1
        m_ = g_.rolling(60, min_periods=38).median().reset_index(level=0, drop=True).sort_index()
        med[a:b] = m_.groupby(col[a:b], sort=False).shift(1).to_numpy()
    d.drop(columns=["dollari"], inplace=True)
    serve = np.where(gi >= 251, 252, np.maximum(39, gi + 1 - 5))      # un anno di barre, o tutta la storia che c'e' (2016)
    ok = np.flatnonzero((d.c_r.to_numpy() >= 5) & (nbarre >= serve) & np.isfinite(med))
    del serve, nbarre
    ok = ok[np.argsort(gi[ok], kind="stable")]                        # per giorno, nell'ordine delle serie
    inizio = np.searchsorted(gi[ok], np.arange(len(giorni) + 1))
    rango = np.zeros(len(d), np.int32)                                # 0 = fuori dai primi 1.000
    for k in range(len(giorni)):
        x = ok[inizio[k]:inizio[k + 1]]
        x = x[np.argsort(-med[x], kind="stable")][:1000]
        rango[x] = np.arange(1, len(x) + 1)
    del ok
    U = rango > 0
    settimana = (giorni - pd.to_timedelta(giorni.dayofweek, unit="D")).to_numpy()
    fine_sett = np.r_[settimana[1:] != settimana[:-1], False]         # l'ultimo giorno dei dati non e' una decisione
    righe = np.flatnonzero(U & fine_sett[gi])
    usate = np.unique(col[righe])
    nuova = np.full(len(nomi), -1, np.int32); nuova[usate] = np.arange(len(usate))
    tieni = np.flatnonzero(nuova[col] >= 0)
    tav = {}
    for nome, c in (("O", "o_a"), ("C", "c_a"), ("L", "l_a"), ("R", "c_r")):
        a = np.full((len(giorni), len(usate)), np.nan); a[gi[tieni], nuova[col[tieni]]] = d[c].to_numpy()[tieni]; tav[nome] = a
    Cf = pd.DataFrame(tav["C"]).ffill().to_numpy()
    # etichetta: il prezzo sale nelle 5 sedute di borsa dopo (chi sparisce: l'ultimo prezzo)
    g = gi[righe]; s = nuova[col[righe]]
    chiude = g + 5
    vale = chiude < len(giorni)
    fine = np.minimum(chiude, len(giorni) - 1)
    y = (Cf[fine, s] > Cf[g, s]).astype(np.int8); y[~vale] = -1
    img = immagini(d, righe)
    np.savez(cartella + "S.npz", img=img, y=y, g=g, serie=s, med=med[righe], rango=rango[righe],
             chiude=giorni.to_numpy()[fine].astype("datetime64[D]"), data=giorni.to_numpy()[g].astype("datetime64[D]"))
    np.savez(cartella + "tavole.npz", giorni=giorni.to_numpy().astype("datetime64[D]"), colonne=nomi[usate].astype(str), O=tav["O"], C=Cf, L=tav["L"], R=tav["R"], Cg=tav["C"])
    return len(righe), len(usate), giorni


def blocco_fondi(altera, cartella):
    L = []
    S = MT.spy()
    cal = S.loc["1998-01-01":"2015-12-31"].index
    for f in MT.FONDI:
        t = pd.read_csv(K.D + f + ".csv", parse_dates=["Date"])
        t = t[(t.Date >= cal[0]) & (t.Date <= "2015-12-31") & (t.Close > 0)].sort_values("Date")
        k = t.AdjClose / t.Close
        L.append(pd.DataFrame(dict(col=f, data=t.Date.astype("datetime64[ns]"), o_a=t.Open * k, h_a=t.High * k, l_a=t.Low * k, c_a=t.AdjClose, v_a=t.Volume.astype(float))))
    d = pd.concat(L, ignore_index=True)
    if altera:
        MT._guasta(d, "data", altera, ["o_a", "h_a", "l_a", "c_a", "v_a"])
    n = d.groupby("col", sort=False).cumcount().to_numpy() + 1
    righe = np.flatnonzero((n >= 39) & (d.data >= "1999-01-01").to_numpy())
    g = cal.get_indexer(d.data)
    assert (g >= 0).all(), "giorno di un fondo che lo SPY non ha"
    sid = pd.Categorical(d.col, categories=MT.FONDI).codes
    C = np.full((len(cal), len(MT.FONDI)), np.nan); C[g, sid] = d.c_a.to_numpy()
    C = pd.DataFrame(C).ffill().to_numpy()
    righe = righe[g[righe] + 5 < len(cal)]                            # etichetta chiusa entro il 2015
    y = (C[g[righe] + 5, sid[righe]] > C[g[righe], sid[righe]]).astype(np.int8)
    img = immagini(d, righe)
    np.savez(cartella + "F.npz", img=img, y=y, data=d.data.to_numpy()[righe].astype("datetime64[D]"), chiude=cal.to_numpy()[g[righe] + 5].astype("datetime64[D]"))
    return len(righe), int((d.data >= "1999-01-01").sum())


if __name__ == "__main__":
    altera = sys.argv[1] if len(sys.argv) > 1 else None
    MT.GUASTO_SPY = altera
    cartella = K.P + ("tmp/alterato/" if altera else "vero/")
    os.makedirs(cartella, exist_ok=True)
    nf, righe_fondi = blocco_fondi(altera, cartella)
    n, usate, giorni = blocco_azioni(altera, cartella)
    print("fondi: immagini", nf, "su giorni-fondo", righe_fondi, "| azioni: immagini", n, "serie", usate, "sedute", len(giorni), "| memoria GB", K.memoria_massima(), flush=True)
