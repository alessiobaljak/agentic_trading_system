"""La prova 71 (il prezzo contro il VWAP sulle candele da 1 minuto) senza rete: le candele da 1 minuto e il VWAP su (H+L+C)/3 che si
somma dalla prima candela della seduta, l'ingresso alle 9:31, il giro all'apertura della candela dopo una chiusura dall'altra parte, la
chiusura uguale che non gira, la chiusura all'asta, i costi di un giro (due ordini), i costi dello studio e il suo controllo, la misura
«sopra contro sotto» su un esempio fatto a mano, la perdita massima dal capitale iniziale, la lettura dell'asta per le posizioni aperte
negli ultimi 5 minuti, i dati incompleti che fermano la prova, il rifiuto del periodo chiuso, le fermate e il programma intero su dati
finti (niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import shutil
from collections import Counter
from datetime import UTC, date, datetime, time

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca
from stock.prove import p001, p068, p068b, p071
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

NY = "America/New_York"
PB = 1e-4
TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2026-12-31")])
G = date(2016, 3, 1)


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
    """Minuti consecutivi dalle 9:30: apertura base + i·passo, chiusura +0,01·segno del passo, massimo +0,05, minimo −0,05."""
    t = pd.date_range(pd.Timestamp(datetime.combine(giorno, time(9, 30))), periods=quanti, freq="min").tz_localize(NY).tz_convert("UTC")
    o = base + np.arange(quanti) * passo
    c = o + np.sign(passo) * 0.01
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + 0.05, "low": np.minimum(o, c) - 0.05, "close": c, "volume": 100.0},
                        index=t.rename("t"))


def candele(c, w, giorni=None, senza_minuto=(), k=None):
    """Candele da 1 minuto scritte a mano con il VWAP dato: la candela i si esegue all'apertura del minuto dopo, al prezzo 101 + i (la
    candela dopo la i apre a 100 + (i + 1)); l'ultima candela di ogni giorno non ha il minuto dopo."""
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
    t = np.where(ultima, -1, ap + (kk + 1) * 60 * 10**9)
    t[list(senza_minuto)] = -1
    p = np.where(t >= 0, 101.0 + np.arange(n), np.nan)
    c = np.asarray(c, float)
    cd = p068.Candele(g64, kk, c.copy(), c.copy(), c.copy(), c, np.ones(n), t, p, ap, ch)
    cd.vwap = np.asarray(w, float)
    return cd


def righe(op):
    return [(int(r.verso), float(r.p_in), float(r.p_out), r.motivo) for r in op.itertuples()]


# --- le candele e il VWAP ----------------------------------------------------------------------------------------------------------------
def test_le_candele_da_1_minuto_e_il_vwap_hlc3_cumulato_dalla_prima_candela():
    g2 = date(2016, 3, 2)
    a = [(10.0, 12.0, 9.0, 11.0, 100.0), (11.0, 13.0, 10.0, 12.0, 300.0), (12.0, 12.5, 11.5, 12.0, 0.0), (12.0, 14.0, 11.0, 13.0, 50.0),
         (13.0, 13.0, 12.0, 12.5, 200.0)]
    b = [(20.0, 22.0, 19.0, 21.0, 50.0), (21.0, 23.0, 20.0, 22.0, 150.0), (22.0, 22.0, 21.0, 21.5, 10.0)]
    fuori = pd.concat([minuti_a_mano(G, a[:1], dalle=(9, 29)), minuti_a_mano(G, a[:1], dalle=(16, 0))])     # fuori dalla seduta
    m = pd.concat([minuti_a_mano(G, a, salta=(2,)), minuti_a_mano(g2, b), fuori])                        # le 9:32 del primo giorno mancano
    cd = p071.candele_da_minuti(m, cal_di([G, g2]))
    assert p068.MINUTI == 3                                                    # la prova 68 resta con le sue candele da 3 minuti
    assert len(cd) == 7 and list(cd.k) == [0, 1, 3, 4, 0, 1, 2]
    assert cd.t_esec[0] == ns(G, 9, 31) and cd.p_esec[0] == 11.0                # l'apertura del minuto dopo
    assert cd.t_esec[1] == ns(G, 9, 33) and cd.p_esec[1] == 12.0                # le 9:32 mancano: il primo minuto che c'è
    assert cd.t_esec[3] == -1 and np.isnan(cd.p_esec[3]) and cd.t_esec[-1] == -1
    tip = [(h + lo + c) / 3 for _, h, lo, c, _ in a]
    vol = [r[4] for r in a]
    attesi = [tip[0], (tip[0] * 100 + tip[1] * 300) / 400, (tip[0] * 100 + tip[1] * 300 + tip[3] * 50) / 450,
              (tip[0] * 100 + tip[1] * 300 + tip[3] * 50 + tip[4] * 200) / 650]
    assert vol[2] == 0.0 and np.allclose(cd.vwap[:4], attesi)                   # la somma dalla prima candela della seduta
    tb = [(h + lo + c) / 3 for _, h, lo, c, _ in b]
    assert np.allclose(cd.vwap[4:], [tb[0], (tb[0] * 50 + tb[1] * 150) / 200, (tb[0] * 50 + tb[1] * 150 + tb[2] * 10) / 210])  # riparte
    assert p071.info_candele(cd) == {"giorni": {G, g2}, "incompleti": 2, "candele": 7}
    vuote = p071.candele_da_minuti(minuti_a_mano(G, [(1.0, 1.0, 1.0, 1.0, 0.0)]), cal_di([G]))
    assert np.isnan(vuote.vwap[0]) and p071.lati(vuote.c, vuote.vwap).tolist() == [0]                  # senza volume niente VWAP


def test_i_lati_sopra_sotto_e_uguale_con_la_tolleranza():
    c = np.array([10.0, 10.0, 10.0, 10.0, 0.1])
    w = np.array([9.99, 10.01, 10.0 + 1e-12, np.nan, (0.1 + 0.1 + 0.1) / 3])
    assert w[4] != c[4] and p071.lati(c, w).tolist() == [1, -1, 0, 0, 0]


# --- le operazioni -----------------------------------------------------------------------------------------------------------------------
def test_l_ingresso_alle_9_31_dalla_chiusura_della_prima_candela():
    cd = p071.candele_da_minuti(minuti_in_fila(G), cal_di([G]))          # sale tutto il giorno: la prima candela chiude sopra il VWAP
    assert cd.c[0] > cd.vwap[0]
    op, ev = p071.operazioni(cd, {G: 105.0}, date(2016, 2, 1))
    assert righe(op) == [(1, pytest.approx(100.01), 105.0, "alla chiusura del giorno")] and ev.empty
    assert op["t_in"].iloc[0] == ns(G, 9, 31) and op["t_out"].iloc[0] == ns(G, 16, 0) and op["minuti"].iloc[0] == 389.0
    cd = p071.candele_da_minuti(minuti_in_fila(G, passo=-0.01), cal_di([G]))     # scende: venduti alle 9:31
    op, _ = p071.operazioni(cd, {G: 95.0}, date(2016, 2, 1))
    assert righe(op) == [(-1, pytest.approx(99.99), 95.0, "alla chiusura del giorno")] and op["t_in"].iloc[0] == ns(G, 9, 31)
    assert p071.operazioni(cd, {G: 95.0}, date(2016, 3, 2))[0].empty                 # prima del giorno delle decisioni: niente


def test_il_giro_all_apertura_della_candela_dopo_una_chiusura_dall_altra_parte():
    cd = candele([11, 11, 9, 9, 11, 11], [10] * 6)
    op, ev = p071.operazioni(cd, {G: 200.0}, date(2016, 2, 1))
    assert righe(op) == [(1, 101.0, 103.0, "al giro"), (-1, 103.0, 105.0, "al giro"), (1, 105.0, 200.0, "alla chiusura del giorno")]
    assert list(op["t_in"]) == [ns(G, 9, 31), ns(G, 9, 33), ns(G, 9, 35)] and list(op["t_out"][:2]) == [ns(G, 9, 33), ns(G, 9, 35)]
    assert list(op["asta"]) == [False, False, True] and ev.empty
    op, ev = p071.operazioni(candele([11, 11, 9], [10] * 3), {G: 200.0}, date(2016, 2, 1))    # il giro segnato dall'ultima candela
    assert righe(op) == [(1, 101.0, 200.0, "alla chiusura del giorno")] and Counter(ev["evento"]) == {p071.EVENTI[1]: 1}
    op, ev = p071.operazioni(candele([11, 9, 9, 9], [10] * 4, senza_minuto=[1]), {G: 200.0}, date(2016, 2, 1))
    # la candela 1 senza minuto dopo non gira; la 2 chiude ancora dall'altra parte: il giro all'apertura della 3
    assert righe(op) == [(1, 101.0, 103.0, "al giro"), (-1, 103.0, 200.0, "alla chiusura del giorno")]
    assert Counter(ev["evento"]) == {p071.EVENTI[1]: 1}


def test_una_chiusura_uguale_al_vwap_non_gira_e_non_entra():
    op, ev = p071.operazioni(candele([11, 10, 10 + 1e-12, 11, 10], [10] * 5), {G: 200.0}, date(2016, 2, 1))
    assert righe(op) == [(1, 101.0, 200.0, "alla chiusura del giorno")] and ev.empty
    op, ev = p071.operazioni(candele([10, 10, 9, 9], [10] * 4), {G: 200.0}, date(2016, 2, 1))    # la prima candela uguale: si aspetta
    assert righe(op) == [(-1, 103.0, 200.0, "alla chiusura del giorno")] and op["t_in"].iloc[0] == ns(G, 9, 33)
    assert Counter(ev["evento"]) == {p071.EVENTI[0]: 1}
    op, ev = p071.operazioni(candele([11, 11], [10] * 2, k=[1, 2]), {G: 200.0}, date(2016, 2, 1))   # la candela delle 9:30 manca
    assert righe(op) == [(1, 101.0, 200.0, "alla chiusura del giorno")] and Counter(ev["evento"]) == {p071.EVENTI[0]: 1}
    op, ev = p071.operazioni(candele([10, 10, 10], [10] * 3), {G: 200.0}, date(2016, 2, 1))       # mai un lato: niente
    assert op.empty and Counter(ev["evento"]) == {p071.EVENTI[2]: 1}


def test_la_chiusura_all_asta():
    d2 = date(2016, 3, 2)
    cd = candele([11, 11, 9, 9], [10] * 4, giorni=[G, G, d2, d2])
    op, ev = p071.operazioni(cd, {G: 150.0}, date(2016, 2, 1))           # il secondo giorno senza la barra al giorno: l'ultimo minuto
    assert righe(op) == [(1, 101.0, 150.0, "alla chiusura del giorno"), (-1, 103.0, 9.0, "alla chiusura del giorno")]
    assert list(op["t_out"]) == [ns(G, 16, 0), ns(d2, 16, 0)] and op["asta"].all()
    assert Counter(ev["evento"]) == {p071.EVENTI[3]: 1}                    # niente posizioni la notte: ogni giorno si chiude
    g = date(2016, 11, 25)                                                  # la chiusura alle 13:00
    cd = p071.candele_da_minuti(minuti_in_fila(g, 400), cal_di([g], {g}))
    op, _ = p071.operazioni(cd, {g: 103.0}, date(2016, 2, 1))
    assert len(cd) == 210 and op["t_out"].iloc[0] == ns(g, 13, 0) and op["p_out"].iloc[0] == 103.0


# --- i costi -----------------------------------------------------------------------------------------------------------------------------
def test_i_costi_di_un_giro_sono_due_volte_quelli_di_un_uscita():
    d1, d2, prima = date(2016, 3, 1), date(2016, 3, 2), date(2016, 2, 29)
    un = p071.con_lordo(pd.DataFrame([(d1, 1, ns(d1, 9, 31), 100.0, ns(d1, 16, 0), 100.0, "alla chiusura del giorno", True,
                                      "prima ora", 389.0)], columns=p068.COLONNE_OP), "X")
    giro = p071.con_lordo(pd.DataFrame([(d2, 1, ns(d2, 9, 31), 100.0, ns(d2, 10, 0), 100.0, "al giro", False, "prima ora", 29.0),
                                        (d2, -1, ns(d2, 10, 0), 100.0, ns(d2, 16, 0), 100.0, "alla chiusura del giorno", True,
                                         "prima ora", 360.0)], columns=p068.COLONNE_OP), "X")
    c = Costi(minima=1.0)
    k1 = p071.conto_tre(un, [d1], prima, c, TASSI, "X")["out"]["costi"]["soldi"]
    k2 = p071.conto_tre(giro, [d2], prima, c, TASSI, "X")
    assert k1["commissioni"] == pytest.approx(2.0)                         # ingresso e uscita all'asta
    assert k2["out"]["costi"]["soldi"]["commissioni"] == pytest.approx(4.0)        # il giro: due ordini in più (chiusura e apertura)
    assert k2["out"]["costi doppi"]["soldi"]["commissioni"] == pytest.approx(8.0)  # i costi doppi
    s = Costi(mezzo_scarto=PB, slittamento=0.5 * PB)
    k = p071.conto_tre(giro, [d2], prima, s, TASSI, "X")["out"]["costi"]
    q1 = 0.98 * 100_000 / 100
    w1 = 100_000 - 2 * q1 * 100 * 1.5 * PB
    q2 = 0.98 * w1 / 100
    assert k["soldi"]["scarto e slittamento"] == pytest.approx(1.5 * PB * 100 * (2 * q1 + 2 * q2))
    al_giro = 1.5 * PB * 100 * (q1 + q2)                                    # chiusura e riapertura allo stesso prezzo
    assert al_giro == pytest.approx(2 * 1.5 * PB * 100 * q1, rel=1e-3)
    assert k["valori"][d2] == pytest.approx(100_000 - 1.5 * PB * 100 * (2 * q1 + 2 * q2))


def test_i_costi_e_il_controllo_dello_studio():
    c = p071.COSTI_STUDIO
    assert c.commissione(100, 300.0) == pytest.approx(0.05) and c.commissione(1, 300.0) == pytest.approx(0.0005)   # senza minimo
    assert c.mezzo_scarto == 0 and c.slittamento == 0 and c.massima_percentuale is None
    cal = [date(2017, 12, 28), date(2017, 12, 29), date(2018, 1, 2), date(2018, 1, 3)]
    ops = p071.con_lordo(pd.DataFrame([
        (date(2017, 12, 29), 1, 0, 100.0, 1, 200.0, "alla chiusura del giorno", True, "prima ora", 389.0),   # prima dello studio
        (date(2018, 1, 2), 1, 0, 100.0, 1, 110.0, "al giro", False, "prima ora", 100.0),
        (date(2018, 1, 2), -1, 1, 110.0, 2, 110.0, "alla chiusura del giorno", True, "prima ora", 289.0)], columns=p068.COLONNE_OP), "QQQ")
    rett = pd.Series([50.0, 50.0, 55.0, 44.0], index=cal)
    st = p071.controllo_studio(ops, cal, rett, Costi(mezzo_scarto=PB, **p068.IB_FISSO))
    assert st["giorni"] == cal[2:] and st["prima"] == date(2017, 12, 29) and st["operazioni"] == 2 and st["giri"] == 1
    q1 = 0.98 * 25_000 / 100                                                # 245 azioni
    w1 = 25_000 + q1 * 10 - 2 * 245 * 0.0005
    q2 = 0.98 * w1 / 110
    fine = w1 - 2 * np.ceil(q2) * 0.0005
    s = st["conti"]["studio"]
    assert s["finale"] == pytest.approx(fine) and st["conti"]["senza"]["finale"] == pytest.approx(25_000 + q1 * 10)
    assert st["conti"]["prova"]["finale"] < s["finale"]
    assert s["guadagno"] == pytest.approx(fine / 25_000 - 1) and s["giorni"] == 2
    assert s["anno"] == pytest.approx((fine / 25_000) ** 126 - 1)          # (1 + guadagno)^(252 / giorni) − 1
    assert st["tenere"]["guadagno"] == pytest.approx(44 / 50 - 1) and st["tenere"]["perdita"] == pytest.approx(44 / 55 - 1)
    assert p071.controllo_studio(ops, [date(2016, 3, 1)], rett, c) is None


def test_la_perdita_massima_conta_anche_il_primo_giorno():
    assert p071.numeri(pd.Series([-0.10, 0.05]))["perdita"] == pytest.approx(-0.10)      # `dd` della prova 35 darebbe 0
    assert p071.numeri(pd.Series([0.10, -0.20]))["perdita"] == pytest.approx(-0.20)
    assert p071.numeri(pd.Series([0.05, 0.05]))["perdita"] == 0.0 and np.isnan(p071.numeri(pd.Series([], dtype=float))["perdita"])
    assert p071.perdita(pd.Series([-1.0, 0.0])) == -1.0                                     # un conto chiuso a zero
    cal = [date(2017, 12, 29), date(2018, 1, 2), date(2018, 1, 3)]
    ops = p071.con_lordo(pd.DataFrame([(date(2018, 1, 2), 1, 0, 100.0, 1, 90.0, "alla chiusura del giorno", True, "prima ora", 389.0)],
                                      columns=p068.COLONNE_OP), "QQQ")
    st = p071.controllo_studio(ops, cal, pd.Series([50.0, 45.0, 47.0], index=cal), p071.COSTI_STUDIO)
    s = st["conti"]["studio"]                                                 # il primo giorno (2 gennaio 2018) perde
    fine = 25_000 - 245 * 10 - 2 * 245 * 0.0005
    assert s["finale"] == pytest.approx(fine) and s["perdita"] == pytest.approx(fine / 25_000 - 1)
    assert st["tenere"]["perdita"] == pytest.approx(45 / 50 - 1)             # dalla chiusura del giorno prima


# --- l'asta per le posizioni aperte negli ultimi 5 minuti (da leggere) -------------------------------------------------------------------
def test_l_asta_per_le_posizioni_aperte_negli_ultimi_5_minuti():
    d2 = date(2016, 3, 2)
    # il primo giorno: comprati alle 9:31 a 101, giro alle 15:56 a 103 (venduti), l'ultima candela (15:59) non gira; il secondo comprati
    # alle 9:31 a 106 fino all'asta
    cd = candele([101, 101, 99, 99, 100.5, 107, 107], [100] * 7, giorni=[G] * 5 + [d2] * 2, k=[0, 1, 385, 386, 389, 0, 1])
    op, _ = p071.operazioni(cd, {G: 104.0, d2: 108.0}, date(2016, 2, 1))
    op = p071.con_lordo(op, "QQQ")
    assert righe(op) == [(1, 101.0, 103.0, "al giro"), (-1, 103.0, 104.0, "alla chiusura del giorno"),
                         (1, 106.0, 108.0, "alla chiusura del giorno")]
    assert op["t_in"].iloc[1] == ns(G, 15, 56)
    ultimo = p071.ultimi_minuti(cd)
    assert ultimo == {G: 100.5, d2: 107.0}
    a = p071.asta_tardi(op, ultimo)
    assert a["all_asta"] == 2 and a["tardi"] == 1
    assert a["pb_asta"] == pytest.approx(-(104 / 103 - 1) / PB) and a["somma_asta"] == pytest.approx(a["pb_asta"])
    assert a["pb_ultimo"] == pytest.approx(-(100.5 / 103 - 1) / PB)
    diff = [-(104 / 100.5 - 1) / PB, (108 / 107 - 1) / PB]
    assert a["differenza"] == pytest.approx(np.mean(diff)) and a["differenza_assoluta"] == pytest.approx(np.mean(np.abs(diff)))
    g = date(2016, 11, 25)                                                    # la chiusura alle 13:00: dalle 12:55
    x = pd.DataFrame([(g, 1, ns(g, 12, 55), 100.0, ns(g, 13, 0), 101.0, "alla chiusura del giorno", True, "ultima ora", 5.0),
                      (g, 1, ns(g, 12, 54), 100.0, ns(g, 13, 0), 101.0, "alla chiusura del giorno", True, "ultima ora", 6.0),
                      (g, 1, ns(g, 12, 58), 100.0, ns(g, 12, 59), 101.0, "al giro", False, "ultima ora", 1.0)], columns=p068.COLONNE_OP)
    y = p071.asta_tardi(x, {g: 100.0})
    assert y["all_asta"] == 2 and y["tardi"] == 1 and y["pb_asta"] == pytest.approx(100.0)
    vuoto = p071.asta_tardi(pd.DataFrame(columns=p068.COLONNE_OP), {})
    assert vuoto["all_asta"] == 0 and vuoto["tardi"] == 0 and np.isnan(vuoto["pb_asta"])


# --- i dati completi ---------------------------------------------------------------------------------------------------------------------
def test_i_giorni_incompleti_e_la_tolleranza():
    g1, g2, g3, g4 = date(2016, 3, 1), date(2016, 3, 2), date(2016, 3, 3), date(2016, 11, 25)
    m = pd.concat([minuti_in_fila(g1, 390).iloc[list(range(150)) + list(range(165, 390))],   # una sosta di 15 minuti: 375, passa
                   minuti_in_fila(g2, 370), minuti_in_fila(g3, 371), minuti_in_fila(g4, 199)])
    cd = p071.candele_da_minuti(m, cal_di([g1, g2, g3, g4], {g4}))
    assert p071.giorni_parziali(cd) == [g2, g4]                                # 370 di 390 e 199 di 210: sotto il 95%
    assert p071.giorni_parziali(p071.candele_da_minuti(minuti_in_fila(g4, 200), cal_di([g4], {g4}))) == []
    assert p071.mancanti([g1, g2, g3], [np.datetime64(g2), pd.Timestamp(g3)]) == [g1]
    p071.controlla_completi({"senza candele": [g1, g2], "x": []}, 3, "di QQQ")
    with pytest.raises(SystemExit, match=r"^prova 71 fermata: dati incompleti di QQQ: senza candele 3 dei 4 giorni del calendario "
                                         r"\(il primo 2016-03-01\) \(se ne tollerano 2 per tipo\).*niente si scrive"):
        p071.controlla_completi({"senza candele": [g3, g1, g2], "x": [g1]}, 4, "di QQQ")


def _togli(f, simbolo, via):
    """Le fonti finte con i minuti del `simbolo` per cui `via` (sull'ora di New York senza fuso) è vero tolti."""
    def minuti(s, cal, giorni):
        m, fonte = f.minuti(s, cal, giorni)
        if s == simbolo:
            m = m[~via(pd.DatetimeIndex(m.index).tz_convert(NY).tz_localize(None))]
        return m, fonte
    return p071.Fonti(f.calendario, f.giorno, f.azioni, minuti)


def test_i_dati_incompleti_fermano_la_prova_e_niente_si_scrive(tmp_path, monkeypatch):
    f = p071.fonti_finte(fine=date(2017, 1, 31))
    senza_2016 = _togli(f, "QQQ", lambda t: t.year == 2016)                   # un anno di minuti che manca (Alpaca lo rende vuoto)
    with pytest.raises(SystemExit, match=r"dati incompleti di QQQ dal 2016-02-01 al 2017-01-31: senza candele 239 dei 261 giorni "
                                         r"del calendario \(il primo 2016-02-01\)"):
        p071.calcola_con(senza_2016, TASSI)
    f = p071.fonti_finte(fine=date(2016, 4, 29))                               # la barra al giorno dello SPY: il 10 marzo manca già
    tolti = (date(2016, 4, 4), date(2016, 4, 5))

    def giorno(simboli):
        b = f.giorno(simboli)
        return {s: (x[~np.isin(p068b.giorni_ny(x), tolti)] if s == "SPY" else x) for s, x in b.items()}
    con_due = p071.Fonti(f.calendario, giorno, f.azioni, lambda *a: pytest.fail("prima dei minuti ci si ferma"))
    with pytest.raises(SystemExit, match=r"dati incompleti di SPY .*senza la barra al giorno \(l'asta\) 3 dei 65 giorni.*2016-03-10"):
        p071.calcola_con(con_due, TASSI)
    pomeriggio = (lambda t: (t.hour >= 14) & (t.hour < 16) & np.isin(t.date, tolti))  # due giorni con 270 minuti di 390: si tollerano
    c = p071.calcola_con(_togli(f, "SPY", pomeriggio), TASSI)
    assert c["titoli"]["SPY"]["mancano"]["con candele per meno del 95% dei minuti della seduta"] == list(tolti)
    tre = (lambda t: (t.hour >= 14) & (t.hour < 16) & np.isin(t.date, (*tolti, date(2016, 4, 6))))
    with pytest.raises(SystemExit, match=r"dati incompleti di SPY .*con candele per meno del 95% dei minuti della seduta 3 dei 65"):
        p071.calcola_con(_togli(f, "SPY", tre), TASSI)
    # dal programma intero: niente si scrive
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p071, "RISULTATI", tmp_path / "P071_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    monkeypatch.setattr(p071, "fonti_vere", lambda: senza_2016)
    with pytest.raises(SystemExit, match=r"^prova 71 fermata: dati incompleti di QQQ"):
        p071.main()
    assert not (tmp_path / "P071_risultati.md").exists() and sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


# --- la misura «sopra contro sotto» ------------------------------------------------------------------------------------------------------
def test_la_misura_sopra_contro_sotto_su_un_esempio_fatto_a_mano():
    a, b = date(2016, 12, 30), date(2017, 1, 3)
    cd = candele([10, 11, 10.5, 9, 20, 21, 19], [10.2, 10.4, 10.5, 10, 19, 20, 20], giorni=[a] * 4 + [b] * 3)
    # il 30 dicembre: sotto, sopra, uguale, sotto (l'ultima: niente minuto dopo, niente notte); il 3 gennaio: sopra, sopra, sotto
    m = p071.sopra_sotto(cd, date(2016, 12, 1), date(2017, 1, 31))
    assert list(m.index) == ["2016", "2017", "tutto"]
    x = m.loc["2016"]
    assert (x["candele"], x["sopra"], x["sotto"], x["uguali"]) == (4, 1, 2, 1) and x["quota"] == pytest.approx(0.25)
    assert x["dollari_sopra"] == pytest.approx(-0.5) and x["dollari_sotto"] == pytest.approx(1.0)       # 11→10,5; 10→11 (e 9: niente)
    assert x["dollari_uguali"] == pytest.approx(-1.5)
    assert x["pb_sopra"] == pytest.approx((10.5 / 11 - 1) / PB) and x["pb_sotto"] == pytest.approx(1_000.0)
    assert x["pb_uguali"] == pytest.approx((9 / 10.5 - 1) / PB)
    y = m.loc["2017"]
    assert (y["candele"], y["sopra"], y["sotto"]) == (3, 2, 1) and y["quota"] == pytest.approx(2 / 3)
    assert y["dollari_sopra"] == pytest.approx(1 - 2) and y["dollari_sotto"] == pytest.approx(0.0)
    assert y["pb_sopra"] == pytest.approx(500 + (19 / 21 - 1) / PB)
    t = m.loc["tutto"]
    assert (t["candele"], t["sopra"], t["sotto"], t["uguali"]) == (7, 3, 3, 1) and t["quota"] == pytest.approx(3 / 7)
    assert t["dollari_sopra"] == pytest.approx(-1.5) and t["dollari_sotto"] == pytest.approx(1.0)
    solo = p071.sopra_sotto(cd, a, date(2016, 12, 31))
    assert list(solo.index) == ["2016", "tutto"] and solo.loc["tutto", "dollari_sotto"] == pytest.approx(1.0)


# --- il periodo chiuso -------------------------------------------------------------------------------------------------------------------
def test_il_periodo_chiuso_si_rifiuta():
    p071.controlla_periodo(date(2016, 1, 1), date(2024, 12, 31))
    with pytest.raises(SystemExit, match="periodo chiuso comincia il 2025-01-01"):
        p071.controlla_periodo(date(2016, 2, 1), date(2025, 1, 2))
    p071.controlla_date([date(2016, 2, 1), np.datetime64("2024-12-31"), pd.Timestamp("2020-03-16")], p071.DATI_DAL, p071.FINO, "x")
    with pytest.raises(SystemExit, match="1 nel periodo chiuso, il primo 2025-01-02.*niente si scrive"):
        p071.controlla_date([date(2024, 12, 31), date(2025, 1, 2)], p071.DATI_DAL, p071.FINO, "x")
    assert max(p068.ANNI) == 2024 and p068.AL_UTC == datetime(2025, 1, 1, 5, tzinfo=UTC)     # i minuti e le barre si chiedono fino al 2024
    f = p071.fonti_finte(fine=date(2016, 4, 29))                          # le fonti finte danno anche tre giorni del gennaio 2025
    assert max(f.calendario().index) == date(2025, 1, 6) and max(p068b.giorni_ny(f.giorno(["QQQ"])["QQQ"])) == date(2025, 1, 6)
    c = p071.calcola_con(f, TASSI)                                         # i tagli li tolgono
    assert c["cal"][-1] == date(2016, 4, 29) and c["studio"] is None
    for p in c["parti"].values():
        assert max(p["g"]["costi"].index) <= p071.FINO and max(p["ops"]["giorno"]) <= p071.FINO
    assert all(max(t["giorni"]) <= p071.FINO for t in c["titoli"].values())


def test_un_taglio_saltato_ferma_la_prova(monkeypatch):
    monkeypatch.setattr(p068b, "taglia_ny", lambda df, dal, al: df)
    with pytest.raises(SystemExit, match="le barre al giorno di QQQ.*nel periodo chiuso, il primo 2025-01-02"):
        p071.calcola_con(p071.fonti_finte(fine=date(2016, 4, 29)), TASSI)


# --- le fermate --------------------------------------------------------------------------------------------------------------------------
def test_senza_dati_ci_si_ferma_e_niente_si_scrive(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P071_*.csv"):                  # come prima del primo lancio (le serie del lancio vero sono committate)
        f.unlink()
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p071, "RISULTATI", tmp_path / "P071_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))

    def rotta(*a, **k):
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p068, "dtb3", rotta)
    monkeypatch.setattr(p071, "fonti_vere", lambda: pytest.fail("prima ci si ferma"))
    with pytest.raises(SystemExit, match=r"^prova 71 fermata: il tasso dei buoni del Tesoro.*FRED non risponde"):
        p071.main()
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    f = p071.fonti_finte(fine=date(2016, 3, 31))
    tardi = p071.Fonti(lambda: f.calendario()[f.calendario().index >= date(2016, 1, 5)], f.giorno, f.azioni, f.minuti)
    monkeypatch.setattr(p071, "fonti_vere", lambda: tardi)
    with pytest.raises(SystemExit, match=r"^prova 71 fermata: il calendario .* deve cominciare entro il 2016-01-04"):
        p071.main()
    senza = p071.Fonti(f.calendario, f.giorno, f.azioni, lambda s, cal, g: (None, {}) if s == "SPY" else f.minuti(s, cal, g))
    with pytest.raises(SystemExit, match="nessuna barra al minuto di SPY"):
        p071.calcola_con(senza, TASSI)
    assert not (tmp_path / "P071_risultati.md").exists() and not list((tmp_path / "serie").glob("P071_*"))


# --- il programma intero su dati finti ---------------------------------------------------------------------------------------------------
FINE_TEST = date(2018, 2, 28)                 # la miscela della prova 25 comincia il 1° novembre 2016; lo studio il 2 gennaio 2018


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P071_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p071, "RISULTATI", tmp_path / "P071_risultati.md")
    monkeypatch.setattr(p071, "fonti_vere", lambda: p071.fonti_finte(fine=FINE_TEST))
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p071.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p071, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p071.main()

    c = tenuto["c"]
    nomi = ["P071_QQQ", "P071_SPY"]
    assert list(c["parti"]) == nomi
    misc = p001.carica_serie()["P025_miscela"]
    for n in nomi:
        gc = c["parti"][n]["g"]["costi"]
        salvata = pd.read_csv(tmp_path / "serie" / f"{n}.csv", index_col=0)["rendimento"]
        assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and max(pd.to_datetime(salvata.index).date) <= FINE_TEST
        comuni = misc.index.intersection(gc.index)
        m = pd.read_csv(tmp_path / "serie" / f"{n}_miscela.csv", index_col=0)["rendimento"]
        assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert len(viste) == 2 and all(set(t) == prima | set(nomi) | {n + "_miscela" for n in nomi} for _, t in viste)
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(c["parti"]["P071_QQQ"]["g"]["costi"], TASSI).to_numpy())
    for p in c["parti"].values():
        g = p["g"]
        assert p["giorni"][0] == date(2016, 2, 1) and p["prima"] == date(2016, 1, 29) and p["giorni"][-1] == FINE_TEST
        chiusi = p068b.azzerati(p["out"])                                    # i conti a zero si chiudono (le commissioni minime)
        prima_di = min(chiusi.values(), default=date.max)
        aperti = [d < prima_di for d in g["costi"].index]
        assert (g["costi doppi"] < g["costi"])[aperti].mean() > 0.9 and (g["costi"] <= g["senza costi"] + 1e-15)[aperti].all()
        if "costi doppi" in chiusi:
            assert p["out"]["costi doppi"]["valori"].iloc[-1] == 0 and not p["e"]["condizioni"][2] and not p["e"]["passa"]
            assert (g["costi doppi"][[d > chiusi["costi doppi"] for d in g["costi doppi"].index]] == 0).all()
        assert ((g["costi"] - p["zero"]["costi"]) > 0).all()                  # i contanti al tasso nelle ore senza posizione
        ops = p["ops"]
        assert len(ops) > 0 and set(ops["motivo"]) == set(p071.MOTIVI)
        assert (ops.groupby("giorno")["motivo"].apply(lambda x: (x == p071.MOTIVI[1]).sum()) == 1).all()   # una chiusura all'asta al giorno
        primi = ops.groupby("giorno")["t_in"].min()
        assert (np.array([ns(g, 9, 31) for g in primi.index]) <= primi.to_numpy()).all()
        assert set(p["spy"].index) == set(g["costi"].index) - {date(2016, 3, 10), date(2016, 3, 11)}   # lo SPY finto senza il 10 marzo
    assert date(2016, 3, 9) in c["parti"]["P071_QQQ"]["senza_candele"]       # QQQ finto senza minuti il 9 marzo 2016: in contanti
    assert c["titoli"]["QQQ"]["mancano"]["senza candele"] == [date(2016, 3, 9)]  # entro la tolleranza: si elencano
    assert c["titoli"]["SPY"]["mancano"]["senza la barra al giorno (l'asta)"] == [date(2016, 3, 10)]
    assert all(p["asta_tardi"]["tardi"] > 0 and p["asta_tardi"]["all_asta"] == len(set(p["ops"]["giorno"])) for p in c["parti"].values())
    st = c["studio"]
    assert st["giorni"][0] == date(2018, 1, 2) and st["giorni"][-1] == FINE_TEST and st["operazioni"] > 0
    assert st["conti"]["senza"]["finale"] > st["conti"]["studio"]["finale"] > st["conti"]["prova"]["finale"]
    m = c["titoli"]["QQQ"]["misura"]
    assert list(m.index) == ["2016", "2017", "2018", "tutto"] and m.loc["tutto", "candele"] == m.loc[["2016", "2017", "2018"], "candele"].sum()
    assert c["titoli"]["QQQ"]["misura_studio"].loc["tutto", "candele"] == m.loc["2018", "candele"]
    assert set(c["corr_68"]["P071_QQQ"]) == {"P068_azioni_A", "P068_azioni_B", "P068_indici_A", "P068_indici_B"}
    testo = (tmp_path / "P071_risultati.md").read_text()
    for pezzo in ("# Prova 71 — risultati", "ambiguità chiuse così", "## I dati", "## In breve", "## L'esame da sola e quello della miscela",
                  "### P071_QQQ — QQQ", "### P071_SPY — SPY", "**Esito da sola**", "Esito della miscela", "L'alfa contro lo SPY",
                  "## Il controllo dello studio", "Rifatto: i costi dello studio", "+671.0%", "Tenere QQQ: rifatto",
                  "### La misura dello studio sui nostri dati", "Lo studio, dichiarato", "Il periodo dello studio (2018-01-02 → 2023-09-28)",
                  "giri al giorno", "Il guadagno di un'operazione prima dei costi", "t sulla media di ogni giorno", "Comprate contro vendute",
                  "Per anno:", "Per ora del giorno", "Le uscite", "I costi pagati", "Il 2020", "Il 2022", "La correlazione con la prova 68",
                  "P068_indici_A", "## Esito", "Nel conto: 4 prove", "**I dati completi**", "senza candele 1 (2016-03-09)",
                  "L'asta per le posizioni aperte negli ultimi 5 minuti", "alla chiusura dell'ultimo minuto"):
        assert pezzo in testo, pezzo
    breve = testo.split("## In breve")[1].split("## L'esame")[0]
    assert "nan" not in breve and "2025-" not in testo


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p071, "RISULTATI", tmp_path / "P071_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    vera = p071.fonti_finte
    monkeypatch.setattr(p071, "fonti_finte", lambda: vera(fine=FINE_TEST))
    monkeypatch.setattr(p071, "fonti_vere", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("dtb3", "aspetta_fuori_dagli_ordini", "scarica"):
        monkeypatch.setattr(p068, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p071.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert all(n in out for n in ("P071_QQQ", "P071_SPY", "studio QQQ 2018-01-02", "misura QQQ"))
    assert not (tmp_path / "P071_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
