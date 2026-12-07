"""La prova 72 (il prezzo contro il VWAP sulle candele da 5 minuti) senza rete: i minuti in candele da 5 minuti con un buco, il VWAP su
(H+L+C)/3 delle candele da 5 minuti che si somma dalla prima della seduta, l'ingresso alle 9:35, il giro all'apertura della candela dopo,
la chiusura uguale che non gira, il giro dell'ultima candela che non si fa, la chiusura alle 13:00, la chiusura all'asta, i costi di un
giro (due ordini), la misura «sopra contro sotto» con la candela dopo su un esempio fatto a mano, i dati completi sui minuti come la 71,
le letture della 71 ricalcolate uguali a quelle della 71, il rifiuto del periodo chiuso e il programma intero su dati finti (niente rete,
niente prezzi veri: tutti i valori sono inventati)."""
import shutil
from collections import Counter
from datetime import date, datetime, time

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca
from stock.prove import p001, p068, p068b, p071, p072
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

NY = "America/New_York"
PB = 1e-4
TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2026-12-31")])
G = date(2016, 3, 1)
DAL = date(2016, 2, 1)


def cal_di(giorni, anticipate=()):
    ap = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(9, 30))) for d in giorni]).tz_localize(NY)
    ch = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(13, 0) if d in anticipate else time(16, 0))) for d in giorni])
    return pd.DataFrame({"apertura": ap, "chiusura": ch.tz_localize(NY)}, index=pd.Index(list(giorni)))


def ns(giorno, h, m):
    return pd.Timestamp(datetime.combine(giorno, time(h, m)), tz=NY).as_unit("ns").value


def minuti_a_mano(giorno, righe, dalle=(9, 30), salta=()):
    """Minuti scritti a mano (apertura, massimo, minimo, chiusura, volume), uno per minuto dalle `dalle`; i minuti in `salta` mancano."""
    t0 = pd.Timestamp(datetime.combine(giorno, time(*dalle)), tz=NY)
    idx = [t0 + pd.Timedelta(minutes=i) for i in range(len(righe)) if i not in salta]
    x = [r for i, r in enumerate(righe) if i not in salta]
    return pd.DataFrame(x, columns=["open", "high", "low", "close", "volume"],
                        index=pd.DatetimeIndex(idx).tz_convert("UTC").rename("t")).astype(float)


def minuti_in_fila(giorno, quanti=390, base=100.0, passo=0.01):
    """Minuti consecutivi dalle 9:30: apertura base + i·passo, chiusura +0,01·segno del passo, massimo +0,05, minimo −0,05, volume 100."""
    t = pd.date_range(pd.Timestamp(datetime.combine(giorno, time(9, 30))), periods=quanti, freq="min").tz_localize(NY).tz_convert("UTC")
    o = base + np.arange(quanti) * passo
    c = o + np.sign(passo) * 0.01
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.05, "low": np.minimum(o, c) - 0.05, "close": c, "volume": 100.0},
                        index=t.rename("t"))


def candele(c, w, giorni=None, senza_minuto=(), k=None):
    """Candele da 5 minuti scritte a mano con il VWAP dato: la candela i (blocco k) si esegue all'apertura della candela dopo, alle 9:30 +
    5·(k + 1) minuti, al prezzo 101 + i; l'ultima candela di ogni giorno non ha la candela dopo."""
    n = len(c)
    giorni = giorni or [G] * n
    g64 = np.array(giorni, dtype="datetime64[D]")
    kk = np.zeros(n, dtype=np.int64)
    for i in range(1, n):
        kk[i] = kk[i - 1] + 1 if giorni[i] == giorni[i - 1] else 0
    if k is not None:
        kk = np.asarray(k, dtype=np.int64)
    ap = np.array([ns(d, 9, 30) for d in giorni], dtype=np.int64)
    ch = np.array([ns(d, 16, 0) for d in giorni], dtype=np.int64)
    ultima = np.r_[g64[1:] != g64[:-1], True]
    t = np.where(ultima, -1, ap + (kk + 1) * 5 * 60 * 10**9)
    t[list(senza_minuto)] = -1
    p = np.where(t >= 0, 101.0 + np.arange(n), np.nan)
    c = np.asarray(c, float)
    cd = p068.Candele(g64, kk, c.copy(), c.copy(), c.copy(), c, np.ones(n), t, p, ap, ch)
    cd.vwap = np.asarray(w, float)
    return cd


def righe(op):
    return [(int(r.verso), pytest.approx(float(r.p_in)), pytest.approx(float(r.p_out)), r.motivo) for r in op.itertuples()]


# --- le candele da 5 minuti e il VWAP ----------------------------------------------------------------------------------------------------
def test_i_minuti_in_candele_da_5_minuti_con_un_buco():
    # il blocco 9:30-9:35 intero; il 9:35-9:40 senza nessun minuto (il buco: niente candela); il 9:40-9:45 senza le 9:40 e le 9:44
    a = [(10.0, 10.5, 9.8, 10.2, 100.0), (10.2, 10.9, 10.1, 10.6, 200.0), (10.6, 10.7, 9.5, 9.9, 50.0), (9.9, 10.0, 9.7, 9.8, 0.0),
         (9.8, 10.1, 9.8, 10.0, 150.0)]
    b = [(11.0, 11.0, 11.0, 11.0, 70.0), (11.2, 11.5, 11.1, 11.4, 30.0), (11.4, 11.6, 10.9, 11.0, 40.0), (11.0, 11.3, 10.8, 11.1, 60.0),
         (11.1, 11.2, 11.0, 11.2, 80.0)]
    fuori = pd.concat([minuti_a_mano(G, a[:1], dalle=(9, 29)), minuti_a_mano(G, a[:1], dalle=(16, 0))])     # fuori dalla seduta
    m = pd.concat([minuti_a_mano(G, a), minuti_a_mano(G, b, dalle=(9, 40), salta=(0, 4)), fuori])
    cd = p072.candele_da_minuti(m, cal_di([G]))
    assert p068.MINUTI == 3 and p071.MINUTI == 1                             # le prove 68 e 71 restano con le loro candele
    assert len(cd) == 2 and list(cd.k) == [0, 2]                             # il blocco 1 (9:35-9:40) non c'è
    assert (cd.o[0], cd.h[0], cd.l[0], cd.c[0], cd.v[0]) == (10.0, 10.9, 9.5, 10.0, 500.0)
    assert (cd.o[1], cd.h[1], cd.l[1], cd.c[1], cd.v[1]) == (11.2, 11.6, 10.8, 11.1, 130.0)   # dal primo minuto presente all'ultimo
    assert cd.t_esec[0] == ns(G, 9, 41) and cd.p_esec[0] == cd.o[1] == 11.2  # la candela dopo: il suo primo minuto presente
    assert cd.t_esec[1] == -1 and np.isnan(cd.p_esec[1])                     # l'ultima: niente candela dopo
    assert p072.info_candele(cd) == {"giorni": {G}, "incompleti": 1, "candele": 2}
    assert p068.MINUTI == 3
    pieno = p072.candele_da_minuti(minuti_in_fila(G), cal_di([G]))
    assert len(pieno) == 78 and list(pieno.k) == list(range(78)) and p072.info_candele(pieno)["incompleti"] == 0
    assert pieno.t_esec[0] == ns(G, 9, 35) and pieno.t_esec[76] == ns(G, 15, 55) and pieno.t_esec[77] == -1


def test_il_vwap_hlc3_cumulato_sulle_candele_da_5_minuti():
    g2 = date(2016, 3, 2)
    a = [(10.0, 10.5, 9.8, 10.2, 100.0), (10.2, 10.9, 10.1, 10.6, 200.0), (10.6, 10.7, 9.5, 9.9, 50.0), (9.9, 10.0, 9.7, 9.8, 0.0),
         (9.8, 10.1, 9.8, 10.0, 150.0), (10.0, 10.3, 10.0, 10.3, 10.0), (10.3, 10.4, 10.2, 10.2, 20.0), (10.2, 10.2, 9.9, 9.9, 30.0),
         (9.9, 10.0, 9.9, 10.0, 40.0), (10.0, 10.8, 10.0, 10.7, 0.0), (10.7, 10.7, 10.6, 10.6, 25.0)]
    b = [(20.0, 22.0, 19.0, 21.0, 50.0), (21.0, 23.0, 20.0, 22.0, 150.0)]
    cd = p072.candele_da_minuti(pd.concat([minuti_a_mano(G, a), minuti_a_mano(g2, b)]), cal_di([G, g2]))
    assert len(cd) == 4 and list(cd.k) == [0, 1, 2, 0]
    tip = [(10.9 + 9.5 + 10.0) / 3, (10.8 + 9.9 + 10.7) / 3, (10.7 + 10.6 + 10.6) / 3]          # (H + L + C)/3 della candela da 5
    vol = [500.0, 100.0, 25.0]
    attesi = [tip[0], (tip[0] * 500 + tip[1] * 100) / 600, (tip[0] * 500 + tip[1] * 100 + tip[2] * 25) / 625]
    assert np.allclose(cd.vwap[:3], attesi) and np.allclose(cd.v[:3], vol)
    assert np.isclose(cd.vwap[3], (23.0 + 19.0 + 22.0) / 3)                  # riparte ogni giorno
    uno = p071.candele_da_minuti(minuti_a_mano(G, a), cal_di([G]))           # non il VWAP dei minuti letto ogni 5 minuti
    assert not np.isclose(uno.vwap[4], cd.vwap[0]) and not np.isclose(uno.vwap[9], cd.vwap[1])
    vuote = p072.candele_da_minuti(minuti_a_mano(G, [(1.0, 1.0, 1.0, 1.0, 0.0)] * 5), cal_di([G]))
    assert np.isnan(vuote.vwap[0]) and p072.lati(vuote.c, vuote.vwap).tolist() == [0]     # senza volume niente VWAP


# --- le operazioni -----------------------------------------------------------------------------------------------------------------------
def test_l_ingresso_alle_9_35_dalla_chiusura_della_prima_candela():
    cd = p072.candele_da_minuti(minuti_in_fila(G), cal_di([G]))              # sale tutto il giorno: la prima candela chiude sopra il VWAP
    assert cd.c[0] > cd.vwap[0]
    op, ev = p072.operazioni(cd, {G: 105.0}, DAL)
    assert righe(op) == [(1, 100.05, 105.0, "alla chiusura del giorno")] and ev.empty     # l'apertura del minuto delle 9:35
    assert op["t_in"].iloc[0] == ns(G, 9, 35) and op["t_out"].iloc[0] == ns(G, 16, 0) and op["minuti"].iloc[0] == 385.0
    cd = p072.candele_da_minuti(minuti_in_fila(G, passo=-0.01), cal_di([G]))     # scende: venduti alle 9:35
    op, _ = p072.operazioni(cd, {G: 95.0}, DAL)
    assert righe(op) == [(-1, 99.95, 95.0, "alla chiusura del giorno")] and op["t_in"].iloc[0] == ns(G, 9, 35)
    assert p072.operazioni(cd, {G: 95.0}, date(2016, 3, 2))[0].empty         # prima del giorno delle decisioni: niente


def test_il_giro_all_apertura_della_candela_dopo():
    m = minuti_a_mano(G, [(100.0, 100.0, 100.0, 100.0, 100.0)] * 4 + [(100.0, 101.0, 100.0, 101.0, 100.0)]    # 9:30: sopra
                      + [(100.5, 100.5, 99.0, 99.0, 100.0)] * 5        # 9:35: chiude sotto il VWAP → giro alle 9:40
                      + [(99.2, 99.2, 98.0, 98.0, 100.0)] * 5          # 9:40: ancora sotto → niente
                      + [(98.5, 105.0, 98.5, 105.0, 100.0)] * 5        # 9:45: chiude sopra → giro alle 9:50
                      + [(104.0, 104.5, 104.0, 104.5, 100.0)] * 5)     # 9:50: l'ultima
    cd = p072.candele_da_minuti(m, cal_di([G]))
    assert len(cd) == 5 and p072.lati(cd.c, cd.vwap).tolist() == [1, -1, -1, 1, 1]
    op, ev = p072.operazioni(cd, {G: 106.0}, DAL)
    assert righe(op) == [(1, 100.5, 99.2, "al giro"), (-1, 99.2, 104.0, "al giro"), (1, 104.0, 106.0, "alla chiusura del giorno")]
    assert list(op["t_in"]) == [ns(G, 9, 35), ns(G, 9, 40), ns(G, 9, 50)] and list(op["t_out"][:2]) == [ns(G, 9, 40), ns(G, 9, 50)]
    assert list(op["asta"]) == [False, False, True] and ev.empty
    # le 9:40 mancano: il giro si fa all'apertura della candela 9:40-9:45, cioè del suo primo minuto presente (le 9:41)
    senza = m.drop(m.index[10])
    op, _ = p072.operazioni(p072.candele_da_minuti(senza, cal_di([G])), {G: 106.0}, DAL)
    assert righe(op)[0] == (1, 100.5, 99.2, "al giro") and op["t_out"].iloc[0] == ns(G, 9, 41)
    op, _ = p072.operazioni(candele([11, 11, 9, 9, 11, 11], [10] * 6), {G: 200.0}, DAL)
    assert righe(op) == [(1, 101.0, 103.0, "al giro"), (-1, 103.0, 105.0, "al giro"), (1, 105.0, 200.0, "alla chiusura del giorno")]
    assert list(op["t_in"]) == [ns(G, 9, 35), ns(G, 9, 45), ns(G, 9, 55)]


def test_una_chiusura_uguale_al_vwap_non_gira_e_non_entra():
    op, ev = p072.operazioni(candele([11, 10, 10 + 1e-12, 11, 10], [10] * 5), {G: 200.0}, DAL)
    assert righe(op) == [(1, 101.0, 200.0, "alla chiusura del giorno")] and ev.empty
    op, ev = p072.operazioni(candele([10, 10, 9, 9], [10] * 4), {G: 200.0}, DAL)    # la prima candela uguale: si aspetta
    assert righe(op) == [(-1, 103.0, 200.0, "alla chiusura del giorno")] and op["t_in"].iloc[0] == ns(G, 9, 45)
    assert Counter(ev["evento"]) == {p072.EVENTI[0]: 1}
    op, ev = p072.operazioni(candele([10, 10, 10], [10] * 3), {G: 200.0}, DAL)       # mai un lato: niente
    assert op.empty and Counter(ev["evento"]) == {p072.EVENTI[2]: 1}


def test_il_giro_segnato_dall_ultima_candela_non_si_fa():
    caduta = minuti_in_fila(G)                                                # sale; l'ultimo minuto (15:59) crolla sotto il VWAP
    caduta.iloc[389, [2, 3]] = 50.0
    cd = p072.candele_da_minuti(caduta, cal_di([G]))
    assert len(cd) == 78 and p072.lati(cd.c, cd.vwap)[-1] == -1
    op, ev = p072.operazioni(cd, {G: 104.0}, DAL)
    assert righe(op) == [(1, 100.05, 104.0, "alla chiusura del giorno")] and Counter(ev["evento"]) == {p072.EVENTI[1]: 1}
    prima = minuti_in_fila(G)                                                 # la candela 15:50-15:55 crolla: il giro alle 15:55 si fa;
    prima.iloc[384, [2, 3]] = 50.0                                            # l'ultima chiude di nuovo sopra: quel giro non si fa
    cd = p072.candele_da_minuti(prima, cal_di([G]))
    assert p072.lati(cd.c, cd.vwap)[-2:].tolist() == [-1, 1]
    op, ev = p072.operazioni(cd, {G: 104.0}, DAL)
    assert righe(op) == [(1, 100.05, 103.85, "al giro"), (-1, 103.85, 104.0, "alla chiusura del giorno")]
    assert op["t_in"].iloc[1] == ns(G, 15, 55) and Counter(ev["evento"]) == {p072.EVENTI[1]: 1}
    op, ev = p072.operazioni(candele([11, 11, 9], [10] * 3), {G: 200.0}, DAL)
    assert righe(op) == [(1, 101.0, 200.0, "alla chiusura del giorno")] and Counter(ev["evento"]) == {p072.EVENTI[1]: 1}


def test_la_chiusura_anticipata_alle_13():
    g = date(2016, 11, 25)
    cd = p072.candele_da_minuti(minuti_in_fila(g, 400), cal_di([g], {g}))    # i minuti dopo le 13:00 non contano
    assert len(cd) == 42 and cd.k[-1] == 41 and cd.t_esec[-1] == -1 and cd.t_esec[-2] == ns(g, 12, 55)
    assert p072.info_candele(cd) == {"giorni": {g}, "incompleti": 0, "candele": 42}
    op, _ = p072.operazioni(cd, {g: 103.0}, DAL)
    assert righe(op) == [(1, 100.05, 103.0, "alla chiusura del giorno")]
    assert op["t_in"].iloc[0] == ns(g, 9, 35) and op["t_out"].iloc[0] == ns(g, 13, 0)


def test_la_chiusura_all_asta():
    d2 = date(2016, 3, 2)
    cd = candele([11, 11, 9, 9], [10] * 4, giorni=[G, G, d2, d2])
    op, ev = p072.operazioni(cd, {G: 150.0}, DAL)                            # il secondo giorno senza la barra al giorno: l'ultima candela
    assert righe(op) == [(1, 101.0, 150.0, "alla chiusura del giorno"), (-1, 103.0, 9.0, "alla chiusura del giorno")]
    assert list(op["t_out"]) == [ns(G, 16, 0), ns(d2, 16, 0)] and op["asta"].all()
    assert Counter(ev["evento"]) == {p072.EVENTI[3]: 1}                      # niente posizioni la notte: ogni giorno si chiude


# --- i costi -----------------------------------------------------------------------------------------------------------------------------
def test_i_costi_di_un_giro_sono_due_volte_quelli_di_un_uscita():
    d1, d2, prima = date(2016, 3, 1), date(2016, 3, 2), date(2016, 2, 29)
    un = p072.con_lordo(pd.DataFrame([(d1, 1, ns(d1, 9, 35), 100.0, ns(d1, 16, 0), 100.0, "alla chiusura del giorno", True,
                                      "prima ora", 385.0)], columns=p068.COLONNE_OP), "X")
    giro = p072.con_lordo(pd.DataFrame([(d2, 1, ns(d2, 9, 35), 100.0, ns(d2, 10, 0), 100.0, "al giro", False, "prima ora", 25.0),
                                        (d2, -1, ns(d2, 10, 0), 100.0, ns(d2, 16, 0), 100.0, "alla chiusura del giorno", True,
                                         "prima ora", 360.0)], columns=p068.COLONNE_OP), "X")
    c = Costi(minima=1.0)
    k1 = p072.conto_tre(un, [d1], prima, c, TASSI, "X")["out"]["costi"]["soldi"]
    k2 = p072.conto_tre(giro, [d2], prima, c, TASSI, "X")
    assert k1["commissioni"] == pytest.approx(2.0)                           # ingresso e uscita all'asta
    assert k2["out"]["costi"]["soldi"]["commissioni"] == pytest.approx(4.0)  # il giro: due ordini in più (chiusura e apertura)
    assert k2["out"]["costi doppi"]["soldi"]["commissioni"] == pytest.approx(8.0)   # i costi doppi
    s = Costi(mezzo_scarto=PB, slittamento=0.5 * PB)
    k = p072.conto_tre(giro, [d2], prima, s, TASSI, "X")
    q1 = 0.98 * 100_000 / 100
    q2 = 0.98 * (100_000 - 2 * q1 * 100 * 1.5 * PB) / 100
    assert k["out"]["costi"]["soldi"]["scarto e slittamento"] == pytest.approx(1.5 * PB * 100 * (2 * q1 + 2 * q2))
    assert k["out"]["costi doppi"]["soldi"]["scarto e slittamento"] == pytest.approx(
        2 * k["out"]["costi"]["soldi"]["scarto e slittamento"], rel=1e-3)
    p = {"out": k["out"]}
    assert p072.costi_per_lato(p) == pytest.approx(1.5, rel=1e-6)            # punti base per lato del valore scambiato


# --- la misura «sopra contro sotto» ------------------------------------------------------------------------------------------------------
def test_la_misura_sopra_contro_sotto_con_la_candela_dopo_su_un_esempio_fatto_a_mano():
    a, b = date(2016, 12, 30), date(2017, 1, 3)
    giorno_a = ([(10.0, 10.0, 10.0, 10.0, 100.0)] * 4 + [(10.0, 10.5, 10.0, 10.5, 100.0)]     # C 10,5 > VWAP 10,333: sopra
                + [(10.4, 10.4, 10.4, 10.4, 100.0)] * 4 + [(10.4, 10.4, 9.8, 9.8, 100.0)]     # C 9,8 < VWAP 10,167: sotto
                + [(10.0, 10.2, 10.0, 10.2, 100.0)] * 5)                                      # C 10,2 > VWAP 10,156: sopra (l'ultima)
    giorno_b = [(20.0, 21.0, 20.0, 21.0, 100.0)] * 5 + [(20.5, 20.5, 19.0, 19.0, 100.0)] * 5  # sopra, sotto (l'ultima)
    cd = p072.candele_da_minuti(pd.concat([minuti_a_mano(a, giorno_a), minuti_a_mano(b, giorno_b)]), cal_di([a, b]))
    assert np.allclose(cd.vwap[:3], [31 / 3, (31 / 3 + 10.0) / 2, (31 / 3 + 10.0 + 30.4 / 3) / 3])
    assert p072.lati(cd.c, cd.vwap).tolist() == [1, -1, 1, 1, -1]
    m = p072.sopra_sotto(cd, date(2016, 12, 1), date(2017, 1, 31))
    assert list(m.index) == ["2016", "2017", "tutto"]
    x = m.loc["2016"]
    assert (x["candele"], x["sopra"], x["sotto"], x["uguali"]) == (3, 2, 1, 0) and x["quota"] == pytest.approx(2 / 3)
    # la candela dopo, non il minuto dopo: 10,5 → 9,8 (la chiusura della candela 9:35-9:40), 9,8 → 10,2; l'ultima niente (niente notte)
    assert x["dollari_sopra"] == pytest.approx(9.8 - 10.5) and x["dollari_sotto"] == pytest.approx(10.2 - 9.8)
    assert x["pb_sopra"] == pytest.approx((9.8 / 10.5 - 1) / PB) and x["pb_sotto"] == pytest.approx((10.2 / 9.8 - 1) / PB)
    y = m.loc["2017"]
    assert (y["candele"], y["sopra"], y["sotto"]) == (2, 1, 1) and y["dollari_sopra"] == pytest.approx(19.0 - 21.0)
    assert y["dollari_sotto"] == 0.0
    t = m.loc["tutto"]
    assert (t["candele"], t["sopra"], t["sotto"]) == (5, 3, 2) and t["quota"] == pytest.approx(0.6)
    assert t["dollari_sopra"] == pytest.approx(-2.7) and t["dollari_sotto"] == pytest.approx(0.4)
    uno = p071.sopra_sotto(p071.candele_da_minuti(minuti_a_mano(a, giorno_a), cal_di([a])), a, a)     # sul minuto dopo è un'altra cosa
    assert uno.loc["tutto", "candele"] == 15 and uno.loc["tutto", "uguali"] == 4 and x["uguali"] == 0


# --- i dati completi (sui minuti, come la 71) --------------------------------------------------------------------------------------------
def _togli(f, simbolo, via):
    """Le fonti finte con i minuti del `simbolo` per cui `via` (sull'ora di New York senza fuso) è vero tolti."""
    def minuti(s, cal, giorni):
        m, fonte = f.minuti(s, cal, giorni)
        if s == simbolo:
            m = m[~via(pd.DatetimeIndex(m.index).tz_convert(NY).tz_localize(None))]
        return m, fonte
    return p072.Fonti(f.calendario, f.giorno, f.azioni, minuti)


def test_i_dati_completi_si_controllano_sui_minuti_come_la_71():
    f = p072.fonti_finte(fine=date(2016, 4, 29))
    tolti = (date(2016, 4, 4), date(2016, 4, 5))
    # un minuto ogni due nel pomeriggio: le candele da 5 minuti ci sono tutte, i minuti sono 330 dei 390 → incompleti
    dispari = (lambda t: (t.hour >= 12) & (t.minute % 2 == 1) & np.isin(t.date, tolti))
    c = p072.calcola_con(_togli(f, "SPY", dispari), TASSI)
    assert c["titoli"]["SPY"]["mancano"]["con candele per meno del 95% dei minuti della seduta"] == list(tolti)
    tre = (lambda t: (t.hour >= 12) & (t.minute % 2 == 1) & np.isin(t.date, (*tolti, date(2016, 4, 6))))
    with pytest.raises(SystemExit, match=r"^prova 72 fermata: dati incompleti di SPY .*con candele per meno del 95% dei minuti della "
                                         r"seduta 3 dei 65"):
        p072.calcola_con(_togli(f, "SPY", tre), TASSI)


def test_le_letture_della_71_ricalcolate_sono_quelle_della_71():
    f = p072.fonti_finte(fine=date(2016, 6, 30))
    c71, c72 = p071.calcola_con(f, TASSI), p072.calcola_con(f, TASSI)
    for s in p072.SIMBOLI:
        o71, p = c71["parti"][f"P071_{s}"]["ops"], c72["parti"][f"P072_{s}"]
        r = p["p071"]["tutto"]
        giri = int((o71["motivo"] == p071.MOTIVI[0]).sum())
        assert r["operazioni"] == len(o71) and r["giri"] == giri and r["giri_al_giorno"] == pytest.approx(giri / len(p["giorni"]))
        assert r["pb"] == pytest.approx(o71["lordo"].mean() / PB) and r["t"] == pytest.approx(p068.t_di(o71["lordo"].to_numpy(float)))
        assert r["t_giorno"] == pytest.approx(p068.t_di(o71.groupby("giorno")["lordo"].mean().to_numpy(float)))
        assert sum(x["operazioni"] for x in p["p071"]["anni"].values()) == len(o71)
        assert c72["titoli"][s]["mancano"] == c71["titoli"][s]["mancano"]      # gli stessi giorni incompleti della 71
        m71 = c71["titoli"][s]["misura"].loc["tutto"]
        assert c72["titoli"][s]["p071"]["misura"].equals(m71)
        assert p["riassunto"]["tutto"]["operazioni"] == len(p["ops"]) < len(o71)
    assert set(p072.scritti(c72["parti"]["P072_QQQ"]["p071"]["tutto"])) == set(p072.P071_SCRITTI["QQQ"])


# --- il periodo chiuso -------------------------------------------------------------------------------------------------------------------
def test_il_periodo_chiuso_si_rifiuta():
    p072.controlla_periodo(date(2016, 1, 1), date(2024, 12, 31))
    with pytest.raises(SystemExit, match="^prova 72 fermata: .*periodo chiuso comincia il 2025-01-01"):
        p072.controlla_periodo(date(2016, 2, 1), date(2025, 1, 2))
    with pytest.raises(SystemExit, match="^prova 72 fermata: x: .*1 nel periodo chiuso, il primo 2025-01-02.*niente si scrive"):
        p072.controlla_date([date(2024, 12, 31), date(2025, 1, 2)], p072.DATI_DAL, p072.FINO, "x")
    f = p072.fonti_finte(fine=date(2016, 4, 29))                              # le fonti finte danno anche tre giorni del gennaio 2025
    assert max(f.calendario().index) == date(2025, 1, 6)
    c = p072.calcola_con(f, TASSI)                                             # i tagli li tolgono
    assert c["cal"][-1] == date(2016, 4, 29)
    for p in c["parti"].values():
        assert max(p["g"]["costi"].index) <= p072.FINO and max(p["ops"]["giorno"]) <= p072.FINO
    assert all(max(t["giorni"]) <= p072.FINO for t in c["titoli"].values())


def test_un_taglio_saltato_ferma_la_prova(monkeypatch):
    monkeypatch.setattr(p068b, "taglia_ny", lambda df, dal, al: df)
    with pytest.raises(SystemExit, match="^prova 72 fermata: le barre al giorno di QQQ.*nel periodo chiuso, il primo 2025-01-02"):
        p072.calcola_con(p072.fonti_finte(fine=date(2016, 4, 29)), TASSI)


def test_senza_dati_ci_si_ferma_e_niente_si_scrive(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P072_*.csv"):                  # come prima del primo lancio (anche dopo il lancio vero)
        f.unlink()
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p072, "RISULTATI", tmp_path / "P072_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))

    def rotta(*a, **k):
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p068, "dtb3", rotta)
    monkeypatch.setattr(p072, "fonti_vere", lambda: pytest.fail("prima ci si ferma"))
    with pytest.raises(SystemExit, match=r"^prova 72 fermata: il tasso dei buoni del Tesoro.*FRED non risponde"):
        p072.main()
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    f = p072.fonti_finte(fine=date(2016, 3, 31))
    senza = p072.Fonti(f.calendario, f.giorno, f.azioni, lambda s, cal, g: (None, {}) if s == "SPY" else f.minuti(s, cal, g))
    monkeypatch.setattr(p072, "fonti_vere", lambda: senza)
    with pytest.raises(SystemExit, match="^prova 72 fermata: nessuna barra al minuto di SPY"):
        p072.main()
    assert not (tmp_path / "P072_risultati.md").exists() and not list((tmp_path / "serie").glob("P072_*"))


def test_dopo_il_lancio_vero_una_fermata_lascia_le_serie_come_erano(tmp_path, monkeypatch):
    """Dopo il lancio vero le serie P072_* sono committate (come le P071_* dal lancio del 7 dicembre): una fermata non le tocca e non
    scrive i risultati. Il contenuto delle serie qui è inventato: la fermata viene prima di ogni lettura."""
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for n in ("P072_QQQ", "P072_SPY", "P072_QQQ_miscela", "P072_SPY_miscela"):
        (tmp_path / "serie" / f"{n}.csv").write_text(f"data,{n}\n")
    prima = {f.name: f.read_bytes() for f in (tmp_path / "serie").iterdir()}
    assert {"P071_QQQ.csv", "P072_SPY_miscela.csv"} <= set(prima)
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p072, "RISULTATI", tmp_path / "P072_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    f = p072.fonti_finte(fine=date(2016, 3, 31))
    senza = p072.Fonti(f.calendario, f.giorno, f.azioni, lambda s, cal, g: (None, {}) if s == "QQQ" else f.minuti(s, cal, g))
    monkeypatch.setattr(p072, "fonti_vere", lambda: senza)
    with pytest.raises(SystemExit, match="^prova 72 fermata: nessuna barra al minuto di QQQ"):
        p072.main()
    assert not (tmp_path / "P072_risultati.md").exists()
    assert {f.name: f.read_bytes() for f in (tmp_path / "serie").iterdir()} == prima


# --- il programma intero su dati finti ---------------------------------------------------------------------------------------------------
FINE_TEST = date(2017, 3, 31)                 # la miscela della prova 25 comincia il 1° novembre 2016


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P072_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    assert {"P071_QQQ", "P071_SPY", "P068_indici_A"} <= prima
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p072, "RISULTATI", tmp_path / "P072_risultati.md")
    monkeypatch.setattr(p072, "fonti_vere", lambda: p072.fonti_finte(fine=FINE_TEST))
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p072.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p072, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p072.main()

    c = tenuto["c"]
    nomi = ["P072_QQQ", "P072_SPY"]
    assert list(c["parti"]) == nomi
    misc = p001.carica_serie()["P025_miscela"]
    for n in nomi:
        gc = c["parti"][n]["g"]["costi"]
        salvata = pd.read_csv(tmp_path / "serie" / f"{n}.csv", index_col=0)
        assert list(salvata.columns) == ["rendimento"]                           # solo rendimenti, mai prezzi
        assert np.allclose(salvata["rendimento"].to_numpy(), gc.to_numpy()) and max(pd.to_datetime(salvata.index).date) <= FINE_TEST
        comuni = misc.index.intersection(gc.index)
        m = pd.read_csv(tmp_path / "serie" / f"{n}_miscela.csv", index_col=0)["rendimento"]
        assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert sorted(f.stem for f in (tmp_path / "serie").glob("P072_*.csv")) == sorted([*nomi, *(n + "_miscela" for n in nomi)])
    assert len(viste) == 2 and all(set(t) == prima | set(nomi) | {n + "_miscela" for n in nomi} for _, t in viste)
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(c["parti"]["P072_QQQ"]["g"]["costi"], TASSI).to_numpy())
    for p in c["parti"].values():
        g = p["g"]
        assert p["giorni"][0] == date(2016, 2, 1) and p["prima"] == date(2016, 1, 29) and p["giorni"][-1] == FINE_TEST
        assert ((g["costi"] - p["zero"]["costi"]) > 0).all()                  # i contanti al tasso nelle ore senza posizione
        ops = p["ops"]
        assert len(ops) > 0 and set(ops["motivo"]) == set(p072.MOTIVI)
        assert (ops.groupby("giorno")["motivo"].apply(lambda x: (x == p072.MOTIVI[1]).sum()) == 1).all()   # una chiusura all'asta al giorno
        primi = ops.groupby("giorno")["t_in"].min()
        assert (np.array([ns(d, 9, 35) for d in primi.index]) <= primi.to_numpy()).all()       # mai prima delle 9:35
        minuti_dalle_930 = (ops["t_in"].to_numpy(np.int64) - np.array([ns(d, 9, 30) for d in ops["giorno"]])) / 6e10
        assert (minuti_dalle_930 % 5 == 0).mean() > 0.9                         # all'apertura di una candela da 5 minuti
        assert p["riassunto"]["tutto"]["giri_al_giorno"] < p["p071"]["tutto"]["giri_al_giorno"]
    assert date(2016, 3, 9) in c["parti"]["P072_QQQ"]["senza_candele"]       # QQQ finto senza minuti il 9 marzo 2016: in contanti
    assert c["titoli"]["SPY"]["mancano"]["senza la barra al giorno (l'asta)"] == [date(2016, 3, 10)]
    m = c["titoli"]["QQQ"]["misura"]
    assert list(m.index) == ["2016", "2017", "tutto"] and m.loc["tutto", "candele"] == m.loc[["2016", "2017"], "candele"].sum()
    assert set(c["corr"]["P072_QQQ"]) == {"P068_azioni_A", "P068_azioni_B", "P068_indici_A", "P068_indici_B", "P071_QQQ", "P071_SPY"}
    testo = (tmp_path / "P072_risultati.md").read_text()
    for pezzo in ("# Prova 72 — risultati", "ambiguità chiuse così", "Valgono le ambiguità chiuse della prova 71", "## I dati",
                  "## In breve", "## La previsione scritta prima", "circa 4-6", "fra 0 e 2", "sotto il 10%",
                  "## L'esame da sola e quello della miscela", "### P072_QQQ — QQQ", "### P072_SPY — SPY", "**Esito da sola**",
                  "Esito della miscela", "## Accanto alla prova 71", "1 minuto (prova 71, ricalcolata qui)",
                  "scritto in `P071_risultati.md`", "| Giri al giorno | ", "t sulla media di ogni giorno",
                  "### La misura dello studio sulle candele da 5 minuti", "La candela dopo una chiusura sopra",
                  "Le candele da 1 minuto (prova 71, ricalcolata)", "giri al giorno", "Il guadagno di un'operazione prima dei costi",
                  "Comprate contro vendute", "Per anno:", "Per anno, accanto alla prova 71", "I costi pagati", "Il 2020", "Il 2022",
                  "La correlazione con le prove 68 e 71", "P071_QQQ", "P068_indici_A", "## Esito", "Nel conto: 4 prove",
                  "**I dati completi**", "senza candele 1 (2016-03-09)", "Le candele da 5 minuti** (giorni con candele"):
        assert pezzo in testo, pezzo
    assert "La correlazione con la prova 68**" not in testo and "Il controllo dello studio, da leggere" not in testo
    assert "non rifà i numeri scritti" in testo                               # i dati finti non sono quelli della 71
    breve = testo.split("## In breve")[1].split("## L'esame")[0]
    assert "nan" not in breve and "2025-" not in testo


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p072, "RISULTATI", tmp_path / "P072_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    vera = p072.fonti_finte
    monkeypatch.setattr(p072, "fonti_finte", lambda: vera(fine=FINE_TEST))
    monkeypatch.setattr(p072, "fonti_vere", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("dtb3", "aspetta_fuori_dagli_ordini", "scarica"):
        monkeypatch.setattr(p068, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p072.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert all(n in out for n in ("P072_QQQ", "P072_SPY", "misura QQQ", "71:", "previsione QQQ", "correlazione con le prove 68 e 71"))
    assert not (tmp_path / "P072_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
