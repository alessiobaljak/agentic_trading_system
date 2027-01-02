"""Prova 363: il conto giorno per giorno. Le letture sono in AMBIGUITA.md."""
import math
import numpy as np, pandas as pd
from comune import *
from stock.ricerca.contanti import contanti_giornalieri

CAPITALE, POSTI = 10_000.0, 10
SCARTO, ASTA = 0.0005, 0.0043
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
VERSIONI = {"A": 0.08, "B": 0.04, "C": 0.10}


class Mercato:
    """Tavole giorni x serie (solo le serie che stanno in almeno un pool) e i segnali di ogni giorno."""

    def __init__(self):
        s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"])
        s = s[(s.Date >= "2016-01-04") & (s.Date <= FINE)]
        self.giorni = pd.DatetimeIndex(s.Date)
        self.spy = pd.Series(s["Adj Close"].to_numpy(float), index=self.giorni).pct_change().fillna(0.0)
        self.contanti = contanti_giornalieri(self.giorni)
        pool = pd.concat([pd.read_parquet(P / f"pool_{Y}.parquet") for Y in ANNI], ignore_index=True)
        self.cols = sorted(pool.col.unique())
        ix = {c: i for i, c in enumerate(self.cols)}
        pool["i"] = pool.col.map(ix)
        self.nome = pool.drop_duplicates("i").set_index("i").simbolo.to_dict()
        n, m = len(self.giorni), len(self.cols)
        tav = {k: np.full((n, m), np.nan, dtype="float64" if k != "crsi" else "float32") for k in ("c_a", "o_a", "c_r", "crsi")}
        gi = pd.Series(np.arange(n), index=self.giorni)
        for Y in ANNI:
            b = pd.read_parquet(T / f"pan_{Y}.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "crsi"])
            b = b[b.col.isin(ix) & b.data.isin(self.giorni)]
            r, c = gi.loc[b.data].to_numpy(), b.col.map(ix).to_numpy()
            for k in tav:
                tav[k][r, c] = b[k].to_numpy()
        self.barra = ~np.isnan(tav["c_a"])
        self.o, self.crsi = tav["o_a"], tav["crsi"]
        self.c = pd.DataFrame(tav["c_a"]).ffill().to_numpy()
        self.grezzo = pd.DataFrame(tav["c_r"]).ffill().to_numpy()
        self.ultima = n - 1 - np.argmax(self.barra[::-1], axis=0)
        self.pool = pool
        self.segnali = self.per_giorno(pool[pool.segnale])

    def per_giorno(self, t):
        t = t.sort_values(["data", "crsi", "simbolo"])
        campi = [t[k].to_numpy() for k in ("i", "c_a", "c_r", "l1", "o1", "dol21")]
        giorno = self.giorni.get_indexer(t.data)
        out = {}
        for j, k in enumerate(giorno):
            out.setdefault(int(k), []).append(tuple(x[j] for x in campi))
        return out


def conto(M, z, scelta=None, margine=0.0, minimo_dollari=0.0, sconto_forzata=0.0):
    """scelta(k, tenuti) -> righe candidate (i, c_a, c_r, l1, o1, dol21); se manca: i segnali veri in ordine di ConnorsRSI."""
    n = len(M.giorni)
    cassa, pos, ordini, serie, tratte = CAPITALE, {}, [], np.empty(n), []
    salti = dict(senza_soldi=0, senza_barra=0, non_riempiti=0)
    spese, fatti_ordini, n_ord, investito, posti_occ = 0.0, [], {}, [], []
    prima = CAPITALE

    def vendi(i, k, prezzo_adj, forzata):
        nonlocal cassa, spese
        p = pos.pop(i)
        valore = p["unita"] * prezzo_adj
        azioni = p["unita"] * M.c[k, i] / M.grezzo[k, i]
        costo = valore * SEC + min(azioni * FINRA, FINRA_MAX) + azioni * ASTA
        cassa += valore - costo
        spese += costo
        tratte.append(dict(p["info"], uscita=M.giorni[k], netto=(valore - costo) / p["costo"] - 1, forzata=forzata, valore_costo=p["costo"]))

    for k in range(n):
        cassa *= 1 + M.contanti.iat[k]
        # aperture: uscite decise, poi ordini a limite
        for i in [i for i, p in pos.items() if p["esce"] and M.barra[k, i]]:
            vendi(i, k, M.o[k, i], False)
        for o in ordini:
            i, lim, l1, o1, conv, qty, info = o
            if not (l1 == l1 and o1 == o1):
                salti["senza_barra"] += 1
                continue
            if not l1 < lim * (1 - margine):
                salti["non_riempiti"] += 1
                continue
            prezzo = min(lim, o1)
            costo = qty * prezzo * conv * (1 + SCARTO)
            spese += qty * prezzo * conv * SCARTO
            cassa -= costo
            pos[i] = dict(unita=qty * conv, costo=costo, esce=False,
                          info=dict(info, entrata=M.giorni[k], limite=lim * conv, pagato=prezzo * conv, minimo=l1 * conv, apertura=o1 * conv, azioni=qty))
        ordini = []
        # chiusura
        for i in list(pos):
            if M.ultima[i] <= k and k < n - 1:
                vendi(i, k, M.c[k, i] * (1 - sconto_forzata), True)
            elif M.barra[k, i] and M.crsi[k, i] > 70:
                pos[i]["esce"] = True
        dentro = sum(p["unita"] * M.c[k, i] for i, p in pos.items())
        totale = cassa + dentro
        serie[k] = totale / prima - 1
        prima = totale
        investito.append(dentro / totale)
        posti_occ.append(len(pos))
        # la sera: ordini per domani
        liberi = POSTI - sum(not p["esce"] for p in pos.values())
        righe = scelta(k, set(pos)) if scelta else M.segnali.get(k, [])
        if k == n - 1 or not righe:
            continue
        disponibili = cassa + sum(p["unita"] * M.c[k, i] for i, p in pos.items() if p["esce"])
        for i, c_a, c_r, l1, o1, dol in righe:
            if liberi <= 0:
                break
            if i in pos or dol < minimo_dollari:
                continue
            liberi -= 1
            n_ord.setdefault(k, []).append(i)
            lim_r = c_r * (1 - z)
            qty = math.floor(max(0.0, min(totale / POSTI, disponibili)) / (lim_r * (1 + SCARTO)))
            if qty < 1:
                salti["senza_soldi"] += 1
                continue
            disponibili -= qty * lim_r * (1 + SCARTO)
            ordini.append((i, c_a * (1 - z), l1, o1, c_r / c_a, qty, dict(col=M.cols[i], simbolo=M.nome[i], segnale=M.giorni[k], chiusura=c_r)))
    for i, p in pos.items():
        tratte.append(dict(p["info"], uscita=pd.NaT, netto=p["unita"] * M.c[n - 1, i] / p["costo"] - 1, forzata=False, valore_costo=p["costo"]))
    t = pd.DataFrame(tratte)
    return dict(x=pd.Series(serie, index=M.giorni), tratte=t, operazioni=len(t), ordini=sum(map(len, n_ord.values())), n_ord=n_ord, salti=salti,
                spese=spese, investito=float(np.mean(investito)), posti=float(np.mean(posti_occ)), aperte=len(pos), finale=float(prima))
