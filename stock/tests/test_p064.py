"""La prova 64 (il 90% in buoni del Tesoro e il 10% in call sull'indice) senza rete: la formula di Black e Scholes con il dividendo contro
un caso fatto a mano, il costo di una compravendita (1% del prezzo, il minimo di 0,05, la commissione, il raddoppio), i giorni del cambio,
il tasso della formula del giorno, la costruzione delle posizioni e i tempi (vendita e acquisto alla chiusura del primo giorno del mese, a
soldi, 91 giorni, il 10% del conto), i costi e i costi doppi, la call lasciata scadere, i contanti al tasso, l'assicurazione, i campioni
dal conto unico, il periodo chiuso tolto, lo Sharpe dell'esame oltre i contanti, le fermate senza FRED, CBOE o Yahoo, e il programma
intero su dati finti (niente rete, niente prezzi veri: tutti i valori sono inventati)."""
import math
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest

from stock.prove import p001, p064
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


def phi(x: float) -> float:
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def conto_piccolo(cal, s, v=20.0, tasso=2.0, quota=p064.QUOTA, fattore=1.0, tassi=None):
    """Il conto su un calendario corto: `s` e `v` numeri fissi o dizionari giorno → valore (dal giorno dato in poi)."""
    def serie(x):
        if not isinstance(x, dict):
            return pd.Series(float(x), index=cal)
        out, ora = {}, None
        for g in cal:
            ora = x.get(g, ora)
            out[g] = ora
        return pd.Series(out)
    tassi = tassi if tassi is not None else pd.Series(tasso, index=feriali("2018-01-01", "2020-12-31"))
    r = p064.tasso_del_giorno(tassi, cal)[0]
    cassa = contanti(cal, tassi)
    return p064.simula(serie(s), serie(v), r, cassa, quota, fattore), r, cassa


# --- la formula e i costi ------------------------------------------------------------------------------------------------------------
def test_la_formula_fatta_a_mano():
    s, k, sigma, t, r, q = 100.0, 95.0, 0.2, 0.25, 0.03, 0.018
    d1 = (math.log(s / k) + (r - q + sigma ** 2 / 2) * t) / (sigma * math.sqrt(t))
    d2 = d1 - sigma * math.sqrt(t)
    attesa = s * math.exp(-q * t) * phi(d1) - k * math.exp(-r * t) * phi(d2)
    assert p064.prezzo_call(s, k, sigma, t, r) == pytest.approx(attesa, rel=1e-12)
    assert p064.prezzo_call(s, k, sigma, t, r, q=0.0) > attesa                    # il dividendo abbassa la call
    assert p064.DIVIDENDO == 0.018
    # a soldi, 91 giorni, σ 20%, r 2%: circa 0,4·σ·√T dell'indice
    a_soldi = p064.prezzo_call(100.0, 100.0, 0.20, 91 / 365, 0.02)
    assert 3.5 < a_soldi < 4.5
    assert p064.prezzo_call(100.0, 100.0, 0.30, 91 / 365, 0.02) > a_soldi        # più volatilità, più cara
    assert p064.prezzo_call(110.0, 100.0, 0.2, 0.0, 0.02) == 10.0                 # a scadenza il valore intrinseco
    assert p064.prezzo_call(90.0, 100.0, 0.2, 0.0, 0.02) == 0.0
    assert p064.prezzo_call(50.0, 100.0, 0.05, 60 / 365, 0.02) < 1e-12           # molto fuori dai soldi: zero o quasi


def test_il_costo_di_una_compravendita():
    assert p064.costo_per_call(100.0) == pytest.approx(1.0 + 0.1)                 # mezzo scarto 1% del prezzo + 0,1 di commissione
    assert p064.costo_per_call(3.0) == pytest.approx(0.05 + 0.1)                  # il minimo di 0,05 punti
    assert p064.costo_per_call(0.0) == pytest.approx(0.15)
    assert p064.costo_per_call(100.0, 2.0) == pytest.approx(2.2)                  # i costi doppi: tutto doppio, anche il minimo
    assert p064.costo_per_call(3.0, 2.0) == pytest.approx(0.30)
    assert p064.costo_per_call(100.0, 0.0) == 0.0
    assert p064.COSTI_A_OGNI_LATO and p064.SCARTO == 0.02 and p064.MEZZO_SCARTO_MINIMO == 0.05 and p064.COMMISSIONE == 0.1


# --- i giorni e il tasso ---------------------------------------------------------------------------------------------------------------
def test_i_giorni_del_cambio():
    cal = feriali("2018-12-20", "2019-09-30", senza=[date(2018, 12, 25), date(2019, 1, 1), date(2019, 9, 2)])
    primi = p064.primi_del_mese(cal)
    assert primi[:3] == [date(2018, 12, 20), date(2019, 1, 2), date(2019, 2, 1)]  # il 1° gennaio è festa
    assert primi[-1] == date(2019, 9, 3)                                          # il Labor Day
    assert len(primi) == 10                                                       # da dicembre 2018 a settembre 2019


def test_il_tasso_della_formula_e_quello_del_giorno():
    tassi = pd.Series([1.0, 2.0, 3.0], index=[date(2019, 1, 2), date(2019, 1, 3), date(2019, 1, 7)])
    cal = [date(2019, 1, 3), date(2019, 1, 4), date(2019, 1, 7)]
    r, prima = p064.tasso_del_giorno(tassi, cal)
    assert r.tolist() == [0.02, 0.02, 0.03]                                       # lo stesso giorno, non quello prima
    assert prima == [date(2019, 1, 4)]                                            # manca: l'ultimo prima
    with pytest.raises(ValueError, match="nessun DTB3"):
        p064.tasso_del_giorno(tassi, [date(2019, 1, 1)])
    # i contanti invece rendono il DTB3 del giorno prima (/360 per giorno di calendario)
    cassa = contanti(cal, tassi)
    assert cassa.loc[date(2019, 1, 4)] == pytest.approx(0.02 / 360)
    assert cassa.loc[date(2019, 1, 7)] == pytest.approx(0.02 / 360 * 3)


# --- la costruzione delle posizioni e i tempi ------------------------------------------------------------------------------------------
def test_la_costruzione_delle_posizioni_fatta_a_mano():
    cal = feriali("2019-01-02", "2019-03-08")
    s = {date(2019, 1, 2): 100.0, date(2019, 1, 15): 104.0, date(2019, 2, 1): 110.0, date(2019, 2, 4): 112.0}
    sim, r, cassa = conto_piccolo(cal, s)
    t = sim["cambi"]
    assert list(t["giorno"]) == [date(2019, 1, 2), date(2019, 2, 1), date(2019, 3, 1)]
    # il primo cambio: la call a soldi a 91 giorni per il 10% del conto, i costi in più dai contanti
    p0 = p064.prezzo_call(100.0, 100.0, 0.2, 91 / 365, 0.02)
    n0 = 0.10 * 1.0 / p0
    c0 = n0 * p064.costo_per_call(p0)
    assert t.iloc[0]["n"] == pytest.approx(n0) and t.iloc[0]["prezzo"] == pytest.approx(p0)
    assert t.iloc[0]["scadenza"] == date(2019, 4, 3) and t.iloc[0]["pagato"] == pytest.approx(0.10)
    assert sim["contanti"].loc[date(2019, 1, 2)] == pytest.approx(0.9 - c0)
    assert sim["valore"].loc[date(2019, 1, 2)] == pytest.approx(1.0 - c0)
    assert sim["call"].loc[date(2019, 1, 2)] == pytest.approx(0.10)
    # un giorno qualunque: i contanti al tasso, la call al prezzo della formula con K = 100 e la scadenza che si avvicina
    g = date(2019, 1, 22)
    soldi = (0.9 - c0) * float(np.prod([1 + cassa.loc[x] for x in cal if date(2019, 1, 2) < x <= g]))
    call = n0 * p064.prezzo_call(104.0, 100.0, 0.2, (date(2019, 4, 3) - g).days / 365, 0.02)
    assert sim["contanti"].loc[g] == pytest.approx(soldi) and sim["call"].loc[g] == pytest.approx(call)
    assert sim["valore"].loc[g] == pytest.approx(soldi + call)
    # il secondo cambio (1° febbraio, alla chiusura): si vende la call di gennaio (K 100, 61 giorni) con l'SPX a 110, si compra la
    # nuova a soldi (K 110) per il 10% del conto dopo la vendita
    g = date(2019, 2, 1)
    ieri = date(2019, 1, 31)
    soldi = sim["contanti"].loc[ieri] * (1 + cassa.loc[g])
    p_v = p064.prezzo_call(110.0, 100.0, 0.2, 61 / 365, 0.02)
    soldi += n0 * (p_v - p064.costo_per_call(p_v))
    p1 = p064.prezzo_call(110.0, 110.0, 0.2, 91 / 365, 0.02)
    n1 = 0.10 * soldi / p1
    assert t.iloc[1]["prezzo_venduta"] == pytest.approx(p_v) and t.iloc[1]["recuperato"] == pytest.approx(n0 * p_v)
    assert t.iloc[1]["pagata_allora"] == pytest.approx(p0) and bool(t.iloc[1]["venduta"])
    assert t.iloc[1]["n"] == pytest.approx(n1) and t.iloc[1]["scadenza"] == date(2019, 5, 3)
    assert t.iloc[1]["costi"] == pytest.approx(n0 * p064.costo_per_call(p_v) + n1 * p064.costo_per_call(p1))
    assert sim["contanti"].loc[g] == pytest.approx(soldi - n1 * (p1 + p064.costo_per_call(p1)))
    assert t.iloc[1]["v_prima"] == pytest.approx(sim["contanti"].loc[ieri] * (1 + cassa.loc[g]) + n0 * p_v)
    # i tempi: il rendimento del 1° febbraio è della call vecchia (K 100) e dei costi; quello del 4 febbraio della call nuova (K 110)
    assert sim["rendimenti"].loc[g] == pytest.approx(sim["valore"].loc[g] / sim["valore"].loc[ieri] - 1)
    g2 = date(2019, 2, 4)
    atteso = sim["contanti"].loc[g] * (1 + cassa.loc[g2]) + n1 * p064.prezzo_call(112.0, 110.0, 0.2, 88 / 365, 0.02)
    assert sim["valore"].loc[g2] == pytest.approx(atteso)
    assert sim["rendimenti"].index[0] == date(2019, 1, 3)                          # il primo rendimento: il giorno dopo l'apertura


def test_la_decisione_non_vede_il_giorno_dopo():
    cal = feriali("2019-01-02", "2019-02-28")
    a = conto_piccolo(cal, {date(2019, 1, 2): 100.0})[0]
    b = conto_piccolo(cal, {date(2019, 1, 2): 100.0, date(2019, 2, 4): 80.0})[0]   # una caduta dopo il cambio di febbraio
    ta, tb = a["cambi"], b["cambi"]
    assert ta.iloc[1]["n"] == pytest.approx(tb.iloc[1]["n"])                       # le call comprate il 1° febbraio non cambiano
    assert a["valore"].loc[date(2019, 2, 1)] == pytest.approx(b["valore"].loc[date(2019, 2, 1)])
    assert b["rendimenti"].loc[date(2019, 2, 4)] < -0.05                          # la caduta colpisce solo dal giorno dopo


def test_la_versione_con_il_20_per_cento():
    cal = feriali("2019-01-02", "2019-01-31")
    sim = conto_piccolo(cal, 100.0, quota=p064.QUOTA_LETTURA)[0]
    p0 = p064.prezzo_call(100.0, 100.0, 0.2, 91 / 365, 0.02)
    assert sim["cambi"].iloc[0]["n"] == pytest.approx(0.20 / p0) and p064.QUOTA_LETTURA == 0.20


# --- i costi e i costi doppi -------------------------------------------------------------------------------------------------------------
def test_i_costi_e_i_costi_doppi():
    cal = feriali("2019-01-02", "2019-03-29")
    s = {date(2019, 1, 2): 100.0, date(2019, 2, 1): 105.0, date(2019, 3, 1): 98.0}
    con, senza, doppi = (conto_piccolo(cal, s, fattore=f)[0] for f in (1.0, 0.0, 2.0))
    p0 = p064.prezzo_call(100.0, 100.0, 0.2, 91 / 365, 0.02)
    c1 = (0.1 / p0) * p064.costo_per_call(p0)
    assert senza["valore"].loc[date(2019, 1, 2)] == pytest.approx(1.0)
    assert con["valore"].loc[date(2019, 1, 2)] == pytest.approx(1.0 - c1)
    assert doppi["valore"].loc[date(2019, 1, 2)] == pytest.approx(1.0 - 2 * c1)
    assert (senza["cambi"]["costi"] == 0).all()
    # ogni cambio dopo il primo paga la vendita e l'acquisto; con i costi doppi il costo per call raddoppia
    for t, f in ((con["cambi"], 1.0), (doppi["cambi"], 2.0)):
        for _, x in t.iloc[1:].iterrows():
            attesi = x["n_venduta"] * p064.costo_per_call(x["prezzo_venduta"], f) + x["n"] * p064.costo_per_call(x["prezzo"], f)
            assert x["costi"] == pytest.approx(attesi)
    # i costi si pagano solo nei giorni del cambio: fuori, il conto con i costi e quello senza vanno insieme (stesse parti)
    g, ieri = date(2019, 1, 15), date(2019, 1, 14)
    for sim in (con, senza):
        assert sim["valore"].loc[g] == pytest.approx(sim["contanti"].loc[g] + sim["call"].loc[g])
    assert senza["rendimenti"].loc[date(2019, 2, 1)] > con["rendimenti"].loc[date(2019, 2, 1)] > doppi["rendimenti"].loc[date(2019, 2, 1)]
    for sim in (con, senza, doppi):                                                # fuori dal cambio nessun costo: solo il tasso
        assert sim["contanti"].loc[g] == pytest.approx(sim["contanti"].loc[ieri] * (1 + 0.02 / 360))


def test_la_call_che_vale_zero_si_lascia_scadere():
    cal = feriali("2019-01-02", "2019-02-28")
    sim, _, cassa = conto_piccolo(cal, {date(2019, 1, 2): 100.0, date(2019, 1, 10): 50.0},
                                  v={date(2019, 1, 2): 20.0, date(2019, 1, 10): 5.0})
    x = sim["cambi"].iloc[1]
    assert bool(x["lasciata_scadere"]) and not bool(x["venduta"]) and x["recuperato"] == 0.0
    assert x["prezzo_venduta"] < p064.costo_per_call(x["prezzo_venduta"])          # il ricavo non coprirebbe i costi
    soldi = sim["contanti"].loc[date(2019, 1, 31)] * (1 + cassa.loc[date(2019, 2, 1)])
    p1 = p064.prezzo_call(50.0, 50.0, 0.05, 91 / 365, 0.02)
    assert x["n"] == pytest.approx(0.10 * soldi / p1)                             # si compra lo stesso il 10% del conto
    assert x["costi"] == pytest.approx(x["n"] * p064.costo_per_call(p1))          # solo l'acquisto
    assert p064.LASCIA_SCADERE_SENZA_RICAVO


def test_una_call_non_scade_senza_un_cambio():
    cal = feriali("2019-01-02", "2019-01-31") + feriali("2019-05-06", "2019-05-31")   # mancano tre mesi interi
    with pytest.raises(ValueError, match="scaduta senza un cambio"):
        conto_piccolo(cal, 100.0)


# --- i contanti al tasso e l'assicurazione ----------------------------------------------------------------------------------------------
def test_i_contanti_rendono_il_tasso_del_giorno_prima():
    cal = feriali("2019-01-02", "2019-01-31")
    tassi = pd.Series(np.linspace(1.0, 3.0, len(feriali("2018-12-01", "2019-01-31"))), index=feriali("2018-12-01", "2019-01-31"))
    sim = conto_piccolo(cal, 100.0, tassi=tassi)[0]
    for a, b in zip(cal[:-1], cal[1:]):                                            # nessun cambio dopo il 2 gennaio
        atteso = sim["contanti"].loc[a] * (1 + float(tassi.loc[a]) / 100 / 360 * (b - a).days)
        assert sim["contanti"].loc[b] == pytest.approx(atteso, rel=1e-12)


def test_l_assicurazione_e_gli_interessi():
    cal = feriali("2019-01-02", "2019-06-28")
    s = {date(2019, 1, 2): 100.0, date(2019, 2, 1): 108.0, date(2019, 3, 1): 95.0, date(2019, 4, 1): 101.0, date(2019, 5, 1): 112.0}
    sim, _, cassa = conto_piccolo(cal, s)
    a = p064.assicurazione(sim, date(2019, 2, 1), date(2019, 5, 31))
    scala = p001.CAPITALE / sim["valore"].loc[date(2019, 1, 31)]
    giorni = [g for g in cal if date(2019, 2, 1) <= g <= date(2019, 5, 31)]
    interessi = sum(sim["contanti"].loc[cal[cal.index(g) - 1]] * cassa.loc[g] for g in giorni) * scala
    assert a["interessi"] == pytest.approx(interessi, rel=1e-9)                    # l'identità del conto torna
    t = sim["cambi"]
    dentro = t[(t["giorno"] >= date(2019, 2, 1)) & (t["giorno"] <= date(2019, 5, 31))]
    assert a["cambi"] == 4 and a["vendute"] == 4 and a["lasciate_scadere"] == 0
    assert a["pagato"] == pytest.approx((sim["call"].loc[date(2019, 1, 31)] + dentro["pagato"].sum()) * scala)
    assert a["recuperato"] == pytest.approx((dentro["recuperato"].sum() + sim["call"].loc[date(2019, 5, 31)]) * scala)
    assert a["fine"] == pytest.approx(p001.CAPITALE * (1 + sim["rendimenti"].loc[giorni]).prod())
    assert a["in_perdita"] == int((dentro["prezzo_venduta"] < dentro["pagata_allora"]).sum()) >= 1   # il marzo a 95


# --- i dati, i campioni e il periodo chiuso ----------------------------------------------------------------------------------------------
def test_il_calendario_i_campioni_e_il_periodo_chiuso():
    f = p064.dati_finti()
    sp = f["spy"]
    c = p064.calcola(f["indici"], sp[sp.index <= date(2024, 12, 31)], f["tassi"])
    assert min(c["cal"]) == date(1993, 1, 4) and max(c["cal"]) == date(2024, 12, 31)          # niente dal 2025
    assert c["solo_spx"] == [date(2017, 5, 10)] and c["solo_vix"] == [date(2003, 2, 3)]
    giorni = list(c["varianti"]["costi"]["cambi"]["giorno"])
    assert date(2003, 2, 4) in giorni and date(2003, 2, 3) not in giorni                       # il cambio va al giorno dopo
    assert giorni == p064.primi_del_mese(c["cal"])
    ric = c["campioni"]["ricerca"]
    gc = ric["serie"]["costi"]
    assert gc.index.min() == date(2016, 1, 4) and gc.index.max() == date(2024, 12, 31)
    assert c["campioni"]["studio"]["serie"]["costi"].index.min() == date(1994, 1, 3)
    # il primo giorno del campione è un cambio: la call di dicembre si vende e il costo sta nel rendimento del 4 gennaio 2016
    v = c["varianti"]["costi"]
    x = v["cambi"].set_index("giorno").loc[date(2016, 1, 4)]
    assert v["valore"].loc[date(2016, 1, 4)] == pytest.approx(x["v_prima"] - x["costi"])
    assert gc.loc[date(2016, 1, 4)] == pytest.approx(v["valore"].loc[date(2016, 1, 4)] / v["valore"].loc[date(2015, 12, 31)] - 1)
    assert ric["cambi"]["giorno"].min() == date(2016, 1, 4) and len(ric["cambi"]) == 108


def test_i_file_della_cboe_senza_il_periodo_chiuso(monkeypatch):
    f = p064.dati_finti()
    monkeypatch.setattr(p064, "indice_cboe", lambda s: f["indici"][s])
    ind = p064.indici()
    assert all(x.index.max() <= date(2024, 12, 31) and x.index.min() >= date(1993, 1, 1) for x in ind.values())
    assert f["indici"]["SPX"].index.max() > date(2026, 1, 1)                                   # i dati finti li avevano


# --- lo Sharpe dell'esame oltre i contanti -------------------------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    f = p064.dati_finti()
    sp = f["spy"]
    tassi = pd.Series(np.where(np.arange(len(f["tassi"])) % 2, 1.0, 4.0), index=f["tassi"].index)   # un tasso che cambia
    c = p064.calcola(f["indici"], sp[sp.index <= date(2024, 12, 31)], tassi)
    ric = c["campioni"]["ricerca"]
    gc = ric["serie"]["costi"]
    tutte_o = {"P064_call_indice": oltre_i_contanti(gc, tassi)}
    e = p064.esame_da_sola(ric["serie"], ric["spy"], tutte_o, tassi, date(2016, 1, 1), p064.CHIUSO_DAL)
    cal = list(gc.index)
    atteso = gc - contanti(cal, tassi).reindex(cal).fillna(0.0)
    assert np.allclose(e["go"]["costi"].to_numpy(), atteso.to_numpy())
    assert sr(e["go"]["costi"]) < sr(gc)                                           # togliere i contanti abbassa lo Sharpe
    assert e["condizioni"][0] == (sr(e["go"]["costi"]) > sr(oltre_i_contanti(ric["spy"], tassi)))


# --- le fermate --------------------------------------------------------------------------------------------------------------------------
def _rete_finta(monkeypatch, tmp_path):
    f = p064.dati_finti()
    monkeypatch.setattr(p064, "RISULTATI", tmp_path / "P064_risultati.md")
    monkeypatch.setattr(p064, "dtb3", lambda: f["tassi"])
    monkeypatch.setattr(p064, "indice_cboe", lambda s: f["indici"][s])
    monkeypatch.setattr(p064, "spy", lambda dal, al: f["spy"][(f["spy"].index >= date.fromisoformat(dal))
                                                              & (f["spy"].index <= date.fromisoformat(al))])
    return f


def _cartella_finta(monkeypatch, tmp_path):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for x in (tmp_path / "serie").glob("P064_*.csv"):                             # come prima del primo lancio
        x.unlink()
    monkeypatch.setattr(p001, "QUI", tmp_path)                                    # carica_serie e salva_serie: nella cartella finta
    return sorted(x.name for x in (tmp_path / "serie").iterdir())


def test_senza_fred_ci_si_ferma(tmp_path, monkeypatch):
    prima = _cartella_finta(monkeypatch, tmp_path)
    _rete_finta(monkeypatch, tmp_path)

    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p064, "dtb3", senza_rete)
    monkeypatch.setattr(p064, "indice_cboe", lambda s: pytest.fail("la CBOE non si interroga"))
    with pytest.raises(SystemExit, match="prova 64 fermata.*DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p064.main()
    monkeypatch.setattr(p064, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))     # non copre il 1993-2024
    with pytest.raises(SystemExit, match="non copre"):
        p064.main()
    assert not (tmp_path / "P064_risultati.md").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


def test_senza_cboe_o_yahoo_ci_si_ferma(tmp_path, monkeypatch):
    prima = _cartella_finta(monkeypatch, tmp_path)
    f = _rete_finta(monkeypatch, tmp_path)

    def cboe(s):
        if s == "VIX":
            raise ConnectionError("CBOE non risponde")
        return f["indici"][s]
    monkeypatch.setattr(p064, "indice_cboe", cboe)
    monkeypatch.setattr(p064, "spy", lambda *a: pytest.fail("Yahoo non si interroga"))
    with pytest.raises(SystemExit, match="VIX della CBOE"):
        p064.main()
    corto = f["indici"]["SPX"][f["indici"]["SPX"].index >= date(2000, 1, 3)]
    monkeypatch.setattr(p064, "indice_cboe", lambda s: corto if s == "SPX" else f["indici"][s])
    with pytest.raises(SystemExit, match="SPX della CBOE.*non copre"):                         # un file che parte tardi
        p064.main()
    monkeypatch.setattr(p064, "indice_cboe", lambda s: f["indici"][s])

    def yahoo(*a):
        raise ConnectionError("Yahoo non risponde")
    monkeypatch.setattr(p064, "spy", yahoo)
    with pytest.raises(SystemExit, match="SPY di Yahoo"):
        p064.main()
    assert not (tmp_path / "P064_risultati.md").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


# --- il programma intero ---------------------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    _cartella_finta(monkeypatch, tmp_path)
    f = _rete_finta(monkeypatch, tmp_path)
    viste = []
    vera = asticella.sharpe_corretto
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera(c, t, **k))
    p064.main()

    testo = (tmp_path / "P064_risultati.md").read_text()
    for pezzo in ("# Prova 64 — risultati", "ambiguità chiuse così", "**Esito da sola**", "Esito da sola (da leggere: non decide)",
                  "Esito della miscela", "L'alfa contro lo SPY", "Senza il mese migliore", "l'assicurazione è costata",
                  "I mesi con la call a zero", "**il 2020**", "**il 2022**", "la versione con il 20% in call", "| 1994 |", "| 2024 |",
                  "2017-05-10 (1)", "2003-02-03 (1)", "## Esito"):
        assert pezzo in testo, pezzo
    assert "nan" not in testo.split("## L'esame da sola")[1].split("## Da leggere")[0]
    # le serie salvate: i rendimenti con i costi del 2016-2024 (con i contanti, non oltre)
    tassi, sp = f["tassi"], f["spy"]
    c = p064.calcola(f["indici"], sp[sp.index <= date(2024, 12, 31)], tassi)
    gc = c["campioni"]["ricerca"]["serie"]["costi"]
    salvata = pd.read_csv(tmp_path / "serie" / "P064_call_indice.csv", index_col=0)["rendimento"]
    assert salvata.index[0] == "2016-01-04" and np.allclose(salvata.to_numpy(), gc.to_numpy())
    misc = p001.carica_serie()["P025_miscela"]
    comuni = misc.index.intersection(gc.index)
    m64 = pd.read_csv(tmp_path / "serie" / "P064_miscela.csv", index_col=0)["rendimento"]
    assert np.allclose(m64.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    # l'asticella: la candidata e tutte le serie del conto oltre i contanti, con le due serie nuove
    assert len(viste) == 2
    candidata, tutte = viste[0]
    assert np.allclose(candidata.to_numpy(), oltre_i_contanti(gc, tassi).to_numpy())
    assert np.allclose(tutte["P025_miscela"].to_numpy(), oltre_i_contanti(misc, tassi).to_numpy())
    assert {"P064_call_indice", "P064_miscela"} <= set(tutte)
    assert viste[1][0].index.min() == date(1994, 1, 3) and viste[1][0].index.max() == date(2015, 12, 31)


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    prima = _cartella_finta(monkeypatch, tmp_path)
    monkeypatch.setattr(p064, "RISULTATI", tmp_path / "P064_risultati.md")
    for nome in ("dtb3", "indice_cboe", "spy"):
        monkeypatch.setattr(p064, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    p064.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P064_risultati.md").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
    assert not list((tmp_path / "serie").glob("P064_*"))

