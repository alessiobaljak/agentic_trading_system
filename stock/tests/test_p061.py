"""La prova 61 (gli indicatori dei trader) senza rete: le tre regole su serie fatte a mano (le rotture del canale e lo stato fra le due,
la media di 200 con l'uguale, l'RSI di Wilder a 2 sedute contro un conto a mano, l'uscita sopra la media di 5), niente storia → fuori,
la decisione alla chiusura e l'ordine all'apertura dopo, il cambio d'elenco del mese (uscite vendute, entrate comprate solo se dentro,
lo stato dalla storia di prima), niente leva, i costi doppi, lo Sharpe dell'esame oltre i contanti, le fermate senza FRED, Yahoo o
Alpaca, e il programma intero su dati finti (niente rete, niente prezzi veri)."""
import math
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from stock.prove import p001, p061
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.portafoglio import StatoConto

TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("2014-01-02", "2025-01-31")])


def serie(valori, dal: str = "2020-01-01") -> pd.Series:
    giorni = [d.date() for d in pd.bdate_range(dal, periods=len(valori))]
    return pd.Series(np.asarray(valori, float), index=pd.Index(giorni))


def barre_da(chiusure: pd.Series, aperture=None) -> pd.DataFrame:
    c = chiusure.to_numpy(float)
    a = np.r_[c[0], c[:-1]] * 1.01 if aperture is None else np.asarray(aperture, float)
    idx = pd.DatetimeIndex([pd.Timestamp(d) for d in chiusure.index]).tz_localize(p061.NY)
    return pd.DataFrame({"open": a, "high": np.maximum(a, c), "low": np.minimum(a, c), "close": c, "dividendo": 0.0,
                         "frazionamento": 1.0}, index=idx)


# --- le tre regole ----------------------------------------------------------------------------------------------------------------------
def test_supporti_e_resistenze_le_rotture_e_lo_stato_fra_le_due():
    x = [100.0] * 50 + [101.0, 100.5, 101.0, 100.2, 99.0, 100.0, 102.0]
    s = p061.canale(serie(x))
    assert not s.iloc[:50].any()                            # meno di 51 chiusure: fuori
    # 101 rompe la resistenza (100); 100,5 e 101 (uguale al massimo, non lo supera) restano dentro; 99 rompe il supporto (100);
    # 100 resta fuori (fra le due); 102 rompe di nuovo la resistenza (101)
    assert s.iloc[50:].tolist() == [True, True, True, True, False, False, True]
    assert not p061.canale(serie([100.0] * 51)).any()       # uguale al massimo delle 50 prima: non supera
    assert not p061.canale(serie([100.0] * 49 + [105.0])).any()          # 50 chiusure soltanto: fuori anche se rompe
    assert not p061.canale(serie([100.0] * 50 + [99.0, 98.0])).any()     # il supporto rotto da fuori: si resta fuori


def test_la_media_di_200_con_l_uguale():
    uguale = [99.0, 101.0] * 99 + [100.0, 100.0]           # 200 chiusure, media esatta 100 = la chiusura del giorno
    m = p061.media_200(serie(uguale))
    assert not m.any()                                      # uguale alla media: fuori
    sopra = p061.media_200(serie(uguale[:-1] + [100.5]))
    assert sopra.iloc[-1] and not sopra.iloc[:-1].any()     # sopra: dentro; prima della 200ª chiusura fuori
    assert not p061.media_200(serie(uguale[:-1])).any()     # 199 chiusure: fuori
    rng = np.random.default_rng(1)
    x = serie(100 * np.exp(np.cumsum(rng.normal(0, 0.01, 600))))
    atteso = x > x.rolling(200).mean()
    assert (p061.media_200(x) == atteso).all()               # uguale al conto di pandas (la media compresa la chiusura del giorno)


def test_l_rsi_di_wilder_a_2_sedute_contro_un_conto_a_mano():
    r = p061.rsi_wilder(serie([10.0, 11.0, 10.5, 10.7, 10.2]))
    # variazioni +1, −0,5, +0,2, −0,5. Alla terza chiusura le medie semplici delle prime due: guadagni 0,5, perdite 0,25 → RSI 66,67;
    # poi α = 1/2: guadagni (0,5 + 0,2) / 2 = 0,35, perdite (0,25 + 0) / 2 = 0,125 → 73,68; guadagni 0,175, perdite 0,3125 → 35,90
    assert np.isnan(r.iloc[0]) and np.isnan(r.iloc[1])
    assert r.iloc[2:].tolist() == pytest.approx([100 - 100 / 3, 100 - 100 / 3.8, 100 - 100 / 1.56])
    assert p061.rsi_wilder(serie([10.0, 9.0, 8.0, 7.0])).iloc[2:].tolist() == [0.0, 0.0]
    assert p061.rsi_wilder(serie([10.0, 11.0, 12.0])).iloc[2] == 100.0
    assert p061.rsi_wilder(serie([10.0, 10.0, 10.0])).iloc[2] == 50.0
    assert p061.rsi_wilder(serie([10.0, 11.0])).isna().all()          # meno di 3 chiusure: niente


def test_l_rsi_a_2_sedute_entra_sotto_10_sopra_la_media_di_200_ed_esce_sopra_la_media_di_5():
    salita = [100 + 0.5 * i for i in range(200)]                       # sempre sopra la media di 200
    x = serie(salita + [190.0, 185.0, 200.0, 201.0, 195.0, 188.0, 180.0])
    s = p061.connors(x)
    rsi = p061.rsi_wilder(x)
    assert rsi.iloc[200] < 10 and x.iloc[200] > x.iloc[1:201].mean()  # il crollo: RSI sotto 10, ancora sopra la media di 200
    assert not s.iloc[:200].any()
    # dentro dalla chiusura del crollo; 185 resta dentro (sotto la media di 5); 200 è sopra la media delle ultime 5 → fuori; 201,
    # sopra la media di 5, da fuori non conta; 195 e 188 scendono ma l'RSI non è sotto 10; 180: RSI 7,45, sopra la media di 200 → dentro
    assert x.iloc[201] < x.iloc[197:202].mean() and x.iloc[202] > x.iloc[198:203].mean()
    assert rsi.iloc[204:206].min() > 10 and rsi.iloc[206] < 10 and x.iloc[206] > x.iloc[7:207].mean()
    assert s.iloc[200:].tolist() == [True, True, False, False, False, False, True]
    discesa = serie([300 - 0.5 * i for i in range(200)] + [150.0, 140.0])
    assert p061.rsi_wilder(discesa).iloc[-1] < 10 and not p061.connors(discesa).any()   # sotto la media di 200: non entra
    assert not p061.connors(serie(salita[:198] + [190.0])).any()      # 199 chiusure: fuori


def test_senza_storia_si_resta_fuori():
    corta = serie([100.0] * 30 + [110.0, 90.0, 120.0])
    st = p061.stati_di({"X": corta, "Y": serie(np.linspace(100, 150, 150))}, p061.media_200)
    assert set(st) == {"X", "Y"} and not any(st["X"].values()) and not any(st["Y"].values())
    for regola in p061.REGOLE.values():
        assert not regola(corta).any()


# --- l'esecuzione nel simulatore ------------------------------------------------------------------------------------------------------
def _spy_a_mano():
    ch = serie([100.0] * 50 + [105.0] + [106.0] * 4 + [90.0] + [91.0] * 4)
    b = barre_da(ch)
    st = p061.stati_di({"SPY": ch}, p061.canale)
    return ch, b, st


def test_la_decisione_alla_chiusura_e_l_ordine_all_apertura_dopo():
    ch, b, st = _spy_a_mano()
    g = list(ch.index)
    assert st["SPY"][g[50]] and not st["SPY"][g[49]] and not st["SPY"][g[55]]
    p = p061.conto({"SPY": b}, st, lambda d: ("SPY",), 1, {"SPY": p061.COSTI_SPY}, TASSI, g[1], g[-1])
    es = p["out"]["costi"].esecuzioni
    c = p061.COSTI_SPY.mezzo_scarto + p061.COSTI_SPY.slittamento
    n = int(0.98 * 100_000 / 105.0)
    assert list(es["giorno"]) == [g[51], g[56]]                        # il giorno di borsa dopo la rottura: all'apertura
    assert list(es["quantita"]) == [n, -n]
    assert es["prezzo"].tolist() == pytest.approx([b["open"].iloc[51] * (1 + c), b["open"].iloc[56] * (1 - c)])
    senza = p["out"]["senza costi"].esecuzioni
    assert senza["prezzo"].tolist() == pytest.approx([b["open"].iloc[51], b["open"].iloc[56]])
    z = p["zero"]["senza costi"]
    v51 = 100_000 - n * b["open"].iloc[51] + n * 106.0                 # il giorno dell'entrata: dall'apertura alla chiusura
    assert z.loc[g[50]] == 0 and z.loc[g[51]] == pytest.approx(v51 / 100_000 - 1)
    # i contanti al tasso: il primo giorno tutto in contanti, il giorno dopo l'entrata il 2% circa
    gg = p["g"]["senza costi"]
    assert gg.loc[g[50]] == pytest.approx(0.02 / 360 * (g[50] - g[49]).days)
    assert gg.loc[g[52]] - z.loc[g[52]] == pytest.approx(p["out"]["senza costi"].cassa[g[51]] * 0.02 / 360 * (g[52] - g[51]).days)


def test_i_costi_doppi_sono_il_doppio():
    ch, b, st = _spy_a_mano()
    g = list(ch.index)
    assert p061.COSTI_SPY == Costi(mezzo_scarto=0.37 / 2 * 1e-4, slittamento=0.5e-4, per_azione=0.005, minima=1.0,
                                   massima_percentuale=0.01)
    p = p061.conto({"SPY": b}, st, lambda d: ("SPY",), 1, {"SPY": p061.COSTI_SPY}, TASSI, g[1], g[-1])
    v = {k: r.valore.iloc[-1] for k, r in p["out"].items()}
    assert v["senza costi"] - v["costi doppi"] == pytest.approx(2 * (v["senza costi"] - v["costi"]), rel=1e-9)
    assert v["senza costi"] > v["costi"] > v["costi doppi"]
    es = p["out"]["costi doppi"].esecuzioni
    assert list(es["commissione"]) == pytest.approx([2 * max(1.0, 0.005 * q) for q in es["quantita"].abs()])


def _azioni_a_mano():
    """A e B salgono da settembre 2019 (dentro), C rompe la resistenza il 15 gennaio 2020 (prima di entrare nell'elenco), D è piatta."""
    giorni = [d.date() for d in pd.bdate_range("2019-09-02", "2020-03-31") if (d.month, d.day) != (1, 1)]
    k15 = giorni.index(date(2020, 1, 15))
    sale = [100.0] * 50 + [100.0 + 0.1 * (i + 1) for i in range(len(giorni) - 50)]
    ch = {"A": sale, "B": [2 * x for x in sale], "C": [100.0] * k15 + [101.0 + 0.1 * i for i in range(len(giorni) - k15)],
          "D": [100.0] * len(giorni)}
    rett = {s: pd.Series(v, index=pd.Index(giorni)) for s, v in ch.items()}
    return giorni, rett


def test_il_cambio_d_elenco_del_mese():
    _, rett = _azioni_a_mano()
    st = p061.stati_di(rett, p061.canale)                              # su tutta la storia, da settembre
    fine_gennaio, primo_febbraio = date(2020, 1, 31), date(2020, 2, 3)
    assert st["C"][fine_gennaio] and not st["D"][fine_gennaio] and st["A"][fine_gennaio]
    tardi = p061.stati_di({"C": rett["C"][rett["C"].index >= date(2020, 2, 1)]}, p061.canale)
    assert not any(tardi["C"].values())                                # con la storia solo da febbraio C sarebbe fuori
    elenchi = {"2020-01": ["A", "B"], "2020-02": ["B", "C", "D"], "2020-03": ["B", "C", "D"]}
    avvio = date(2019, 12, 31)
    barre = {s: barre_da(x[x.index >= avvio]) for s, x in rett.items()}
    p = p061.conto(barre, st, lambda d: elenchi.get(f"{d:%Y-%m}", []), 3, {s: Costi() for s in barre}, TASSI, date(2020, 1, 2),
                   date(2020, 3, 31), varianti=p061.VARIANTI[2:])
    es = p["out"]["senza costi"].esecuzioni
    righe = sorted(zip(es["giorno"], es["simbolo"], es["quantita"]))
    v_gen = 100_000.0
    v_feb = p["out"]["senza costi"].valore.loc[fine_gennaio]
    assert righe == [(date(2020, 1, 2), "A", int(0.98 * v_gen / 3 / rett["A"].loc[avvio])),
                     (date(2020, 1, 2), "B", int(0.98 * v_gen / 3 / rett["B"].loc[avvio])),
                     (primo_febbraio, "A", -int(0.98 * v_gen / 3 / rett["A"].loc[avvio])),          # uscita dall'elenco: venduta
                     (primo_febbraio, "C", int(0.98 * v_feb / 3 / rett["C"].loc[fine_gennaio]))]    # entrata dentro: comprata
    # B resta in mano senza riportarla a un terzo; D entra ma la regola è fuori: non si compra; prima del 2 gennaio niente
    assert p["registro"]["senza costi"] == {"ridotti": 0, "non comprati": 0}


def test_niente_leva_si_compra_quanto_pagano_i_contanti():
    g, dopo = date(2020, 3, 2), date(2020, 3, 3)
    reg = {}
    decidi = p061.strategia(lambda d: ["A", "B"], {"A": {g: True}, "B": {g: True}}, {"A": {g: 950.0}, "B": {g: 100.0}}, {g: dopo}, 2,
                            registro=reg)
    stato = StatoConto(contanti=5_000.0, azioni={"A": 100.0}, ultimo_prezzo={"A": 950.0, "B": 100.0})   # A è salita: 95% del conto
    ordini = decidi(g, None, stato)
    assert [(s, o.quantita) for s, o in ordini] == [("B", int(5_000 / (100.0 * 1.01)))]                # non 490 (un mezzo del 98%)
    assert reg == {"ridotti": 1, "non comprati": 0}
    stato = StatoConto(contanti=50.0, azioni={"A": 100.0}, ultimo_prezzo={"A": 950.0, "B": 100.0})
    assert decidi(g, None, stato) == [] and reg["non comprati"] == 1
    stato = StatoConto(contanti=5_000.0, azioni={"A": 100.0, "C": 50.0}, ultimo_prezzo={"A": 950.0, "C": 10.0})
    ordini = decidi(g, None, stato)                                    # C fuori dall'elenco: venduta, e i suoi soldi pagano B
    assert [(s, o.quantita) for s, o in ordini] == [("C", -50.0), ("B", int(5_500 / (100.0 * 1.01)))]


# --- l'esame ---------------------------------------------------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    cal = [d.date() for d in pd.bdate_range("2016-01-04", "2024-12-31")]
    cassa = contanti(cal, TASSI)
    rng = np.random.default_rng(61)
    rumore = rng.normal(0, 1e-5, len(cassa))
    g = cassa + (rumore - rumore.mean())                               # i soli contanti, con un rumore piccolo e a media zero
    spy_r = cassa + 0.0008 + rng.normal(0, 0.01, len(cassa))
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(cassa)), index=cassa.index)
    miscela = miscela[miscela.index >= date(2016, 11, 1)]
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(cassa)), index=cassa.index), "P061_S_SPY": g}
    parte = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r, "trimestri_dal": date(2016, 1, 1)}
    c = {"parti": {"P061_S_SPY": parte}, "studio": {}, "tenere": {"g": {"costi": g}}}
    tutte_o = p061.esami(c, tutte, TASSI)
    e, mi = parte["e"], parte["mi"]
    assert sr(g) > 10 > sr(spy_r)                                      # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]                   # oltre i contanti no
    assert e["go"]["costi"].equals(oltre_i_contanti(g, TASSI)) and e["spy_o"].equals(oltre_i_contanti(spy_r, TASSI))
    assert set(tutte_o) == set(tutte) and all(tutte_o[k].equals(oltre_i_contanti(tutte[k].dropna(), TASSI)) for k in tutte)
    o = oltre_i_contanti(g, TASSI)
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, TASSI)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(miscela, g.loc[miscela.index])[0, 1])) and mi["entra"] == all(mi["condizioni"])
    assert c["tenere"]["o"].equals(o)


# --- le fermate ------------------------------------------------------------------------------------------------------------------------
def test_senza_fred_yahoo_o_alpaca_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setattr(p061, "RISULTATI", tmp_path / "P061_risultati.md")

    def rotta(chi):
        def f(*a, **k):
            raise ConnectionError(f"{chi} non risponde")
        return f
    monkeypatch.setattr(p061, "dtb3", rotta("FRED"))
    monkeypatch.setattr(p061, "spy_barre", lambda *a: pytest.fail("prima di Yahoo ci si ferma"))
    monkeypatch.setattr(p061, "scarica", lambda *a, **k: pytest.fail("prima di Alpaca ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p061.main()
    monkeypatch.setattr(p061, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))          # non copre il 1993-2024
    with pytest.raises(SystemExit, match="non copre"):
        p061.main()
    tassi = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2025-01-31")])
    monkeypatch.setattr(p061, "dtb3", lambda: tassi)
    monkeypatch.setattr(p061, "spy_barre", rotta("Yahoo"))
    with pytest.raises(SystemExit, match="SPY di Yahoo.*Yahoo non risponde"):
        p061.main()
    spy_finto = p061.fonti_finte().spy()
    monkeypatch.setattr(p061, "spy_barre", lambda *a: spy_finto[spy_finto.index.year >= 2000])     # non copre il 1993
    with pytest.raises(SystemExit, match="SPY di Yahoo.*non copre"):
        p061.main()
    monkeypatch.setattr(p061, "spy_barre", lambda *a: spy_finto)
    monkeypatch.setattr(p061, "scarica", rotta("Alpaca"))
    with pytest.raises(SystemExit, match="Alpaca"):
        p061.main()
    monkeypatch.setattr(p061, "scarica", lambda *a, **k: ["NVDA"])                                 # un errore passeggero
    with pytest.raises(SystemExit, match="errori passeggeri di Alpaca per NVDA"):
        p061.main()
    assert not (tmp_path / "P061_risultati.md").exists()
    finti, fonte = p061.tassi_dei_buoni(finta=True)                                                 # la prova locale: niente FRED
    assert (finti == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P061_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)                         # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p061, "RISULTATI", tmp_path / "P061_risultati.md")
    monkeypatch.setattr(p061, "fonti_vere", p061.fonti_finte)
    tassi = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2025-01-31")])
    monkeypatch.setattr(p061, "dtb3", lambda: tassi)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p061.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p061, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p061.main()

    c = tenuto["c"]
    nomi = [f"P061_{r}_{i}" for r in "SMR" for i in ("SPY", "dieci")]
    assert list(c["parti"]) == nomi and list(c["studio"]) == [f"P061_{r}_SPY" for r in "SMR"]
    misc = p001.carica_serie()["P025_miscela"]
    for n in nomi:                                                     # le 12 serie salvate: con i costi e i contanti al tasso
        gc = c["parti"][n]["g"]["costi"]
        salvata = pd.read_csv(tmp_path / "serie" / f"{n}.csv", index_col=0)["rendimento"]
        assert np.allclose(salvata.to_numpy(), gc.to_numpy())
        comuni = misc.index.intersection(gc.index)
        m = pd.read_csv(tmp_path / "serie" / f"{n}_miscela.csv", index_col=0)["rendimento"]
        assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
        d = gc - c["parti"][n]["zero"]["costi"]
        assert (d >= -1e-15).all() and d.mean() > 0                    # i contanti al tasso, non oltre i contanti
    spy_c = c["parti"]["P061_M_SPY"]["g"]["costi"]
    assert spy_c.index.min() == date(2016, 1, 4) and spy_c.index.max() == date(2024, 12, 31)
    dieci = c["parti"]["P061_M_dieci"]["g"]["costi"]
    assert dieci.index.min() == date(2016, 5, 2) and dieci.index.max() == date(2024, 12, 31)
    stu = c["studio"]["P061_S_SPY"]["g"]["costi"]
    assert stu.index.min() == date(1994, 1, 3) and stu.index.max() == date(2015, 12, 31)
    # il conto dello SPY parte il 1° giugno 2015: il 31 dicembre 2015 la posizione è già quella della regola del giorno prima
    m = c["parti"]["P061_M_SPY"]
    assert m["out"]["costi"].valore.index.min() == date(2015, 6, 1)
    assert (m["out"]["costi"].cassa[date(2015, 12, 31)] < 0.05) == m["stati"]["SPY"][date(2015, 12, 30)]
    # le 10 azioni: AGN senza prezzi, MRNA e PLTR più tardi; M e R fuori finché non ci sono 200 sedute (fino a ottobre 2016)
    assert c["senza"] == ["AGN (FileNotFoundError)"] and c["avvio"] == date(2016, 4, 29)
    es = c["parti"]["P061_M_dieci"]["out"]["costi"].esecuzioni
    assert es["giorno"].min() >= date(2016, 10, 1) and not len(es[es["simbolo"] == "AGN"])
    assert c["senza_storia"]["M"] > c["senza_storia"]["S"] > 0
    # l'asticella: 9 esami (6 parti e 3 dello SPY 1994-2015), sempre lo stesso conto: le serie di prima più tutte e 12
    assert len(viste) == 9
    for cand, tutte in viste:
        assert set(tutte) == prima | set(nomi) | {n + "_miscela" for n in nomi}
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(c["parti"]["P061_S_SPY"]["g"]["costi"], tassi).to_numpy())
    assert np.allclose(viste[0][1]["P025_miscela"].to_numpy(), oltre_i_contanti(misc, tassi).to_numpy())
    testo = (tmp_path / "P061_risultati.md").read_text()
    for pezzo in ("# Prova 61 — risultati", "ambiguità chiuse così", "AMBIGUITÀ DA CHIUDERE", "## I dati", "## In breve",
                  "**Esito da sola**", "Esito della miscela", "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza",
                  "Senza il mese migliore", "Contro le stesse 10 tenute sempre", "Le stesse 10 tenute sempre", "Marzo 2020; il 2022",
                  "Entrate l'anno", "I costi pagati", "La parte dei posti dentro", "1994-2015", "## Esito", "Nel conto: 12 prove",
                  "AGN (FileNotFoundError)", "MRNA 2018-12-07"):
        assert pezzo in testo, pezzo
    esame = testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p061, "RISULTATI", tmp_path / "P061_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "spy_barre", "scarica", "prepara_titolo", "fonti_vere"):
        monkeypatch.setattr(p061, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p061.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P061_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
