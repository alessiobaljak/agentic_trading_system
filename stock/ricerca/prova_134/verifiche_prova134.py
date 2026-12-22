"""Prova 134, verifiche. Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.verifiche_prova134
 1) conti del motore su un mercato finto (ingresso, stop, costi, interessi, pesi);
 2) 8 operazioni vere rifatte a mano con barre Alpaca scaricate di nuovo (codice indipendente dal motore);
 3) nessuno sguardo avanti: con i dati tagliati al 30/6/2020 la serie fino a quel giorno e' identica;
 4) pesi, universo, periodo chiuso, rettifiche note.
"""
from types import SimpleNamespace
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.dati_comuni import barre_alpaca
from stock.ricerca.prova_134 import prova as pr

P = Path(__file__).resolve().parent
RIS = P / "risultati"
esiti = []


def ok(nome, cond, info=""):
    esiti.append(bool(cond))
    print(("ok  " if cond else "NO  ") + nome, info)


# 1) mercato finto: un titolo, segnale il giorno 1, acquisto all'apertura del 2 a 100, stop e vendita
def finto():
    cal = pd.bdate_range("2020-01-06", periods=6)
    C = np.array([100, 100, 110, 120, 90, 80.0])[:, None]
    O = np.array([100, 100, 100, 115, 118, 85.0])[:, None]
    nuovo = np.zeros((6, 1), bool)
    nuovo[1, 0] = True
    M = SimpleNamespace(cal=cal, T=6, N=1, C=C, O=O, Cf=C, p1=np.array([5]), NUOVO={0: nuovo}, UNI=np.ones((6, 1), bool),
                        TOP100=np.zeros((6, 1), bool), STORIA_OK=np.ones((6, 1), bool), ATR=np.full((6, 1), 2.0), VOL=np.full((6, 1), 0.02),
                        DOL42=np.ones((6, 1)), rf=np.full(6, 0.0001), SO=np.ones(6), SC=np.ones(6), fermo=np.array([True]))
    x, c, _, ops = pr.simula(M, "V1", 1, 5, dettaglio=True)
    # a mano: cassa 1 -> interessi giorni 1; segnale alla chiusura del giorno 1 (C=100, stop 80); giorno 2 compra 5% a 100
    cassa = 1.0 * 1.0001
    E1 = cassa
    cassa *= 1.0001
    E = cassa
    val = 0.05 * E
    cassa -= val * 1.0005
    q = val / 100
    E2 = cassa + q * 110                     # chiusura 110: stop 90
    cassa *= 1.0001
    Eo = cassa + q * 115                     # apertura 115: si riporta al 5%
    d = 0.05 * Eo - q * 115
    cassa -= d + abs(d) * 0.0005 + (-d * pr.SEC if d < 0 else 0)
    q += d / 115
    E3 = cassa + q * 120                     # chiusura 120: stop 100
    cassa *= 1.0001
    Eo = cassa + q * 118
    d = 0.05 * Eo - q * 118
    cassa -= d + abs(d) * 0.0005 + (-d * pr.SEC if d < 0 else 0)
    q += d / 118
    E4 = cassa + q * 90                      # chiusura 90 < 100: vende all'apertura dopo
    cassa *= 1.0001
    v = q * 85
    cassa += v - v * 0.0005 - v * pr.SEC
    atteso = [E1 / 1 - 1, E2 / E1 - 1, E3 / E2 - 1, E4 / E3 - 1, cassa / E4 - 1]
    ok("motore su mercato finto (ingresso, stop che sale, uscita, costi, interessi)", np.allclose(x.to_numpy(), atteso, atol=1e-12),
       f"scarto massimo {np.abs(x.to_numpy() - atteso).max():.1e}")
    ok("stop: una sola operazione, ingresso a 100 e uscita a 85", len(ops) == 1 and ops[0][3] == 100 and ops[0][4] == 85)
    w = pr.pesi(np.array([0.01, 0.02, 0.02] + [0.04] * 37), 1.0)
    ok("pesi: somma 100%, tetto 5%, inversi alla volatilita'", abs(w.sum() - 1) < 1e-9 and w.max() <= 0.05 + 1e-12 and w[0] >= w[1] > w[-1])
    ok("pesi: con 10 titoli somma 50%", abs(pr.pesi(np.full(10, 0.02), 1.0).sum() - 0.5) < 1e-12)


# 2) operazioni vere rifatte a mano
def a_mano():
    o = pd.read_csv(RIS / "operazioni_V1.csv", parse_dates=["ingresso", "uscita"])
    scelte = [("MRNA", "2020-03-03"), ("LLY", "2020-04-15"), ("NFLX", "2017-01-05"), ("BA", "2017-01-05"),
              ("SIGA", "2022-07-14"), ("EHTH", "2020-03-05"), ("MOS", "2022-04-12"), ("SHOP", "2021-11-22")]
    righe = []
    for s, ing in scelte:
        r = o[(o.simbolo == s) & (o.ingresso == ing)].iloc[0]
        d = barre_alpaca(s, "1Day", "2016-01-01", "2024-12-31", "all")
        d.index = d.index.tz_localize(None).normalize()
        d = d[d.Volume > 0]
        i = d.index.get_loc(r.ingresso) - 1                       # giorno del segnale
        c, h, low = d.Close.to_numpy(), d.High.to_numpy(), d.Low.to_numpy()
        tr = [h[0] - low[0]] + [max(h[t] - low[t], abs(h[t] - c[t - 1]), abs(low[t] - c[t - 1])) for t in range(1, len(d))]
        atr = lambda t: sum(tr[t - 41:t + 1]) / 42
        segnale = c[i] >= max(c[:i]) and i >= 252
        stop, t = c[i] - 10 * atr(i), i
        while True:
            t += 1
            stop = max(stop, c[t] - 10 * atr(t))
            if c[t] < stop:
                break
        uscita, resa = d.index[t + 1], d.Open.iloc[t + 1] / d.Open.iloc[i + 1] - 1
        righe.append({"simbolo": s, "giorno_segnale": str(d.index[i].date()), "chiusura_segnale": c[i], "massimo_prima": max(c[:i]),
                      "barre_prima": i, "ingresso": str(r.ingresso.date()), "apertura_ingresso": d.Open.iloc[i + 1],
                      "giorno_stop": str(d.index[t].date()), "chiusura": c[t], "stop": round(stop, 3), "uscita_a_mano": str(uscita.date()),
                      "uscita_motore": str(r.uscita.date()), "resa_a_mano": round(resa, 5), "resa_motore": round(r.resa, 5)})
        ok(f"a mano {s}", segnale and uscita == r.uscita and abs(resa - r.resa) < 0.002,
           f"ingresso {ing}, uscita {uscita.date()} / {r.uscita.date()}, resa {resa:.4f} / {r.resa:.4f}")
    pd.DataFrame(righe).to_csv(RIS / "quadratura_a_mano.csv", index=False)


# 3) sguardo avanti
def senza_futuro():
    TAGLIO = pd.Timestamp("2020-06-30")
    intero = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    vero = pd.read_pickle
    d = vero(P / "dati" / "pulito.pkl")
    n = int(np.searchsorted(d["cal"], TAGLIO, side="right"))
    tagliato = {**d, "cal": d["cal"][:n], "barre": d["barre"][d["barre"].p < n]}
    pr.pd.read_pickle = lambda *a, **k: tagliato
    try:
        M = pr.Mercato()
    finally:
        pr.pd.read_pickle = vero
    t0 = int(np.searchsorted(M.cal, pr.INIZIO))
    for v in ("V1", "V4"):
        x, *_ = pr.simula(M, v, t0, M.T - 1)
        diff = np.abs(x.to_numpy() - intero[v].reindex(x.index).to_numpy()).max()
        ok(f"{v}: dati tagliati al {TAGLIO.date()}, stessa serie fino a quel giorno", diff < 1e-10, f"scarto massimo {diff:.1e}")


# 4) universo, periodo chiuso, rettifiche
def dati():
    M = pr.Mercato()
    n = M.UNI.sum(axis=1)[M.cal >= pr.INIZIO]
    ok("universo: al massimo 1000 titoli ogni giorno", n.max() <= 1000, f"minimo {n.min()}, massimo {n.max()}")
    ok("nessun dato dopo il 31/12/2024", M.cal.max() <= pd.Timestamp("2024-12-31"))
    for f in ("giornalieri_raw.csv.gz", "giornalieri_all.csv.gz"):
        ok(f"{f}: ultima data entro il 2024", pd.read_csv(P / "dati" / f, usecols=["data"])["data"].max() <= "2024-12-31")
    c = pd.read_csv(RIS / "correzioni.csv")
    s = c[(c.simbolo == "SRC") & (c.data == "2018-06-01")]
    ok("SRC 1/6/2018 corretto (non piu' -91%)", len(s) == 1 and abs(s.resa_usata.iloc[0]) < 0.14)
    u = c[(c.simbolo == "UHAL") & (c.data == "2022-11-10")]
    ok("UHAL 10/11/2022 (9 azioni nuove per 1) non conta come -90%", len(u) == 1 and u.resa_usata.iloc[0] == 0)
    ok("nessun simbolo di collaudo fra i titoli", not any(str(x).endswith(("ZZT", "TEST")) for x in M.simbolo))


finto()
a_mano()
senza_futuro()
dati()
print(f"{sum(esiti)} su {len(esiti)} passate")
