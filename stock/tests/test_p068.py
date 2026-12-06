"""La prova 68 (la EMA a 9 contro il VWAP sulle candele da 3 minuti) senza rete: le candele a blocchi fissi dalle 9:30 e il minuto dopo, le
chiusure alle 13:00, la EMA continua e i frazionamenti, il VWAP che riparte ogni giorno, gli incroci dalla seconda candela, le varianti A
e B, l'uscita sulla media e all'asta, i costi per ordine e le parti rimesse uguali ogni giorno, i contanti nelle ore senza posizione, lo
scarto di IWM e DIA, l'archivio dei minuti e la ripresa, le fermate senza dati e il programma intero su dati finti (niente rete, niente
prezzi veri: tutti i valori sono inventati)."""
import shutil
from collections import Counter
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.dati import alpaca, archivio
from stock.prove import p001, p027, p068
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

NY = "America/New_York"
PB = 1e-4
TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2025-01-31")])
G = date(2016, 3, 1)


def cal_di(giorni, anticipate=()):
    ap = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(9, 30))) for d in giorni]).tz_localize(NY)
    ch = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(13, 0) if d in anticipate else time(16, 0))) for d in giorni])
    return pd.DataFrame({"apertura": ap, "chiusura": ch.tz_localize(NY)}, index=pd.Index(list(giorni)))


def minuti_di(giorno, quanti=390, dalle=time(9, 30), base=100.0, passo=0.01):
    """Minuti consecutivi: apertura base + i·passo, massimo +0,05, minimo −0,05, chiusura +0,01, volume 100 + i."""
    t = pd.date_range(pd.Timestamp(datetime.combine(giorno, dalle)), periods=quanti, freq="min").tz_localize(NY).tz_convert("UTC")
    i = np.arange(quanti)
    o = base + i * passo
    return pd.DataFrame({"open": o, "high": o + 0.05, "low": o - 0.05, "close": o + 0.01, "volume": 100.0 + i}, index=t.rename("t"))


def ns(giorno, h, m):
    return pd.Timestamp(datetime.combine(giorno, time(h, m)), tz=NY).as_unit("ns").value


def candele(c, e, w, low=None, high=None, giorni=None, senza_minuto=()):
    """Candele scritte a mano (un giorno o più): la candela i si esegue all'apertura del minuto dopo il suo blocco, al prezzo 100 + i;
    l'ultima candela di ogni giorno non ha il minuto dopo."""
    n = len(c)
    giorni = giorni or [G] * n
    g64 = np.array(giorni, dtype="datetime64[D]")
    k = np.zeros(n, dtype=np.int64)
    for i in range(1, n):
        k[i] = k[i - 1] + 1 if giorni[i] == giorni[i - 1] else 0
    ap = np.array([ns(d, 9, 30) for d in giorni], dtype=np.int64)
    ch = np.array([ns(d, 16, 0) for d in giorni], dtype=np.int64)
    ultima = np.r_[g64[1:] != g64[:-1], True]
    t = ap + (k + 1) * 180 * 10**9
    t = np.where(ultima, -1, t)
    t[list(senza_minuto)] = -1
    p = np.where(t >= 0, 100.0 + np.arange(n), np.nan)
    c = np.asarray(c, float)
    cd = p068.Candele(g64, k, c.copy(), np.asarray(high if high is not None else c, float), np.asarray(low if low is not None else c, float),
                      c, np.ones(n), t, p, ap, ch)
    cd.ema, cd.vwap = np.asarray(e, float), np.asarray(w, float)
    return cd


def righe(op):
    return [(int(r.verso), float(r.p_in), float(r.p_out), r.motivo) for r in op.itertuples()]


# --- le candele -------------------------------------------------------------------------------------------------------------------------
def test_le_candele_a_blocchi_fissi_dalle_9_30_e_il_minuto_dopo():
    m = minuti_di(G)
    fuori = pd.concat([minuti_di(G, 3, time(9, 27)), minuti_di(G, 2, time(16, 0))])      # prima e dopo la seduta: non contano
    doppio = m.iloc[[1]].assign(volume=5_000.0)                                               # 9:31 ripetuto: vale l'ultimo
    togli = [4, 6, 7, 8]                                                                      # 9:34 e tutto il blocco 9:36-9:38
    x = pd.concat([m.drop(m.index[togli]), fuori, doppio])
    cd = p068.candele_da_minuti(x, cal_di([G]))
    assert len(cd) == 129 and list(cd.k[:4]) == [0, 1, 3, 4] and cd.k[-1] == 129
    o = m["open"].to_numpy()
    assert cd.o[0] == o[0] and cd.c[0] == o[2] + 0.01 and cd.h[0] == o[2] + 0.05 and cd.l[0] == o[0] - 0.05
    assert cd.v[0] == 100 + 5_000 + 102 and cd.c[1] == o[5] + 0.01 and cd.v[1] == 103 + 105 and cd.o[1] == o[3]
    assert cd.t_esec[0] == ns(G, 9, 33) and cd.p_esec[0] == o[3]                             # il minuto dopo il blocco
    assert cd.t_esec[1] == ns(G, 9, 39) and cd.p_esec[1] == o[9]                             # 9:36-9:38 mancano: il primo che c'è
    assert cd.t_esec[-1] == -1 and np.isnan(cd.p_esec[-1])                                    # l'ultima candela: niente minuto dopo
    assert (cd.apertura == ns(G, 9, 30)).all() and (cd.chiusura == ns(G, 16, 0)).all()
    assert p068.info_candele(cd) == {"giorni": {G}, "incompleti": 1, "candele": 129}


def test_la_chiusura_alle_13_ha_70_candele_e_i_minuti_fuori_seduta_non_contano():
    g = date(2016, 11, 25)
    cd = p068.candele_da_minuti(minuti_di(g, 400), cal_di([g], {g}))
    assert len(cd) == 70 and cd.k[-1] == 69 and cd.t_esec[-1] == -1
    assert (cd.chiusura == ns(g, 13, 0)).all() and p068.info_candele(cd)["incompleti"] == 0
    assert len(p068.candele_da_minuti(minuti_di(date(2016, 11, 26)), cal_di([g], {g}))) == 0        # un giorno fuori dal calendario


def test_la_ema_a_9_continua_e_riscalata_al_frazionamento():
    assert np.allclose(p068.ema_continua(np.array([10.0, 11.0, 12.0]), np.ones(3)), [10.0, 10.2, 10.56])
    d1, d2 = date(2016, 6, 3), date(2016, 6, 6)
    g = np.array([d1, d1, d2, d2], dtype="datetime64[D]")
    f = p068.fattori(g, [(d2, 4.0)])
    assert list(f) == [4.0, 4.0, 1.0, 1.0]
    assert np.allclose(p068.ema_continua(np.array([40.0, 44.0, 11.0, 12.0]), f), [40.0, 40.8, 10.36, 10.688])
    # dai minuti: il primo giorno a 4 volte il prezzo, il frazionamento 4:1 riscala la EMA all'apertura del secondo
    m = pd.concat([minuti_di(d1, base=400.0, passo=0.04), minuti_di(d2)])
    cd = p068.con_indicatori(p068.candele_da_minuti(m, cal_di([d1, d2])), p068.frazionamenti(pd.DataFrame(
        [{"data": d2, "tipo": "frazionamento", "rapporto": 4.0, "importo": 0.0}, {"data": d1, "tipo": "dividendo", "rapporto": 1.0,
                                                                                  "importo": 1.0}])))
    i = 130
    assert cd.ema[0] == cd.c[0] and cd.ema[1] == pytest.approx(0.2 * cd.c[1] + 0.8 * cd.c[0])
    assert cd.ema[i] == pytest.approx(0.2 * cd.c[i] + 0.8 * cd.ema[i - 1] / 4)                   # continua, nelle azioni di oggi
    senza = p068.con_indicatori(p068.candele_da_minuti(m, cal_di([d1, d2])))
    assert senza.ema[i] == pytest.approx(0.2 * cd.c[i] + 0.8 * senza.ema[i - 1])                # senza frazionamento: non riscalata


def test_il_vwap_della_seduta_riparte_ogni_giorno():
    g = np.array(["2016-03-01"] * 3 + ["2016-03-02"] * 2, dtype="datetime64[D]")
    o, h, lo, c = (np.array(x, float) for x in ([10, 11, 12, 20, 21], [12, 13, 14, 22, 23], [9, 10, 11, 19, 20], [11, 12, 13, 21, 22]))
    v = np.array([100.0, 300.0, 0.0, 50.0, 150.0])
    w = p068.vwap_della_seduta(g, o, h, lo, c, v)
    tip = (o + h + lo + c) / 4
    assert w[0] == tip[0] and w[1] == pytest.approx((tip[0] * 100 + tip[1] * 300) / 400) and w[2] == w[1]
    assert w[3] == tip[3] and w[4] == pytest.approx((tip[3] * 50 + tip[4] * 150) / 200)
    assert np.isnan(p068.vwap_della_seduta(g[:1], o[:1], h[:1], lo[:1], c[:1], np.zeros(1))[0])


# --- i segnali e le operazioni ---------------------------------------------------------------------------------------------------------
def test_variante_a_all_incrocio_l_uscita_sulla_media_e_all_asta():
    e = [10.0] * 8
    w = [9, 11, 11, 9, 9, 9, 11, 11]                 # sotto alla 1, sopra alla 3, sotto alla 6
    c = [10, 10, 10.5, 10, 9.5, 10, 10, 10]           # la 2 chiude sopra la media (esce la vendita), la 4 sotto (esce l'acquisto)
    op, ev = p068.operazioni(candele(c, e, w), {G: 200.0}, "A", date(2016, 2, 1))
    assert righe(op) == [(-1, 101.0, 102.0, "sulla media"), (1, 103.0, 104.0, "sulla media"), (-1, 106.0, 200.0, "alla chiusura del giorno")]
    assert list(op["asta"]) == [False, False, True] and op["t_out"].iloc[-1] == ns(G, 16, 0)
    assert op["t_in"].iloc[0] == ns(G, 9, 36) and op["minuti"].iloc[0] == 3.0 and list(op["fascia"]) == ["prima ora"] * 3
    assert ev.empty
    assert p068.operazioni(candele(c, e, w), {G: 200.0}, "A", date(2016, 3, 2))[0].empty      # prima del giorno delle decisioni: niente


def test_l_incrocio_si_guarda_dalla_seconda_candela_dello_stesso_giorno():
    d2 = date(2016, 3, 2)
    cd = candele([10] * 4, [10] * 4, [11, 11, 9, 9], giorni=[G, G, d2, d2])       # sotto ieri, sopra alla prima di oggi: non è un incrocio
    assert p068.operazioni(cd, {G: 200.0, d2: 200.0}, "A", date(2016, 2, 1))[0].empty
    cd = candele([10] * 4, [10] * 4, [11, 11, 10, 9])                               # uguale alla 2 (non sopra), sopra alla 3
    op, ev = p068.operazioni(cd, {G: 200.0}, "A", date(2016, 2, 1))
    assert op.empty and Counter(ev["evento"]) == {p068.EVENTI[0]: 1}                # l'incrocio all'ultima candela: nessun ingresso


def test_variante_a_gira_la_posizione_all_incrocio_contrario_con_due_ordini():
    cd = candele([10, 10, 10.2, 10], [10] * 4, [11, 9, 11, 11])        # sopra alla 1; sotto alla 2, con la chiusura ancora sopra la media
    op, _ = p068.operazioni(cd, {G: 200.0}, "A", date(2016, 2, 1))
    assert righe(op) == [(1, 101.0, 102.0, "all'incrocio contrario"), (-1, 102.0, 200.0, "alla chiusura del giorno")]
    v = p068.conto([G], date(2016, 2, 29), lambda d: ["X"], 1, {"X": p068.per_giorno(op)}, {"X": Costi(minima=1.0)})
    assert v["soldi"]["commissioni"] == pytest.approx(4.0)         # quattro ordini da 1 dollaro: l'uscita e il nuovo ingresso sono due


def test_variante_b_al_primo_ritorno_un_ingresso_per_incrocio():
    e = [10.0] * 8
    w = [11] + [9] * 7                                                         # sopra alla 1
    low = [10, 9.9, 10.1, 9.95, 9.9, 10, 10, 10]
    c = [10, 10.1, 10.2, 10.05, 10.1, 9.9, 10.1, 10.1]
    op, ev = p068.operazioni(candele(c, e, w, low=low), {G: 200.0}, "B", date(2016, 2, 1))
    # la candela dell'incrocio non è un ritorno; la 2 non tocca; la 3 è il primo ritorno; la 4 no (un ingresso per incrocio); esce alla 5
    assert righe(op) == [(1, 103.0, 105.0, "sulla media")] and ev.empty
    # l'incrocio contrario chiude l'attesa: il ritorno d'acquisto alla 3 non vale; la vendita al ritorno della 4, l'uscita all'ultima
    w = [11, 9, 11, 11, 11, 11]
    low, high = [10, 10, 10, 9.9, 9.8, 10], [10, 10, 10, 10.1, 10.1, 10.2]
    c = [10, 10, 10, 10.1, 9.9, 10.2]
    op, ev = p068.operazioni(candele(c, [10.0] * 6, w, low=low, high=high), {G: 200.0}, "B", date(2016, 2, 1))
    assert righe(op) == [(-1, 104.0, 200.0, "sulla media")] and list(op["asta"]) == [True]
    assert Counter(ev["evento"]) == {p068.EVENTI[3]: 1}
    # già dentro nella stessa direzione: la posizione resta, l'ingresso è consumato
    w = [11, 9, 9, 11, 9, 9, 9]
    low = [10, 10, 9.9, 10, 10, 9.9, 10]
    c = [10, 10, 10.1, 10.1, 10.1, 10.1, 10.1]
    op, ev = p068.operazioni(candele(c, [10.0] * 7, w, low=low), {G: 200.0}, "B", date(2016, 2, 1))
    assert righe(op) == [(1, 102.0, 200.0, "alla chiusura del giorno")] and Counter(ev["evento"]) == {p068.EVENTI[2]: 1}


def test_senza_il_minuto_dopo_e_senza_la_barra_al_giorno():
    cd = candele([10, 10, 10, 9.5, 10], [10] * 5, [11, 9, 9, 9, 9], senza_minuto=[3])
    op, ev = p068.operazioni(cd, {}, "A", date(2016, 2, 1))                  # l'uscita della 3 senza minuto dopo: all'asta
    assert righe(op) == [(1, 101.0, 10.0, "sulla media")] and op["asta"].iloc[0]          # senza la barra al giorno: l'ultimo minuto
    assert Counter(ev["evento"]) == {p068.EVENTI[3]: 1, p068.EVENTI[4]: 1}
    cd = candele([10] * 4, [10] * 4, [11, 9, 9, 9], senza_minuto=[1])
    op, ev = p068.operazioni(cd, {G: 200.0}, "A", date(2016, 2, 1))
    assert op.empty and Counter(ev["evento"]) == {p068.EVENTI[1]: 1}


def test_la_fascia_oraria_dell_ingresso():
    ap, ch = ns(G, 9, 30), ns(G, 16, 0)
    assert [p068.fascia(ns(G, h, m), ap, ch) for h, m in ((9, 33), (10, 29), (10, 30), (14, 59), (15, 0), (15, 57))] == [
        "prima ora", "prima ora", "metà giornata", "metà giornata", "ultima ora", "ultima ora"]
    g = date(2016, 11, 25)
    assert p068.fascia(ns(g, 12, 0), ns(g, 9, 30), ns(g, 13, 0)) == "ultima ora"


# --- il conto ---------------------------------------------------------------------------------------------------------------------------
def test_i_costi_per_ordine_e_le_parti_rimesse_uguali_ogni_giorno():
    c = Costi(mezzo_scarto=PB, slittamento=0.5 * PB, **p068.IB_FISSO)
    d1, d2 = date(2016, 3, 1), date(2016, 3, 2)
    ops = {"X": {d1: [(1, 100.0, 101.0, 60.0)], d2: [(-1, 300.0, 297.0, 30.0), (1, 297.0, 300.0, 30.0)]}, "Y": {}}
    out = p068.conto([d1, d2], date(2016, 2, 29), lambda d: ["X", "Y"], 2, ops, {"X": c, "Y": c})
    # giorno 1: parte di 50'000, 490 azioni; 2,45 dollari di commissioni per lato, 1,5 punti base di scarto e slittamento
    w = 50_000 + 490 * 1.0 - 2.45 - 49_000 * 1.5 * PB - 2.45 - 49_490 * 1.5 * PB
    assert out["valori"][d1] == pytest.approx(w + 50_000)
    assert out["fuori"][d1] == pytest.approx(1 - 60 / (2 * 1440 * 1))
    # giorno 2: le parti di nuovo uguali; la seconda operazione per il 98% della parte dopo la prima
    p = out["valori"][d1] / 2
    q1 = 0.98 * p / 300
    w1 = p + q1 * 3 - c.commissione(np.ceil(q1), 300) - c.commissione(np.ceil(q1), 297) - q1 * (300 + 297) * 1.5 * PB
    q2 = 0.98 * w1 / 297
    w2 = w1 + q2 * 3 - c.commissione(np.ceil(q2), 297) - c.commissione(np.ceil(q2), 300) - q2 * (297 + 300) * 1.5 * PB
    assert out["valori"][d2] == pytest.approx(w2 + p)
    assert out["rendimenti"][d2] == pytest.approx((w2 + p) / out["valori"][d1] - 1)
    zero = p068.conto([d1, d2], date(2016, 2, 29), lambda d: ["X", "Y"], 2, ops, {"X": Costi(), "Y": Costi()})
    doppi = p068.conto([d1, d2], date(2016, 2, 29), lambda d: ["X", "Y"], 2, ops, {"X": c.raddoppiati(), "Y": c.raddoppiati()})
    assert zero["valori"][d1] == pytest.approx(100_490) and doppi["valori"][d1] < out["valori"][d1] < zero["valori"][d1]
    assert doppi["soldi"]["commissioni"] == pytest.approx(2 * out["soldi"]["commissioni"], rel=0.01)


def test_le_commissioni_sulle_azioni_per_eccesso():
    soldi = {"commissioni": 0.0, "scarto e slittamento": 0.0, "scambiato": 0.0}
    c = Costi(**p068.IB_FISSO)
    assert p068.costo(163.3, 300.0, c, soldi) == pytest.approx(1.0)                  # 164 azioni × 0,005 = 0,82: il minimo di 1 dollaro
    assert p068.costo(400.2, 10.0, c, soldi) == pytest.approx(401 * 0.005)            # per eccesso: 401 azioni
    assert soldi["scambiato"] == pytest.approx(163.3 * 300 + 400.2 * 10)
    with pytest.raises(ValueError, match="parti"):
        p068.conto([G], date(2016, 2, 29), lambda d: ["A", "B", "C"], 2, {}, {})


def test_i_contanti_nelle_ore_senza_posizione():
    d0, d1, d2 = date(2016, 2, 26), date(2016, 2, 29), date(2016, 3, 1)
    r = pd.Series([0.001, -0.002], index=[d1, d2])
    g = p068.con_i_contanti(r, {d1: 0.9, d2: 1.0}, d0, TASSI)
    cc = contanti([d0, d1, d2], TASSI)
    assert g[d1] == pytest.approx(0.001 + 0.9 * 0.02 / 360 * 3) and g[d2] == pytest.approx(-0.002 + cc[d2])


# --- lo scarto ---------------------------------------------------------------------------------------------------------------------------
def test_lo_scarto_di_iwm_e_dia_e_delle_azioni():
    mezzi, info, senza = p068.mezzi_scarti({"IWM": [PB] * 19 + [3 * PB, np.nan], "DIA": [2 * PB] * 19},
                                           {"AAPL": 0.81 * PB, "FB": 1.34 * PB, "SMCI": 20.06 * PB}, ["AAPL", "META", "XYZ"])
    assert mezzi["IWM"] == pytest.approx(0.5 * PB) and info["IWM"] == (20, pytest.approx(PB))
    assert mezzi["DIA"] == p068.MEZZO_SCARTO_NON_MISURATO == PB and info["DIA"][0] == 19
    assert mezzi["SPY"] == pytest.approx(0.185 * PB) and mezzi["QQQ"] == pytest.approx(0.28 * PB)
    assert mezzi["AAPL"] == pytest.approx(0.405 * PB) and mezzi["META"] == pytest.approx(0.67 * PB)
    assert mezzi["XYZ"] == pytest.approx(10.03 * PB) and senza == ["XYZ"]
    giorni = [d.date() for d in pd.bdate_range("2016-01-04", "2016-12-30")]
    assert p068.primi_del_trimestre(giorni) == [date(2016, 1, 4), date(2016, 4, 1), date(2016, 7, 1), date(2016, 10, 3)]


def test_lo_scarto_misurato_si_riprende(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068, "aspetta_fuori_dagli_ordini", lambda: None)
    giorni = [date(2016, 1, 4), date(2016, 4, 1)]
    cal = cal_di(giorni)
    chieste = []

    def quotazioni(simbolo, inizio, fine, feed="sip", massimo=None):
        chieste.append((simbolo, inizio))
        assert fine - inizio == timedelta(minutes=5)
        t = pd.date_range(pd.Timestamp(inizio), periods=5, freq="min") + pd.Timedelta(seconds=30)
        return pd.DataFrame({"bid": 99.99, "ask": 100.01, "bid_size": 1, "ask_size": 1}, index=t.rename("t"))
    monkeypatch.setattr(alpaca, "quotazioni", quotazioni)
    out = p068.scarti_veri(["IWM", "DIA"], giorni, cal)
    assert len(chieste) == 12 and {s for s, _ in chieste} == {"IWM", "DIA"}
    assert len(out["IWM"]) == 30 and np.allclose(out["IWM"], 2 * PB)
    assert chieste[0][1] == datetime(2016, 1, 4, 15, 0, tzinfo=UTC)                     # le 10:00 di New York
    assert p068.scarti_veri(["IWM", "DIA"], giorni, cal) == out and len(chieste) == 12      # già misurato: niente rete

    def rete(*a, **k):
        raise alpaca.ErroreAlpaca("rete: ConnectionError")
    monkeypatch.setattr(alpaca, "quotazioni", rete)
    with pytest.raises(SystemExit, match="quotazioni per lo scarto.*rete"):
        p068.scarti_veri(["IWM", "DIA", "SPY"], giorni, cal)


# --- l'archivio dei minuti, le fermate --------------------------------------------------------------------------------------------------
def test_i_minuti_dall_archivio_o_scaricati_per_anno(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068, "aspetta_fuori_dagli_ordini", lambda: None)
    giorni = [date(2016, 12, 29), date(2016, 12, 30), date(2017, 1, 3), date(2017, 1, 4)]
    cal = cal_di(giorni)
    tutti = {g: pd.concat([minuti_di(g, 400, time(9, 20)), minuti_di(g, 5, time(16, 0))]) for g in giorni}
    archivio.salva(pd.concat([tutti[g] for g in giorni[:3]]), "SPY", "1Min_raw")       # l'archivio: il 2016 tutto, il 2017 a metà
    chieste = []

    def barre(simbolo, timeframe, inizio, fine, rettifica="raw", feed="sip", asof=None):
        chieste.append((simbolo, timeframe, inizio, rettifica))
        x = pd.concat(tutti.values())
        return x[(x.index >= pd.Timestamp(inizio)) & (x.index < pd.Timestamp(fine))]
    monkeypatch.setattr(alpaca, "barre", barre)
    m, fonte = p068.minuti_veri("SPY", cal, giorni)
    assert fonte == {2016: "archivio delle prove 1-23", 2017: "scaricate"}
    assert chieste == [("SPY", "1Min", datetime(2017, 1, 1, 5, tzinfo=UTC), "raw")]
    salvato = archivio.carica("SPY", "p068_1Min_2017")
    assert len(salvato) == 2 * 390                                                      # solo la seduta
    assert len(m) == 2 * 405 + 2 * 390
    assert len(p068.candele_da_minuti(m, cal)) == 4 * 130
    m2, _ = p068.minuti_veri("SPY", cal, giorni)                                       # la ripresa: niente rete
    assert len(chieste) == 1 and len(m2) == len(m)
    monkeypatch.setattr(alpaca, "barre", lambda *a, **k: (_ for _ in ()).throw(alpaca.ErroreAlpaca("rete: ConnectionError")))
    with pytest.raises(SystemExit, match="barre al minuto di QQQ, 2016"):
        p068.minuti_veri("QQQ", cal, giorni)


def test_il_tempo_massimo_dello_scarico(monkeypatch):
    monkeypatch.setattr(p068, "_INIZIO", [datetime.now(UTC) - timedelta(minutes=281)])
    with pytest.raises(SystemExit, match="riprende da dove si è fermato"):
        p068.controlla_tempo()
    monkeypatch.setattr(p068, "_INIZIO", [datetime.now(UTC)])
    p068.controlla_tempo()


def test_senza_dati_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068, "RISULTATI", tmp_path / "P068_risultati.md")
    monkeypatch.setattr(p068, "aspetta_fuori_dagli_ordini", lambda: None)
    monkeypatch.setattr(p027, "aspetta_fuori_dagli_ordini", lambda: None)

    def rotta(chi):
        def f(*a, **k):
            raise ConnectionError(f"{chi} non risponde")
        return f
    mai = lambda *a, **k: pytest.fail("prima ci si ferma")
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, mai)
    monkeypatch.setattr(p068, "dtb3", rotta("FRED"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p068.main()
    monkeypatch.setattr(p068, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))
    with pytest.raises(SystemExit, match="non copre"):
        p068.main()
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    monkeypatch.setattr(alpaca, "calendario", rotta("il calendario di Alpaca"))
    with pytest.raises(SystemExit, match="calendario dei giorni di borsa di Alpaca.*il calendario di Alpaca non risponde"):
        p068.main()
    cal_df = p068.fonti_finte(fine=date(2016, 3, 31)).calendario()
    monkeypatch.setattr(alpaca, "calendario", lambda *a, **k: cal_df[cal_df.index >= date(2016, 1, 5)])
    with pytest.raises(SystemExit, match="deve cominciare entro il 2016-01-04"):
        p068.main()
    monkeypatch.setattr(alpaca, "calendario", lambda *a, **k: cal_df)

    def rete(*a, **k):
        raise alpaca.ErroreAlpaca("rete: ConnectionError")
    monkeypatch.setattr(alpaca, "barre_di_piu", rete)
    monkeypatch.setattr(alpaca, "barre", rete)
    with pytest.raises(SystemExit, match="errori passeggeri di Alpaca per SPY, QQQ, IWM, DIA"):
        p068.main()
    assert not (tmp_path / "P068_risultati.md").exists()
    f = p068.fonti_finte(fine=date(2016, 3, 31))
    senza_spy = p068.Fonti(f.calendario, f.universo, f.giorno, f.azioni,
                           lambda s, cal, g: (None, {}) if s == "SPY" else f.minuti(s, cal, g), f.scarti)
    with pytest.raises(SystemExit, match="nessuna barra al minuto di SPY"):
        p068.calcola_con(senza_spy, TASSI)
    senza_giorno = p068.Fonti(f.calendario, f.universo, lambda simboli: {**f.giorno(simboli), "SPY": None}, f.azioni, f.minuti, f.scarti)
    with pytest.raises(SystemExit, match="mancano le barre al giorno dello SPY"):
        p068.calcola_con(senza_giorno, TASSI)
    finti, fonte = p068.tassi_dei_buoni(finta=True)
    assert (finti == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti ------------------------------------------------------------------------------------------------
FINE_TEST = date(2017, 1, 31)                 # la miscela della prova 25 comincia il 1° novembre 2016


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P068_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    monkeypatch.setattr(p068, "RISULTATI", tmp_path / "P068_risultati.md")
    monkeypatch.setattr(p068, "fonti_vere", lambda: p068.fonti_finte(fine=FINE_TEST))
    monkeypatch.setattr(p068, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p068.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p068, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p068.main()

    c = tenuto["c"]
    nomi = [p068.nome_serie(g, v) for g in p068.GRUPPI for v in p068.VARIANTI]
    assert list(c["parti"]) == nomi == ["P068_indici_A", "P068_indici_B", "P068_azioni_A", "P068_azioni_B"]
    misc = p001.carica_serie()["P025_miscela"]
    for n in nomi:
        gc = c["parti"][n]["g"]["costi"]
        salvata = pd.read_csv(tmp_path / "serie" / f"{n}.csv", index_col=0)["rendimento"]
        assert np.allclose(salvata.to_numpy(), gc.to_numpy())
        comuni = misc.index.intersection(gc.index)
        m = pd.read_csv(tmp_path / "serie" / f"{n}_miscela.csv", index_col=0)["rendimento"]
        assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert len(viste) == 4 and all(set(t) == prima | set(nomi) | {n + "_miscela" for n in nomi} for _, t in viste)
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(c["parti"][nomi[0]]["g"]["costi"], TASSI).to_numpy())
    ind, az = c["parti"]["P068_indici_A"], c["parti"]["P068_azioni_B"]
    assert ind["giorni"][0] == date(2016, 2, 1) and ind["prima"] == date(2016, 1, 29) and ind["giorni"][-1] == FINE_TEST
    assert az["giorni"][0] == date(2016, 5, 2) and az["prima"] == date(2016, 4, 29)
    assert set(ind["ops"]["simbolo"]) == set(p068.INDICI)
    el = c["elenchi"]
    assert all(s in el[f"{g:%Y-%m}"] for g, s in zip(az["ops"]["giorno"], az["ops"]["simbolo"]))
    assert az["titolo_giorni"] == 10 * len(az["giorni"]) and ind["titolo_giorni"] == 4 * len(ind["giorni"])
    for p in c["parti"].values():
        g = p["g"]
        assert (g["costi doppi"] < g["costi"]).mean() > 0.9 and (g["costi"] <= g["senza costi"] + 1e-15).all()
        assert ((g["costi"] - p["zero"]["costi"]) > 0).all()                  # i contanti al tasso nelle ore senza posizione
        assert len(p["ops"]) > 0 and set(p["ops"]["motivo"]) <= set(p068.MOTIVI)
        assert set(p["spy"].index) == set(g["costi"].index) - {date(2016, 3, 10), date(2016, 3, 11)}   # lo SPY finto senza la barra del 10 marzo
    t = c["titoli"]
    assert date(2016, 3, 9) not in t["QQQ"]["giorni"] and t["SPY"]["incompleti"] >= 1
    assert t["AAPL"]["frazionamenti"] == [(date(2016, 6, 6), 4.0)] and t["META"]["candele"] > 0
    assert c["mezzi"]["DIA"] == p068.MEZZO_SCARTO_NON_MISURATO and c["info_scarti"]["IWM"][0] >= 20
    calcoli = tmp_path / "dati" / "p068" / "calcoli"
    assert {f.stem for f in calcoli.glob("*.pkl")} == set(c["simboli"])
    testo = (tmp_path / "P068_risultati.md").read_text()
    for pezzo in ("# Prova 68 — risultati", "ambiguità chiuse così", "## I dati", "## In breve", "## L'esame da sola e quello della miscela",
                  "### P068_indici_A — i fondi dei quattro indici, variante A (all'incrocio)", "### P068_azioni_B", "**Esito da sola**",
                  "Esito della miscela", "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza", "Senza il mese migliore",
                  "## Da leggere accanto", "Il guadagno di un'operazione prima dei costi", "t sulla media di ogni giorno",
                  "Comprate contro vendute", "Ogni titolo a sé", "Per anno", "Per ora del giorno", "prima ora", "Le uscite",
                  "I costi pagati", "Il 2020", "Il 2022", "Titolo-giorni dell'elenco senza candele", "I frazionamenti", "AAPL 2016-06-06 (4)",
                  "sotto 20: 1 punto base", "## Esito", "Nel conto: 8 prove"):
        assert pezzo in testo, pezzo
    breve = testo.split("## In breve")[1].split("## L'esame")[0]
    assert "nan" not in breve
    # la ripresa: i titoli già calcolati non si rifanno
    f = p068.fonti_finte(fine=FINE_TEST)
    rotta = p068.Fonti(f.calendario, f.universo, f.giorno, f.azioni, lambda *a: pytest.fail("già calcolato"), f.scarti)
    c2 = p068.calcola_con(rotta, TASSI, calcoli)
    assert np.allclose(c2["parti"]["P068_azioni_A"]["g"]["costi"], c["parti"]["P068_azioni_A"]["g"]["costi"])


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p068, "RISULTATI", tmp_path / "P068_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    vera = p068.fonti_finte
    monkeypatch.setattr(p068, "fonti_finte", lambda: vera(fine=FINE_TEST))
    for nome in ("dtb3", "fonti_vere", "aspetta_fuori_dagli_ordini", "scarica"):
        monkeypatch.setattr(p068, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    for nome in ("calendario", "barre_di_piu", "barre", "quotazioni", "azioni_societarie_di_piu"):
        monkeypatch.setattr(alpaca, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p068.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert all(n in out for n in ("P068_indici_A", "P068_indici_B", "P068_azioni_A", "P068_azioni_B"))
    assert not (tmp_path / "P068_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
