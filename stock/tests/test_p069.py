"""La prova 69 (lo SPY quando la volatilità attesa dal VIX è molto sopra quella vera, contanti altrimenti) senza rete: la varianza vera
fatta a mano, il VIX del giorno della decisione (e quello prima se manca), la differenza negli ultimi giorni del mese, la decisione con la
mediana dei 60 mesi prima (almeno 12, la parità dentro), l'esecuzione alla chiusura del giorno dopo, niente sguardo nel futuro, il conto
uguale a quello della prova 54 con gli ordini e i costi (2 punti base e Interactive Brokers, i costi doppi, nessun ordine se la decisione
non cambia), i campioni che partono in contanti, i mesi dentro e fuori, la regressione di Newey-West dello studio, il periodo chiuso
tolto e controllato, lo Sharpe dell'esame oltre i contanti, le fermate senza FRED, CBOE o Yahoo, e il programma intero su dati finti
(niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import math
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest

from stock.prove import p001, p054, p069
from stock.prove.p035 import commissione, sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella, confronti


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def a_caso(giorni, seme=1, vol=0.01, inizio=100.0) -> pd.Series:
    rng = np.random.default_rng(seme)
    return pd.Series(inizio * np.exp(np.cumsum(rng.normal(0.0003, vol, len(giorni)))), index=giorni)


def tassi_fissi(tasso=2.0) -> pd.Series:
    return pd.Series(tasso, index=feriali("1990-01-01", "2024-12-31"))


# --- il segnale ----------------------------------------------------------------------------------------------------------------------
def test_la_varianza_vera_fatta_a_mano():
    giorni = feriali("2019-01-01", "2019-04-30")
    ch = a_caso(giorni)
    vv = p069.varianza_vera(ch)
    assert vv.iloc[:21].isna().all() and not math.isnan(vv.iloc[21])               # 21 rendimenti: servono 22 chiusure
    for i in (21, 40, len(giorni) - 1):
        lr = np.log(ch.to_numpy()[i - 20:i + 1] / ch.to_numpy()[i - 21:i])
        assert vv.iloc[i] == pytest.approx(252 * np.mean(lr ** 2), rel=1e-12)
    # la media dei quadrati, senza togliere la media: un prezzo che sale sempre dell'1% ha la varianza vera 252 · ln(1,01)², non zero
    sale = pd.Series(100 * 1.01 ** np.arange(len(giorni)), index=giorni)
    assert p069.varianza_vera(sale).iloc[-1] == pytest.approx(252 * math.log(1.01) ** 2)
    assert p069.SEDUTE == 21 and p069.GIORNI_ANNO == 252


def test_il_vix_del_giorno_e_quello_prima_se_manca():
    vix = pd.Series([20.0, 21.0, 25.0], index=[date(2019, 5, 28), date(2019, 5, 29), date(2019, 6, 10)])
    v, prima = p069.vix_dei_giorni(vix, [date(2019, 5, 29), date(2019, 5, 31)])
    assert v.tolist() == [21.0, 21.0] and prima == [date(2019, 5, 31)]               # il 31 manca: la chiusura del 29
    with pytest.raises(ValueError, match="più di 5 giorni"):
        p069.vix_dei_giorni(vix, [date(2019, 6, 7)])                                  # 9 giorni prima: ci si ferma
    with pytest.raises(ValueError, match="nessuna chiusura del VIX"):
        p069.vix_dei_giorni(vix, [date(2019, 5, 1)])
    assert p069.vix_dei_giorni(vix, [date(2019, 6, 10)])[0].iloc[0] == 25.0         # mai una chiusura dopo il giorno


def test_le_differenze_negli_ultimi_giorni_del_mese():
    giorni = feriali("2019-01-07", "2019-08-30", senza=[date(2019, 5, 31)])
    ch, vix = a_caso(giorni, 2), a_caso(giorni, 3, 0.05, 18.0)
    d = p069.differenze(ch, vix)
    assert list(d.index) == [date(2019, 1, 31), date(2019, 2, 28), date(2019, 3, 29), date(2019, 4, 30), date(2019, 5, 30),
                             date(2019, 6, 28), date(2019, 7, 31), date(2019, 8, 30)]      # il 31 maggio manca: il 30
    vv = p069.varianza_vera(ch)
    for g in d.index:
        assert d.loc[g, "attesa"] == pytest.approx((vix.loc[g] / 100) ** 2)          # il VIX dello stesso giorno, in varianza annua
        assert d.loc[g, "vera"] == pytest.approx(vv.loc[g]) or (math.isnan(d.loc[g, "vera"]) and math.isnan(vv.loc[g]))
    assert math.isnan(d.loc[date(2019, 1, 31), "differenza"])                         # gennaio: 19 chiusure, ne servono 22
    assert not math.isnan(d.loc[date(2019, 2, 28), "differenza"])
    g = date(2019, 4, 30)
    assert d.loc[g, "differenza"] == pytest.approx((vix.loc[g] / 100) ** 2 - vv.loc[g])
    assert not d["vix_prima"].any()


# --- la decisione ----------------------------------------------------------------------------------------------------------------------
def test_la_decisione_con_la_mediana_dei_60_mesi_prima():
    rng = np.random.default_rng(7)
    mesi = [d.date() for d in pd.date_range("2005-01-31", periods=90, freq="ME")]
    valori = rng.normal(0.01, 0.02, 90)
    valori[:2] = np.nan                                                               # i primi mesi senza la differenza
    dec = p069.decidi(pd.Series(valori, index=mesi))
    validi = [x for x in valori if not math.isnan(x)]
    for k, g in enumerate(mesi):
        x = valori[k]
        prima = [y for y in valori[:k] if not math.isnan(y)][-60:]
        assert dec.loc[g, "mesi_prima"] == len(prima)
        if math.isnan(x) or len(prima) < 12:
            assert not dec.loc[g, "dentro"]                                           # con meno di 12 mesi prima si sta fuori
            continue
        assert dec.loc[g, "mediana"] == pytest.approx(np.median(prima))
        assert bool(dec.loc[g, "dentro"]) == (x >= np.median(prima))
    assert dec.loc[mesi[13], "mesi_prima"] == 11 and not dec.loc[mesi[13], "dentro"]
    assert dec.loc[mesi[14], "mesi_prima"] == 12                                      # da 12 a 59: quelli che ci sono
    assert dec["mesi_prima"].max() == 60 and len(validi) == 88                       # poi sempre gli ultimi 60
    # la parità è dentro; il mese stesso non entra nella sua mediana
    pari = pd.Series([1.0] * 12 + [1.0, 0.5], index=mesi[:14])
    d2 = p069.decidi(pari)
    assert bool(d2.loc[mesi[12], "dentro"]) and d2.loc[mesi[12], "mediana"] == 1.0
    assert not bool(d2.loc[mesi[13], "dentro"])
    assert p069.MESI == 60 and p069.MESI_MINIMI == 12 and p069.QUOTA == 0.98


def test_l_esecuzione_alla_chiusura_del_giorno_dopo():
    cal = feriali("2019-01-28", "2019-03-29")
    dec = pd.DataFrame({"dentro": [True, False, True], "mesi_prima": [60, 60, 60]},
                       index=pd.Index([date(2019, 1, 31), date(2019, 2, 28), date(2019, 3, 29)], name="giorno"))
    e = p069.esecuzioni(dec, cal)
    assert list(e["giorno"]) == [date(2019, 2, 1), date(2019, 3, 1)]                  # il primo giorno di borsa del mese dopo
    # la decisione dell'ultimo giorno del calendario (29 marzo) non si esegue: nessun giorno dopo
    assert list(e["quota"]) == [0.98, 0.0] and list(e["decisione"]) == [date(2019, 1, 31), date(2019, 2, 28)]
    with pytest.raises(ValueError, match="non è nel calendario"):
        p069.esecuzioni(dec, [g for g in cal if g != date(2019, 2, 28)])


def test_niente_sguardo_nel_futuro():
    giorni = feriali("2017-01-02", "2019-06-28")
    ch, vix = a_caso(giorni, 4), a_caso(giorni, 5, 0.05, 18.0)

    def catena(ch, vix):
        d = p069.differenze(ch, vix)
        dec = p069.decidi(d["differenza"])
        return dec, p069.esecuzioni(dec, list(ch.index))
    dec, esec = catena(ch, vix)
    g = date(2018, 11, 30)                                                            # una decisione con 18 mesi prima
    assert dec.loc[g, "mesi_prima"] >= 12
    dopo = date(2018, 12, 3)                                                          # il giorno dell'esecuzione
    # tutto quello che viene dopo la decisione (anche il VIX del giorno dell'esecuzione, che chiude dopo lo SPY) cambia a caso
    ch2 = ch.copy()
    ch2[ch2.index > g] *= np.exp(np.random.default_rng(9).normal(0, 0.05, int((ch2.index > g).sum())))
    vix2 = vix.copy()
    vix2[vix2.index > g] = 80.0
    dec2, esec2 = catena(ch2, vix2)
    prima = dec.index[dec.index <= g]
    assert dec2.loc[prima].equals(dec.loc[prima])                                     # le decisioni fino a g non cambiano
    assert esec2.set_index("decisione").loc[g, "giorno"] == dopo
    assert esec2.set_index("decisione").loc[g, "quota"] == esec.set_index("decisione").loc[g, "quota"]
    # nel conto la quota decisa alla chiusura del giorno dell'esecuzione vale dal giorno dopo: il rendimento dell'esecuzione è dell'altra
    cal = list(ch.index)
    q = pd.Series([0.98], index=[dopo])
    cassa = contanti(cal, tassi_fissi())
    r = p069.conto(ch, q, cassa, costi=False)[0]
    assert r.loc[dopo] == pytest.approx(cassa.loc[dopo])                              # ancora in contanti
    dopo2 = cal[cal.index(dopo) + 1]
    assert r.loc[dopo2] == pytest.approx(0.98 * (ch.loc[dopo2] / ch.loc[dopo] - 1) + 0.02 * cassa.loc[dopo2])


# --- il conto e i costi --------------------------------------------------------------------------------------------------------------
def test_il_conto_e_quello_della_prova_54_con_gli_ordini():
    cal = feriali("2019-01-02", "2019-12-31")
    ch = a_caso(cal, 6, inizio=250.0)
    q = pd.Series({date(2019, 2, 1): 0.98, date(2019, 3, 1): 0.98, date(2019, 5, 1): 0.0, date(2019, 7, 1): 0.98})
    cassa = contanti(cal, tassi_fissi())
    for f, c in ((1.0, True), (2.0, True), (1.0, False)):
        r, o = p069.conto(ch, q, cassa, f, c)
        assert np.allclose(r.to_numpy(), p054.conto(ch, q, cassa, f, c).to_numpy(), rtol=0, atol=1e-15)
        assert list(o["giorno"]) == [date(2019, 2, 1), date(2019, 5, 1), date(2019, 7, 1)]   # marzo: la stessa decisione, niente
        if not c:
            assert (o["costo"] == 0).all()
    r, o = p069.conto(ch, q, cassa)
    # il primo ordine fatto a mano: 98% del conto, 2 punti base e la commissione sulle azioni intere al valore della chiusura prima
    g = date(2019, 2, 1)
    v = p001.CAPITALE * float((1 + r[r.index < g]).prod())
    n = int(0.98 * v / ch.loc[g])
    atteso = 0.98 * 2e-4 + commissione(n, float(ch.loc[g])) / v
    x = o.iloc[0]
    assert x["azioni"] == n and x["costo"] == pytest.approx(atteso) and x["dollari"] == pytest.approx(atteso * v)
    assert r.loc[g] == pytest.approx(cassa.loc[g] - atteso)                           # pagato nel rendimento del giorno
    o2 = p069.conto(ch, q, cassa, 2.0)[1]
    assert o2.iloc[0]["costo"] == pytest.approx(2 * atteso)                           # i costi doppi
    assert p069.SLITTAMENTO == p054.SLIT and p069.QUOTA == p054.QUOTA


def test_il_campione_parte_in_contanti_e_i_mesi_dentro_e_fuori():
    cal = feriali("2015-12-01", "2016-03-31", senza=[date(2016, 1, 1)])
    ch = a_caso(cal, 8, inizio=200.0)
    esec = pd.DataFrame({"decisione": [date(2015, 12, 31), date(2016, 1, 29), date(2016, 2, 29)],
                         "giorno": [date(2016, 1, 4), date(2016, 2, 1), date(2016, 3, 1)], "dentro": [True, True, False],
                         "quota": [0.98, 0.98, 0.0], "mesi_prima": [60, 60, 60]})
    c = p069.campione(ch, esec, tassi_fissi(), date(2016, 1, 4), date(2016, 3, 31))
    gc, cassa = c["serie"]["costi"], c["cassa"]
    assert c["partenza"] == date(2015, 12, 31) and gc.index[0] == date(2016, 1, 4) and gc.index[-1] == date(2016, 3, 31)
    o = c["ordini"]["costi"]
    assert list(o["giorno"]) == [date(2016, 1, 4), date(2016, 3, 1)]                  # febbraio: la stessa decisione, nessun ordine
    assert gc.loc[date(2016, 1, 4)] == pytest.approx(cassa.loc[date(2016, 1, 4)] - o.iloc[0]["costo"])   # in contanti fino a lì
    spy = c["spy"]
    assert gc.loc[date(2016, 1, 5)] == pytest.approx(0.98 * spy.loc[date(2016, 1, 5)] + 0.02 * cassa.loc[date(2016, 1, 5)])
    assert spy.loc[date(2016, 1, 4)] == pytest.approx(ch.loc[date(2016, 1, 4)] / ch.loc[date(2015, 12, 31)] - 1)
    im = c["in_mercato"]
    assert not im.loc[date(2016, 1, 4)] and im.loc[date(2016, 1, 5)] and im.loc[date(2016, 3, 1)] and not im.loc[date(2016, 3, 2)]
    p = p069.periodi(c)
    assert list(p["da"]) == [date(2016, 1, 4), date(2016, 2, 1), date(2016, 3, 1)]
    assert list(p["a"]) == [date(2016, 2, 1), date(2016, 3, 1), date(2016, 3, 31)] and list(p["dentro"]) == [True, True, False]
    assert p.iloc[0]["spy"] == pytest.approx(ch.loc[date(2016, 2, 1)] / ch.loc[date(2016, 1, 4)] - 1)
    giorni = [g for g in cal if date(2016, 1, 4) < g <= date(2016, 2, 1)]
    assert p.iloc[0]["cassa"] == pytest.approx(float((1 + cassa.loc[giorni]).prod() - 1)) and p.iloc[0]["giorni"] == len(giorni)
    assert p.iloc[2]["oltre"] == pytest.approx(p.iloc[2]["spy"] - p.iloc[2]["cassa"])


# --- la previsione dello studio --------------------------------------------------------------------------------------------------------
def nw_a_mano(x, y, q):
    n = len(x)
    m = np.column_stack([np.ones(n), x])
    b = np.linalg.solve(m.T @ m, m.T @ y)
    e = y - m @ b
    s = np.zeros((2, 2))
    for i in range(n):
        s += e[i] ** 2 * np.outer(m[i], m[i])
    for k in range(1, q + 1):
        w = 1 - k / (q + 1)
        for i in range(k, n):
            g = e[i] * e[i - k] * np.outer(m[i], m[i - k])
            s += w * (g + g.T)
    inv = np.linalg.inv(m.T @ m)
    return b, inv @ s @ inv


def test_la_regressione_di_newey_west():
    rng = np.random.default_rng(11)
    x = rng.normal(0.01, 0.02, 120)
    y = 0.005 + 2.0 * x + rng.normal(0, 0.01, 120)
    r = p069.regressione(x, y)
    assert r["ritardi"] == confronti.ritardi_newey_west(120) == 4
    b, v = nw_a_mano(x, y, 4)
    assert r["b"] == pytest.approx(b[1]) and r["a"] == pytest.approx(b[0]) and r["t"] == pytest.approx(b[1] / math.sqrt(v[1, 1]))
    assert 1.5 < r["b"] < 2.5 and r["t"] > 5 and 0 < r["r2"] < 1
    b0, v0 = nw_a_mano(x, y, 0)
    assert p069.regressione(x, y, 0)["t"] == pytest.approx(b0[1] / math.sqrt(v0[1, 1]))
    assert math.isnan(p069.regressione(x[:5], y[:5])["t"])                            # troppo pochi mesi


def test_la_previsione_usa_il_mese_dopo():
    giorni = feriali("2015-11-02", "2016-12-30")
    ch = a_caso(giorni, 12)
    cassa = contanti(giorni, tassi_fissi())
    fine = sorted(p069.ultimi_del_mese(giorni))
    rng = np.random.default_rng(13)
    dec = pd.DataFrame({"differenza": rng.normal(0.01, 0.02, len(fine))}, index=pd.Index(fine, name="giorno"))
    dec.iloc[3, 0] = np.nan                                                           # un mese senza differenza esce
    p = p069.previsione(dec, ch, cassa, date(2016, 1, 1), date(2016, 12, 31))
    assert p["dal"] == date(2016, 1, 29) and p["al"] == date(2016, 12, 30) and p["n"] == 11
    xs, ys = [], []
    for a, b in zip(fine, fine[1:]):
        if b < date(2016, 1, 1) or math.isnan(dec.loc[a, "differenza"]):
            continue
        k = float((1 + cassa[(cassa.index > a) & (cassa.index <= b)]).prod() - 1)
        xs.append(dec.loc[a, "differenza"])
        ys.append(ch.loc[b] / ch.loc[a] - 1 - k)                                      # dalla chiusura della decisione alla dopo
    assert p["b"] == pytest.approx(p069.regressione(np.array(xs), np.array(ys))["b"])


# --- il periodo chiuso -----------------------------------------------------------------------------------------------------------------
def test_il_periodo_chiuso_si_toglie_e_si_controlla(monkeypatch):
    f = p069.dati_finti()
    assert f["spy"].index.max() > date(2026, 1, 1) and f["vix"].index.max() > date(2026, 1, 1)     # i dati finti li avevano
    assert p069.storia(f["spy"]).index.max() <= date(2024, 12, 31)
    assert p069.storia(f["vix"]).index.min() >= date(1993, 1, 1)
    assert p069.prima_del_chiuso(f["tassi"]).index.max() <= date(2024, 12, 31)
    with pytest.raises(ValueError, match="periodo chiuso"):
        p069.controlla_chiuso(SPY=pd.Series([1.0], index=[date(2025, 1, 2)]))
    vix, sp, t = p069.storia(f["vix"]), p069.storia(f["spy"]), p069.prima_del_chiuso(f["tassi"])
    for nome, dati in (("VIX", (f["vix"], sp, t)), ("SPY", (vix, f["spy"], t)), ("DTB3", (vix, sp, f["tassi"]))):
        with pytest.raises(ValueError, match=f"{nome}: giorni dal 2025-01-01"):
            p069.calcola(*dati)                                                       # il controllo esplicito prima del calcolo
    # le letture dalla rete tagliano subito
    monkeypatch.setattr(p069, "indice_cboe", lambda s: f["vix"])
    monkeypatch.setattr(p069, "spy", lambda dal, al: f["spy"])
    monkeypatch.setattr(p069, "dtb3", lambda: f["tassi"])
    assert p069.vix_storia().index.max() <= date(2024, 12, 31)
    assert p069.spy_storia()[0].index.max() <= date(2024, 12, 31)
    assert p069.tassi_dei_buoni()[0].index.max() <= date(2024, 12, 31)


# --- i conti su dati finti -------------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def finto():
    f = p069.dati_finti()
    c = p069.calcola(p069.storia(f["vix"]), p069.storia(f["spy"]), p069.prima_del_chiuso(f["tassi"]))
    return f, c


def test_i_due_campioni_su_dati_finti(finto):
    f, c = finto
    ric, stu = c["campioni"]["ricerca"], c["campioni"]["studio"]
    gc = ric["serie"]["costi"]
    assert gc.index.min() == date(2016, 1, 4) and gc.index.max() == date(2024, 12, 31)
    assert stu["serie"]["costi"].index.min() == date(1994, 1, 3) and stu["serie"]["costi"].index.max() == date(2015, 12, 31)
    e = ric["esecuzioni"]
    assert len(e) == 108 and e["giorno"].iloc[0] == date(2016, 1, 4) and e["decisione"].iloc[0] == date(2015, 12, 31)
    assert (e["mesi_prima"] == 60).all()                                              # nel 2016-2024 sempre 60 mesi prima
    assert c["primo_spy"] == date(1993, 1, 29) and c["prima_differenza"] == date(1993, 3, 31)
    assert c["prima_con_storia"] == date(1994, 3, 31)
    es = stu["esecuzioni"]
    assert not es[es["giorno"] <= date(1994, 3, 31)]["dentro"].any()                # fuori fino a 12 mesi di storia
    assert date(2017, 5, 31) in c["vix_prima"]                                        # il VIX del 31 maggio 2017 manca nei dati finti
    dec = c["decisioni"]
    assert dec.loc[date(2017, 5, 31), "vix"] == pytest.approx(f["vix"].loc[date(2017, 5, 30)])
    # il primo giorno: contanti, meno il costo dell'ordine se la decisione di dicembre è dentro
    o = ric["ordini"]["costi"]
    primo = o[o["giorno"] == date(2016, 1, 4)]["costo"].sum()
    assert gc.loc[date(2016, 1, 4)] == pytest.approx(ric["cassa"].loc[date(2016, 1, 4)] - primo)
    # ogni ordine è un cambio di decisione; i giorni in mercato seguono le esecuzioni
    cambi = int((e["quota"].diff().fillna(e["quota"].iloc[0]) != 0).sum())
    assert len(o) == cambi
    assert set(c["pezzi"]) == {"1994-2007", "2008-2015"}
    assert c["pezzi"]["2008-2015"]["serie"]["costi"].index.min() >= date(2008, 1, 1)
    assert c["previsione"]["2016-2024"]["n"] == 108 and c["previsione"]["1994-2007"]["n"] == 168
    assert c["previsione"]["2008-2015"]["n"] == 96


def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti(finto):
    f, _ = finto
    tassi = pd.Series(np.where(np.arange(len(f["tassi"])) % 2, 1.0, 4.0), index=f["tassi"].index)   # un tasso che cambia
    tassi = p069.prima_del_chiuso(tassi)
    c = p069.calcola(p069.storia(f["vix"]), p069.storia(f["spy"]), tassi)
    ric = c["campioni"]["ricerca"]
    gc = ric["serie"]["costi"]
    tutte_o = {"P069_paura": oltre_i_contanti(gc, tassi)}
    e = p069.esame_da_sola(ric["serie"], ric["spy"], tutte_o, tassi, date(2016, 1, 1), p069.CHIUSO_DAL)
    cal = list(gc.index)
    atteso = gc - contanti(cal, tassi).reindex(cal).fillna(0.0)
    assert np.allclose(e["go"]["costi"].to_numpy(), atteso.to_numpy())
    assert e["condizioni"][0] == (sr(e["go"]["costi"]) > sr(oltre_i_contanti(ric["spy"], tassi)))


# --- le fermate ------------------------------------------------------------------------------------------------------------------------
def _rete_finta(monkeypatch, tmp_path):
    f = p069.dati_finti()
    monkeypatch.setattr(p069, "RISULTATI", tmp_path / "P069_risultati.md")
    monkeypatch.setattr(p069, "dtb3", lambda: f["tassi"])
    monkeypatch.setattr(p069, "indice_cboe", lambda s: f["vix"])
    monkeypatch.setattr(p069, "spy", lambda dal, al: f["spy"][(f["spy"].index >= date.fromisoformat(dal))
                                                              & (f["spy"].index <= date.fromisoformat(al))])
    return f


def _cartella_finta(monkeypatch, tmp_path):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for x in (tmp_path / "serie").glob("P069_*.csv"):                             # come prima del primo lancio
        x.unlink()
    monkeypatch.setattr(p001, "QUI", tmp_path)                                    # carica_serie e salva_serie: nella cartella finta
    return sorted(x.name for x in (tmp_path / "serie").iterdir())


def test_senza_fred_cboe_o_yahoo_ci_si_ferma(tmp_path, monkeypatch):
    prima = _cartella_finta(monkeypatch, tmp_path)
    f = _rete_finta(monkeypatch, tmp_path)

    def giu(*a, **k):
        raise ConnectionError("non risponde")
    monkeypatch.setattr(p069, "dtb3", giu)
    monkeypatch.setattr(p069, "indice_cboe", lambda s: pytest.fail("la CBOE non si interroga"))
    with pytest.raises(SystemExit, match="prova 69 fermata.*DTB3 di FRED.*ConnectionError"):
        p069.main()
    monkeypatch.setattr(p069, "dtb3", lambda: f["tassi"])
    monkeypatch.setattr(p069, "indice_cboe", giu)
    monkeypatch.setattr(p069, "spy", lambda *a: pytest.fail("Yahoo non si interroga"))
    with pytest.raises(SystemExit, match="VIX della CBOE"):
        p069.main()
    monkeypatch.setattr(p069, "indice_cboe", lambda s: f["vix"][f["vix"].index >= date(2000, 1, 3)])
    with pytest.raises(SystemExit, match="VIX della CBOE.*non copre"):              # un file che parte tardi
        p069.main()
    monkeypatch.setattr(p069, "indice_cboe", lambda s: f["vix"])
    monkeypatch.setattr(p069, "spy", giu)
    with pytest.raises(SystemExit, match="SPY di Yahoo"):
        p069.main()
    monkeypatch.setattr(p069, "spy", lambda dal, al: f["spy"][f["spy"].index >= date(1994, 6, 1)])
    with pytest.raises(SystemExit, match="SPY di Yahoo.*non copre"):
        p069.main()
    assert not (tmp_path / "P069_risultati.md").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


# --- il programma intero ---------------------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    _cartella_finta(monkeypatch, tmp_path)
    f = _rete_finta(monkeypatch, tmp_path)
    viste = []
    vera = asticella.sharpe_corretto
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera(c, t, **k))
    p069.main()

    testo = (tmp_path / "P069_risultati.md").read_text()
    for pezzo in ("# Prova 69 — risultati", "ambiguità chiuse così", "**Esito da sola**", "Esito da sola (da leggere: non decide)",
                  "Esito della miscela", "L'alfa contro lo SPY", "Lo Sharpe contro quello dello SPY come differenza",
                  "Senza il mese migliore", "mesi dentro", "La previsione dello studio", "| 2016-2024 (2016-01 → 2024-12) | 108 |",
                  "| 1994-2007 |", "| 2008-2015 |", "**il 2020**", "**aprile 2020**", "**il 2022**",
                  "La correlazione con la prova 15 sullo SPY", "costi pagati", "2017-05-31 (1)", "1994-03-31", "## Esito"):
        assert pezzo in testo, pezzo
    assert "nan" not in testo.split("## L'esame da sola")[1].split("## Da leggere")[0]
    # le serie salvate: i rendimenti con i costi del 2016-2024 (con i contanti, non oltre) e la miscela
    tassi = p069.prima_del_chiuso(f["tassi"])
    c = p069.calcola(p069.storia(f["vix"]), p069.storia(f["spy"]), tassi)
    gc = c["campioni"]["ricerca"]["serie"]["costi"]
    salvata = pd.read_csv(tmp_path / "serie" / "P069_paura.csv", index_col=0)["rendimento"]
    assert salvata.index[0] == "2016-01-04" and salvata.index[-1] == "2024-12-31" and np.allclose(salvata.to_numpy(), gc.to_numpy())
    misc = p001.carica_serie()["P025_miscela"]
    comuni = misc.index.intersection(gc.index)
    m69 = pd.read_csv(tmp_path / "serie" / "P069_miscela.csv", index_col=0)["rendimento"]
    assert np.allclose(m69.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    # l'asticella: la candidata e tutte le serie del conto oltre i contanti, con le due serie nuove (2016-2024, 1994-2015, i due pezzi)
    assert len(viste) == 4
    candidata, tutte = viste[0]
    assert np.allclose(candidata.to_numpy(), oltre_i_contanti(gc, tassi).to_numpy())
    assert np.allclose(tutte["P025_miscela"].to_numpy(), oltre_i_contanti(misc, tassi).to_numpy())
    assert {"P069_paura", "P069_miscela"} <= set(tutte)
    assert viste[1][0].index.min() == date(1994, 1, 3) and viste[1][0].index.max() == date(2015, 12, 31)
    assert viste[3][0].index.min() >= date(2008, 1, 1)


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    prima = _cartella_finta(monkeypatch, tmp_path)
    monkeypatch.setattr(p069, "RISULTATI", tmp_path / "P069_risultati.md")
    for nome in ("dtb3", "indice_cboe", "spy"):
        monkeypatch.setattr(p069, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    p069.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P069_risultati.md").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
    assert not list((tmp_path / "serie").glob("P069_*"))
