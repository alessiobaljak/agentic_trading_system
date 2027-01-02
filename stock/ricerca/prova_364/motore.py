"""Prova 364: il motore. Vendita allo scoperto a limite sopra la chiusura dopo un ConnorsRSI estremo. Le letture sono in AMBIGUITA.md.
simula(D, z, ...) con fisso=True tiene il conto a 10.000 $ e non somma guadagni: serve solo a contare i casi."""
import math, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.contanti import contanti_giornalieri

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
OUT = DATI / "p364"
PROVA = Path("/home/user/agentic_trading_system/stock/ricerca/prova_364")
INIZIO, FINE = pd.Timestamp("2016-07-01"), pd.Timestamp("2024-12-31")
SCARTO, ASTA, PRESTITO = 0.0005, 0.0043, 0.03
SEC, FINRA, FINRA_MAX = 20.60e-6, 0.000166, 8.30
CONTO = 10_000.0


def spy():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    return s[(s.index >= INIZIO - pd.Timedelta(days=10)) & (s.index <= FINE)]


class Dati:
    def __init__(self):
        s = spy()
        self.spy = s.pct_change()[s.index >= INIZIO]
        self.cal = self.spy.index
        self.cont = contanti_giornalieri(self.cal).to_numpy()
        pos = {d: k for k, d in enumerate(self.cal)}
        self.serie, self.segnali, self.bacino = {}, {}, {}
        for anno in range(2016, 2025):
            d = pd.read_parquet(OUT / f"anno_{anno}.parquet").sort_values(["col", "data"])
            d["prima"] = d.groupby("col").c_a.shift()
            d["k"] = d.data.map(pos)
            d = d[d.k.notna()]
            d["k"] = d.k.astype(int)
            for x in d.itertuples(index=False):
                chiave = (anno, x.col)
                z = self.serie.get(chiave)
                if z is None:
                    z = self.serie[chiave] = {"righe": {}, "simbolo": x.simbolo, "col": x.col, "ultima": x.ultima, "facile": bool(x.facile), "finefile": 0}
                z["righe"][x.k] = (x.o_a, x.c_a, x.c_r, x.crsi, x.hr, x.lr, x.prima)
                z["finefile"] = max(z["finefile"], x.k)
                if x.data.year != anno:
                    continue
                if x.segnale:
                    self.segnali.setdefault(x.k, []).append((-x.crsi, x.simbolo, chiave))
                if x.ok and x.c_r > 5 and x.vol100 >= 1.0 and x.azioni21 >= 1_000_000:
                    self.bacino.setdefault(x.k, []).append(chiave)
        for v in self.segnali.values():
            v.sort()


def tasse(valore, quote):
    return valore * SEC + min(quote * FINRA, FINRA_MAX)


def simula(D, z, facili=False, prestito=PRESTITO, fisso=False, caso=None, quanti=None, esclusi=frozenset()):
    """caso = generatore casuale per il segnale rimescolato, quanti = {k: numero di ordini della A}. esclusi = {(k, col)} riempimenti da non fare."""
    cal = D.cal
    E = CONTO
    pos, ordini, fatti, valori = [], [], [], []
    n_ordini, per_sera = 0, {}
    ultimo = len(cal) - 1
    avvisi = []
    spese = {"prestito": 0.0, "scarto": 0.0, "tasse": 0.0, "asta": 0.0, "interessi": 0.0}

    def chiudi(p, k, valore, grezzo, costo_scarto, motivo, prezzo_adj):
        nonlocal E
        quote = valore / grezzo
        costo = valore * costo_scarto + quote * ASTA
        if not fisso:
            E -= costo
            spese["scarto"] += valore * costo_scarto
            spese["asta"] += quote * ASTA
        fatti.append(dict(simbolo=p["s"]["simbolo"], col=p["s"]["col"], segnale=cal[p["t"]], entrata=cal[p["e"]], uscita=cal[k], ks=p["t"], anno=p["anno"],
                          prezzo=p["pa"], prezzo_uscita=prezzo_adj, valore=p["v0"], guadagno=p["v0"] - valore - p["costi"] - costo,
                          resa=1 - prezzo_adj / p["pa"], motivo=motivo, apertura_sopra=p["gap"], sec201=p["sec201"], facile=p["s"]["facile"],
                          limite_grezzo=p["lim"], prezzo_grezzo=p["pg"], sedute=k - p["e"]))

    for k in range(len(cal)):
        E0 = E
        if not fisso:
            E += E0 * D.cont[k]
            notti = (cal[k] - cal[k - 1]).days if k else 0
            paga = sum(p["v"] for p in pos) * prestito * notti / 360
            E -= paga
            spese["prestito"] += paga
            spese["interessi"] += E0 * D.cont[k]
        # posizioni aperte: uscita all'asta d'apertura, serie finita, oppure valore alla chiusura
        restano = []
        for p in pos:
            s = p["s"]
            r = s["righe"].get(k)
            if r is None:
                if cal[k] > s["ultima"]:
                    chiudi(p, k, p["v"], p["grezzo"], SCARTO, "serie finita", p["adj"])
                    continue
                if k > s["finefile"]:
                    avvisi.append(("oltre il file", s["simbolo"], str(cal[k].date())))
                restano.append(p)
                continue
            o, c, cr = r[0], r[1], r[2]
            x = o if p["esce"] else c
            v = p["v0"] * x / p["pa"]
            if not fisso:
                E += p["v"] - v
            p["v"], p["adj"], p["grezzo"] = v, x, x * cr / c
            if p["esce"]:
                chiudi(p, k, v, p["grezzo"], 0.0, "uscita", x)
            else:
                restano.append(p)
        pos = restano
        # riempimenti degli ordini della sera prima
        for o_ in ordini:
            s = o_["s"]
            r = s["righe"].get(k)
            if r is None or (k, s["col"]) in esclusi:
                continue
            o, c, cr, crsi, hr, lr, prima = r
            alto = hr * c
            if not alto > o_["lim_adj"] * (1 + 1e-9):
                continue
            pa = max(o_["lim_adj"], o)
            v0 = o_["nozionale"] * pa / o_["lim_adj"]
            pg = pa * cr / c
            costi = v0 * SCARTO + tasse(v0, v0 / pg)
            rt = s["righe"].get(o_["t"])
            sec201 = bool((rt[5] * rt[1] <= 0.9 * rt[6]) or (lr * c <= 0.9 * rt[1]))
            v = v0 * c / pa
            if not fisso:
                E += v0 - v - costi
                spese["scarto"] += v0 * SCARTO
                spese["tasse"] += costi - v0 * SCARTO
            pos.append(dict(s=s, anno=o_["anno"], t=o_["t"], e=k, pa=pa, v0=v0, v=v, adj=c, grezzo=cr, costi=costi, esce=False,
                            gap=bool(o > o_["lim_adj"]), sec201=sec201, lim=o_["lim"], pg=pg))
        ordini = []
        # margine alla chiusura
        if not fisso:
            def richiesta(p):
                q = p["v"] / p["grezzo"]
                return max(2.5 * q, p["v"]) if p["grezzo"] < 5 else max(5 * q, 0.3 * p["v"])
            while pos and E < sum(richiesta(p) for p in pos):
                p = max(pos, key=richiesta)
                pos.remove(p)
                chiudi(p, k, p["v"], p["grezzo"], SCARTO, "margine", p["adj"])
        if k == ultimo:
            for p in pos:
                chiudi(p, k, p["v"], p["grezzo"], SCARTO, "fine dei dati", p["adj"])
            pos = []
        E = max(E, 0.0)
        valori.append((E, sum(p["v"] for p in pos), len(pos)))
        if k == ultimo or E <= 0:
            continue
        for p in pos:
            r = p["s"]["righe"].get(k)
            if r is not None and r[3] < 30:
                p["esce"] = True
        # ordini per domani
        tenute = {p["s"]["col"] for p in pos if not p["esce"]}
        liberi = 10 - len(tenute)
        aperto = sum(p["v"] for p in pos if not p["esce"])
        if caso is None:
            lista = D.segnali.get(k, [])
            if facili:
                lista = [x for x in lista if D.serie[x[2]]["facile"]]
            lista = [x[2] for x in lista]
            voluti = liberi
        else:
            voluti = min(liberi, quanti.get(k, 0))
            lista = []
            if voluti > 0:
                b = D.bacino.get(k, [])
                lista = [b[i] for i in caso.permutation(len(b))]
        for chiave in lista:
            if voluti <= 0:
                break
            s = D.serie[chiave]
            if s["col"] in tenute:
                continue
            r = s["righe"][k]
            c, cr = r[1], r[2]
            lim = math.ceil(cr * (1 + z) * 100 - 1e-7) / 100
            quote = math.floor(0.10 * E / lim)
            if quote < 1 or aperto + quote * lim > 2 * E:
                continue
            voluti -= 1
            aperto += quote * lim
            n_ordini += 1
            per_sera[k] = per_sera.get(k, 0) + 1
            ordini.append(dict(s=s, anno=chiave[0], t=k, lim=lim, lim_adj=c * lim / cr, nozionale=quote * lim))
    v = pd.DataFrame(valori, columns=["conto", "venduto", "posti"], index=cal)
    ren = v.conto / v.conto.shift(fill_value=CONTO) - 1
    return dict(rend=ren, conto=v, fatti=pd.DataFrame(fatti), ordini=n_ordini, per_sera=per_sera, avvisi=avvisi, spese=spese)
