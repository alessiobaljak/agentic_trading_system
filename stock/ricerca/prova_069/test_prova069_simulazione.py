"""Prova 69: prezzi di Black-Scholes, delta della put scelta, segnale alla chiusura e ordine all'apertura dopo, nessun dato dopo l'ordine,
limiti del 30% e del 70%, tetto di 3 aperture al mese e 5 giorni fra due, assegnazione, interessi sui contanti."""
import math

import numpy as np
import pandas as pd

from stock.ricerca.prova_069 import prova as p


def mercato(chiusure, aperture=None, vxn=60.0, c=0.0, F=1.0, nome="TQQQ"):
    n = len(chiusure)
    date = pd.bdate_range("2016-01-04", periods=n)
    ch = np.asarray(chiusure, float)
    ap = np.asarray(aperture if aperture is not None else ch, float)
    d = pd.DataFrame({"Open": ap, "Close": ch, "F": F}, index=date)
    v = pd.Series(vxn, index=date)
    cc = pd.Series(c, index=date)
    return p.costruisci(date, {nome: d}, v, 60.0, cc)


def sim(M, **kw):
    a = dict(nomi=("TQQQ",), leap=False, lettura="delta", modo="post")
    a.update(kw)
    return p.simula(M, a["nomi"], a["leap"], a["lettura"], a["modo"])


def zigzag(n, inizio=100.0, passo=-0.5):
    """Prezzi che scendono ogni giorno: ogni giorno è rosso."""
    return inizio + passo * np.arange(n)


# ---------------------------------------------------------------- Black-Scholes
def test_valori_noti_black_scholes():
    # Hull: S=K=100, T=1, r=5%, sigma=20% -> call 10,4506, put 5,5735
    assert abs(p.bs_call(100, 100, 1, 0.05, 0.20) - 10.450584) < 1e-5
    assert abs(p.bs_put(100, 100, 1, 0.05, 0.20) - 5.573526) < 1e-5


def test_parita_put_call_e_volatilita_zero():
    for S, K, T, r, s in [(100, 90, 0.08, 0.02, 0.9), (50, 70, 1.0, 0.03, 1.5), (10, 10, 0.5, 0.0, 0.3)]:
        assert abs(p.bs_call(S, K, T, r, s) - p.bs_put(S, K, T, r, s) - (S - K * math.exp(-r * T))) < 1e-9
    assert p.bs_put(100, 90, 0.1, 0.02, 0.0) == 0.0                                   # fuori dal denaro, volatilità zero
    assert abs(p.bs_put(80, 100, 0.5, 0.02, 0.0) - (100 * math.exp(-0.01) - 80)) < 1e-12   # dentro: valore intrinseco scontato
    assert p.bs_put(80, 100, 0.0, 0.02, 0.5) == 20.0 and p.bs_call(80, 100, 0.0, 0.02, 0.5) == 0.0


def test_delta_della_put_scelta_e_meno_030():
    for S, T, r, sig in [(100, 30 / 365, 0.02, 0.9), (2.5, 28 / 365, 0.001, 1.8), (50, 31 / 365, 0.05, 0.4)]:
        K = p.strike_delta(S, T, r, sig)
        assert abs(p.delta_put(S, K, T, r, sig) + 0.30) < 0.001
        d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / (sig * math.sqrt(T))
        assert abs(p.Ncdf(d1) - 0.70) < 0.001           # la call con la stessa K ha delta 0,70


def test_scadenza_il_venerdi_piu_vicino():
    date = pd.bdate_range("2016-01-04", "2016-12-30")
    e = p.scadenza(pd.Timestamp("2016-01-08"), 30, date)      # 7 febbraio (domenica): il venerdì più vicino è il 5
    assert e == pd.Timestamp("2016-02-05") and e.weekday() == 4


# ---------------------------------------------------------------- nessuno sguardo avanti
def test_ordine_all_apertura_dopo_il_giorno_rosso():
    ch = zigzag(40)
    ap = ch + 0.2
    M = mercato(ch, ap)
    s = sim(M)
    o = [x for x in s["ops"] if x["tipo"] == "put"][0]
    # primo giorno rosso: il 5 gennaio 2016 (chiusura sotto quella del 4); ordine il 6, al prezzo di apertura del 6
    assert o["ingresso"] == M.date[2] and abs(o["S_apertura"] - ap[2]) < 1e-12


def test_nessun_dato_dopo_l_ordine():
    a = zigzag(60)
    b = a.copy()
    b[20:] = b[20:] * 0.3 + 50        # il futuro dopo il giorno 20 è tutto diverso
    sa, sb = sim(mercato(a)), sim(mercato(b))
    limite = pd.bdate_range("2016-01-04", periods=20)[-1]      # ordini fino al giorno 19: usano la chiusura del 18 e l'apertura del 19
    pa = [o for o in sa["ops"] if o["tipo"] == "put" and o["ingresso"] <= limite]
    pb = [o for o in sb["ops"] if o["tipo"] == "put" and o["ingresso"] <= limite]
    assert len(pa) == len(pb) > 0
    for x, y in zip(pa, pb):
        assert x["ingresso"] == y["ingresso"] and x["K"] == y["K"] and x["prem"] == y["prem"] and x["sh"] == y["sh"]
    assert np.allclose(sa["equity"].iloc[:20].to_numpy(), sb["equity"].iloc[:20].to_numpy())


def test_obiettivo_5_per_cento_e_delta_delle_operazioni():
    s = sim(mercato(zigzag(120), vxn=60.0))
    put = [o for o in s["ops"] if o["tipo"] == "put"]
    assert put
    for o in put:
        assert (o["prem"] - 0.65 / 100.0) / o["K"] >= 0.05 - 1e-9
        assert abs(o["delta"] + 0.30) < 0.001


# ---------------------------------------------------------------- limiti
def test_limiti_30_e_70_per_cento():
    M = mercato(zigzag(160, 100.0, -0.3), vxn=70.0)
    s = sim(M)
    put = [o for o in s["ops"] if o["tipo"] == "put"]
    assert put
    eq = s["equity"]
    for o in put:
        i = M.date.get_loc(o["ingresso"])
        e0 = 100000.0 if i == 0 else float(eq.iloc[i - 1])
        assert o["K"] * o["sh"] <= 0.30 * e0 + 1e-6
        aperte = [q for q in put if q["ingresso"] <= o["ingresso"] and (pd.isna(q["chiusura"]) or q["chiusura"] > o["ingresso"])]
        assert sum(q["K"] * q["sh"] for q in aperte) <= 0.70 * e0 + 1e-6      # garanzie aperte, questa compresa, entro il 70%


def test_tre_aperture_al_mese_e_cinque_giorni():
    M = mercato(zigzag(250, 200.0, -0.4), vxn=80.0)
    s = sim(M)
    put = sorted([o for o in s["ops"] if o["tipo"] == "put"], key=lambda o: o["ingresso"])
    assert len(put) >= 6
    mesi = pd.Series([o["ingresso"].strftime("%Y-%m") for o in put]).value_counts()
    assert mesi.max() <= 3
    idx = [M.date.get_loc(o["ingresso"]) for o in put]
    assert all(b - a >= 5 for a, b in zip(idx[:-1], idx[1:]))


# ---------------------------------------------------------------- assegnazione
def test_put_in_perdita_assegnata_a_K_e_azioni_vendute_il_giorno_dopo():
    ch = np.concatenate([zigzag(3, 100.0, -1.0), np.full(60, 97.0)])
    ch[8:] = 20.0                       # crollo: a scadenza il fondo è molto sotto K
    M = mercato(ch, vxn=40.0)
    s = sim(M)
    ass = [o for o in s["ops"] if o["esito"] == "assegnata"]
    assert ass
    o = ass[0]
    assert o["assegnazione"] == o["exp"]
    i = M.date.get_loc(o["exp"])
    assert o["chiusura"] == M.date[i + 1]                    # vendute all'apertura del giorno di borsa dopo
    incasso = o["sh"] * M.t["TQQQ"]["O"][i + 1] * (1 - 0.0003) * (1 - p.SEC)
    atteso = o["sh"] * o["prem"] - 2 * o["sh"] * 0.65 / 100.0 - o["K"] * o["sh"] + incasso
    assert abs(o["pnl"] - atteso) < 1e-6
    assert o["pnl"] < 0


# ---------------------------------------------------------------- interessi
def test_conto_senza_operazioni_cresce_solo_dei_contanti():
    ch = 100.0 + np.arange(60)          # sempre in salita: nessun giorno rosso, nessuna put
    c = 0.03 / 252
    M = mercato(ch, c=c)
    s = sim(M)
    assert not s["ops"]
    assert np.allclose(s["rend"].to_numpy(), c)
    assert abs(s["equity"].iloc[-1] - 100000.0 * (1 + c) ** 60) < 1e-6


def test_la_garanzia_rende_come_i_contanti():
    ch = zigzag(30, 100.0, -0.2)
    c = 0.001
    M = mercato(ch, c=c, vxn=60.0)
    s = sim(M)
    put = [o for o in s["ops"] if o["tipo"] == "put"]
    assert put
    cassa = s["cassa"]
    giorni_op = set(o["ingresso"] for o in s["ops"]) | set(o["chiusura"] for o in s["ops"] if pd.notna(o["chiusura"]))
    trovato = 0
    for i in range(1, len(M.date)):
        if M.date[i] not in giorni_op and any(o["ingresso"] < M.date[i] for o in put):
            assert abs(cassa.iloc[i] / cassa.iloc[i - 1] - (1 + c)) < 1e-12
            trovato += 1
    assert trovato > 0


# ---------------------------------------------------------------- LEAP e RSI
def test_rsi_wilder_estremi():
    su = np.arange(1.0, 40.0)
    assert p.rsi_wilder(su)[-1] == 100.0
    assert p.rsi_wilder(su[::-1].copy())[-1] == 0.0


def test_leap_comprata_dopo_il_tocco_di_30_e_uscita_a_rsi_70():
    sal = 100 + 2.0 * np.arange(120)                    # 24 settimane in salita
    scen = sal[-1] - 3.0 * np.arange(1, 90)             # poi discesa forte: l'RSI tocca 30
    ch = np.concatenate([sal, scen])
    M = mercato(ch, vxn=10.0)                           # volatilità sotto il 50%: nessuna put, solo la LEAP
    s = sim(M, leap=True)
    L = [o for o in s["ops"] if o["tipo"] == "leap"]
    assert L and L[0]["costo"] <= 0.10 * 100000.0 * 1.0001 + 1e-6
    assert (L[0]["exp"] - L[0]["ingresso"]).days in range(362, 369)
    assert sum(o["costo"] for o in L if pd.isna(o["chiusura"])) <= 0.20 * s["equity"].max() + 1e-6
