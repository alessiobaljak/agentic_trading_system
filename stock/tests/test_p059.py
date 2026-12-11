"""La prova 59 (il condor sull'indice) senza rete: il giorno del cambio (festa e buco del file), T, i prezzi d'esercizio e W contro un
caso fatto a mano, il prezzo di Black, il costo del cambio (minimo di 0,10, 5%, commissioni, raddoppio), il costo tolto solo nei giorni
del cambio, lo Sharpe dell'esame oltre i contanti, la lettura dei file della CBOE, il periodo chiuso tolto, le fermate senza FRED, CBOE o
Yahoo, e il programma intero su dati finti (niente rete, niente prezzi veri)."""
import math
import shutil
from datetime import date
from statistics import NormalDist

import numpy as np
import pandas as pd
import pytest

from stock.prove import p001, p059
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella


def feriali(a: str, b: str, senza=()) -> list[date]:
    senza = set(senza)
    return [d.date() for d in pd.bdate_range(a, b) if d.date() not in senza]


# --- il giorno del cambio ------------------------------------------------------------------------------------------------------------
def test_il_terzo_venerdi():
    assert p059.terzo_venerdi(2019, 4) == date(2019, 4, 19)
    assert p059.terzo_venerdi(2020, 10) == date(2020, 10, 16)
    assert p059.terzo_venerdi(2024, 3) == date(2024, 3, 15)          # il mese comincia di venerdì
    assert p059.terzo_venerdi(2026, 12) == date(2026, 12, 18)


def test_il_giorno_del_cambio_e_la_festa():
    cal = feriali("2019-01-01", "2019-06-30", senza=[date(2019, 4, 19)])     # venerdì santo
    cambi = p059.giorni_del_cambio(cal)
    assert [c.giorno for c in cambi] == [date(2019, 1, 18), date(2019, 2, 15), date(2019, 3, 15), date(2019, 4, 18),
                                         date(2019, 5, 17), date(2019, 6, 21)]
    assert cambi[0] == p059.Cambio(date(2019, 1, 18), date(2019, 1, 17), date(2019, 1, 18), "")
    assert cambi[3] == p059.Cambio(date(2019, 4, 18), date(2019, 4, 17), date(2019, 4, 18), "festa")
    # un pezzo che comincia dopo il terzo venerdì del suo mese non ha il cambio di quel mese
    assert [c.giorno for c in p059.giorni_del_cambio(feriali("2019-01-18", "2019-02-28"))] == [date(2019, 2, 15)]


def test_il_buco_del_file_e_t():
    borsa = feriali("2020-09-01", "2020-11-30")
    cal = [g for g in borsa if g != date(2020, 10, 16)]                        # il file del CNDR non ha il 16 ottobre 2020
    lett = p059.giorni_del_cambio(cal, borsa=borsa)
    assert lett[1] == p059.Cambio(date(2020, 10, 15), date(2020, 10, 14), date(2020, 10, 15), "buco del file")
    assert p059.giorni_del_cambio(cal)[1].spostato == "festa"                  # senza i giorni veri non si sa
    assert p059.giorni_fino_al_dopo(lett) == {date(2020, 9, 18): 27, date(2020, 10, 15): 36, date(2020, 11, 20): 28}
    buchi = p059.giorni_del_cambio(cal, borsa=borsa, nei_buchi=True)
    assert buchi[1] == p059.Cambio(date(2020, 10, 16), date(2020, 10, 15), date(2020, 10, 19), "buco del file")
    assert p059.giorni_fino_al_dopo(buchi) == {date(2020, 9, 18): 28, date(2020, 10, 16): 35, date(2020, 11, 20): 28}
    # da dicembre a gennaio; l'ultimo cambio va al terzo venerdì del mese dopo dal calendario (18 dicembre 2026)
    dg = p059.giorni_del_cambio(feriali("2023-12-01", "2024-01-31"))
    assert p059.giorni_fino_al_dopo(dg) == {date(2023, 12, 15): 35, date(2024, 1, 19): 28}


def test_il_cambio_non_scavalca_il_periodo_chiuso():
    cal = feriali("2024-12-01", "2024-12-31") + feriali("2026-09-21", "2026-09-30")
    with pytest.raises(ValueError, match="stessa settimana"):
        p059.giorni_del_cambio(cal)
    x = pd.Series(1.0, index=feriali("2024-12-01", "2026-11-30"))
    storia, avanti = p059.separa(x)
    assert storia.index.max() == date(2024, 12, 31) and avanti.index.min() == date(2026, 9, 21)
    assert not any(date(2025, 1, 1) <= g <= date(2026, 9, 20) for g in [*storia.index, *avanti.index])


# --- il modello dei costi ------------------------------------------------------------------------------------------------------------
def test_prezzi_d_esercizio_e_w_fatti_a_mano():
    s, sigma, t = 4000.0, 0.20, 28 / 365
    v = 0.2 * math.sqrt(28 / 365)                                   # 0,0553940
    z80, z95 = 0.8416212335729143, 1.6448536269514722               # Φ⁻¹(0,80) e Φ⁻¹(0,95) dalle tavole
    attesi = {"put venduta": 4000 * math.exp(-z80 * v + v * v / 2), "put ala": 4000 * math.exp(-z95 * v + v * v / 2),
              "call venduta": 4000 * math.exp(z80 * v + v * v / 2), "call ala": 4000 * math.exp(z95 * v + v * v / 2)}
    k = p059.prezzi_d_esercizio(s, sigma, t)
    for n, x in attesi.items():
        assert k[n] == pytest.approx(x, rel=1e-12)
    assert k["put venduta"] == pytest.approx(3823.66, abs=0.01) and k["put ala"] == pytest.approx(3657.26, abs=0.01)
    assert k["call venduta"] == pytest.approx(4197.33, abs=0.01) and k["call ala"] == pytest.approx(4388.31, abs=0.01)
    # i delta tornano: put −0,20 e −0,05, call 0,20 e 0,05
    d1 = {n: (math.log(s / x) + v * v / 2) / v for n, x in k.items()}
    nd = NormalDist()
    assert nd.cdf(d1["put venduta"]) - 1 == pytest.approx(-0.20) and nd.cdf(d1["put ala"]) - 1 == pytest.approx(-0.05)
    assert nd.cdf(d1["call venduta"]) == pytest.approx(0.20) and nd.cdf(d1["call ala"]) == pytest.approx(0.05)
    # W: l'ala delle call (190,97) è più larga di quella delle put (166,40)
    assert p059.larghezza(k) == pytest.approx(4388.307417 - 4197.333146, abs=1e-5)
    assert p059.larghezza(k) == pytest.approx(190.97, abs=0.01)


def test_il_prezzo_di_black_fatto_a_mano():
    atm = 100 * (2 * NormalDist().cdf(0.1) - 1)                     # S = K = 100, σ = 20%, T = 1: d1 = 0,1, d2 = −0,1
    assert p059.black(100, 100, 0.2, 1.0, call=True) == pytest.approx(atm) == pytest.approx(7.9656, abs=1e-4)
    assert p059.black(100, 100, 0.2, 1.0, call=False) == pytest.approx(atm)
    c, p = p059.black(100, 90, 0.3, 0.5, True), p059.black(100, 90, 0.3, 0.5, False)
    assert c - p == pytest.approx(100 - 90)                          # parità put-call senza tassi


def test_il_costo_del_cambio():
    prezzi = {"put venduta": 30.0, "put ala": 1.5, "call venduta": 25.0, "call ala": 1.0}
    # mezzi scarti: 30 × 5% / 2 = 0,75; 1,5 × 5% = 0,075 sotto il minimo: 0,10 / 2 = 0,05; 0,625; 0,05 → 1,475; + 0,4 = 1,875
    assert p059.costo(prezzi, 100.0) == pytest.approx(1.875 / 1000)
    assert p059.costo(prezzi, 100.0, 2.0) == pytest.approx(2 * 1.875 / 1000)
    assert p059.costo({"a": 2.0, "b": 2.0, "c": 2.0, "d": 2.0}, 50.0) == pytest.approx((4 * 0.05 + 0.4) / 500)   # 5% = il minimo
    x = p059.condor(4000.0, 0.20, 28 / 365)
    assert x["w"] == pytest.approx(190.97, abs=0.01)
    assert x["costo"] == pytest.approx(p059.costo(x["prezzi"], x["w"]))
    assert min(x["prezzi"].values()) > 2.0                             # tutte sopra i 2 punti: il 5% del prezzo
    assert x["costo"] == pytest.approx((sum(0.05 * p / 2 for p in x["prezzi"].values()) + 0.4) / (10 * x["w"]))
    assert x["xsp"] == pytest.approx(100_000 / (100 * x["w"]))         # un condor XSP vuole 10 × W × 100 / 10 dollari
    y = p059.condor(400.0, 0.20, 28 / 365)                              # un decimo: le ali costano meno di 2 punti
    assert y["prezzi"]["put ala"] < 2.0 < y["prezzi"]["put venduta"] and y["prezzi"]["call ala"] < 2.0 < y["prezzi"]["call venduta"]
    attesi = (0.05 * (y["prezzi"]["put venduta"] + y["prezzi"]["call venduta"]) / 2 + 2 * 0.10 / 2 + 0.4) / (10 * y["w"])
    assert y["costo"] == pytest.approx(attesi)


def test_il_costo_si_toglie_solo_nei_giorni_del_cambio():
    g = feriali("2021-03-15", "2021-03-19")
    ind = pd.Series([100.0, 101.0, 102.0, 101.0, 103.0], index=g)
    c = pd.Series([0.002], index=[g[3]])
    d = p059.rendimenti(ind) - p059.rendimenti(ind, c)
    assert d.tolist() == pytest.approx([0.0, 0.0, 0.002, 0.0])
    assert (p059.rendimenti(ind) - p059.rendimenti(ind, c, 2.0)).tolist() == pytest.approx([0.0, 0.0, 0.004, 0.0])
    with pytest.raises(ValueError, match="senza rendimento"):
        p059.rendimenti(ind, pd.Series([0.001], index=[g[0]]))       # il primo giorno non ha rendimento
    # sul conto intero: la differenza fra senza costi e con i costi è il costo del cambio, solo nei giorni in cui si paga
    cal = feriali("2019-01-01", "2019-12-31", senza=[date(2019, 4, 19)])
    rng = np.random.default_rng(1)
    cndr = pd.Series(100 * np.cumprod(1 + rng.normal(0, 0.005, len(cal))), index=cal)
    spx, vix = pd.Series(3000.0, index=cal), pd.Series(20.0, index=cal)
    cc = p059.conto_del_condor(cndr, spx, vix)
    t = cc["cambi"]
    assert len(t) == 12 and set(t["paga"]) == {c.paga for c in p059.giorni_del_cambio(cal)}
    diff = cc["serie"]["senza costi"] - cc["serie"]["costi"]
    assert set(diff[diff.abs() > 0].index) == set(t["paga"])
    assert diff.loc[list(t["paga"])].to_numpy() == pytest.approx(t["costo"].to_numpy())
    assert (cc["serie"]["senza costi"] - cc["serie"]["costi doppi"]).loc[list(t["paga"])].to_numpy() == \
        pytest.approx(2 * t["costo"].to_numpy())
    assert t["costo"].between(0.0005, 0.005).all() and (t["giorni"].between(27, 36)).all()


# --- l'esame oltre i contanti --------------------------------------------------------------------------------------------------------
def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    cal = feriali("2015-12-31", "2024-12-31")
    tassi = pd.Series(2.0, index=feriali("2015-01-02", "2024-12-31"))
    cassa = contanti(cal, tassi)
    rng = np.random.default_rng(59)
    rumore = rng.normal(0, 1e-5, len(cassa))
    g = cassa + (rumore - rumore.mean())                    # i soli contanti, con un rumore piccolo e a media zero
    spy_r = cassa + 0.001 + rng.normal(0, 0.01, len(cassa))
    serie = {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}
    tutte_o = {f"x{i}": pd.Series(rng.normal(0, 0.01, len(cassa)), index=cassa.index) for i in range(3)}
    e = p059.esame_da_sola(serie, spy_r, tutte_o, tassi, date(2016, 1, 1), date(2025, 1, 1))
    assert sr(g) > 10 > sr(spy_r)                            # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]         # oltre i contanti no
    assert e["go"]["costi"].equals(oltre_i_contanti(g, tassi)) and e["spy_o"].equals(oltre_i_contanti(spy_r, tassi))
    o = oltre_i_contanti(g, tassi)
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    grezzi = p059.trimestri(g, date(2016, 1, 1), date(2025, 1, 1))
    assert all(x > 0 for x in grezzi) and e["quota"] < 0.8   # i trimestri si contano oltre i contanti


def test_la_miscela_si_conta_oltre_i_contanti():
    cal = feriali("2016-11-01", "2024-12-31")
    tassi = pd.Series(3.0, index=feriali("2016-01-04", "2024-12-31"))
    rng = np.random.default_rng(7)
    m = pd.Series(rng.normal(3e-4, 0.005, len(cal)), index=cal)
    gc = pd.Series(rng.normal(2e-4, 0.004, len(cal)), index=cal)
    spy_r = pd.Series(rng.normal(4e-4, 0.01, len(cal)), index=cal)
    mi = p059.esame_miscela(gc, gc - 1e-4, m, spy_r, tassi)
    mo, po = oltre_i_contanti(m, tassi), oltre_i_contanti(gc, tassi)
    assert mi["sr_miscela"] == pytest.approx(sr(mo)) and mi["sr_parte"] == pytest.approx(sr(po))
    assert mi["sr_nuova"] == pytest.approx(sr(0.75 * mo + 0.25 * po))
    assert mi["sr_spy"] == pytest.approx(sr(oltre_i_contanti(spy_r, tassi)))
    assert mi["t_parte"] == pytest.approx(asticella.sharpe(po) * math.sqrt(len(po)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(m, gc)[0, 1]))
    assert mi["entra"] == all(mi["condizioni"]) and len(mi["condizioni"]) == 8


# --- i file della CBOE e le fermate --------------------------------------------------------------------------------------------------
def test_la_lettura_dei_file_della_cboe():
    a = p059.leggi_cboe("DATE,CNDR\n01/03/2017,10.5\n01/02/2017,10.0\n", "CNDR")
    assert a.index.tolist() == [date(2017, 1, 2), date(2017, 1, 3)] and a.tolist() == [10.0, 10.5]
    b = p059.leggi_cboe("DATE,OPEN,HIGH,LOW,CLOSE\n01/02/2017,1,3,0.5,2\n", "VIX")
    assert b.tolist() == [2.0]
    with pytest.raises(ValueError, match="intestazione"):
        p059.leggi_cboe("DATE,ALTRO\n01/02/2017,1\n", "PUT")
    with pytest.raises(ValueError, match="doppie"):
        p059.leggi_cboe("DATE,PUT\n01/02/2017,1\n01/02/2017,2\n", "PUT")


def _rete_finta(monkeypatch, tmp_path):
    f = p059.dati_finti()
    monkeypatch.setattr(p059, "RISULTATI", tmp_path / "P059_risultati.md")
    monkeypatch.setattr(p059, "dtb3", lambda: f["tassi"])
    monkeypatch.setattr(p059, "indice_cboe", lambda s: f["indici"][s])
    monkeypatch.setattr(p059, "spy", lambda dal, al: f["spy"][(f["spy"].index >= date.fromisoformat(dal))
                                                              & (f["spy"].index <= date.fromisoformat(al))])
    return f


def test_senza_fred_ci_si_ferma(tmp_path, monkeypatch):
    _rete_finta(monkeypatch, tmp_path)

    def senza_rete():
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p059, "dtb3", senza_rete)
    monkeypatch.setattr(p059, "indice_cboe", lambda s: pytest.fail("la CBOE non si interroga"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p059.main()
    monkeypatch.setattr(p059, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))    # non copre il 1993-2024
    with pytest.raises(SystemExit, match="non copre"):
        p059.main()
    assert not (tmp_path / "P059_risultati.md").exists()


def test_senza_cboe_o_yahoo_ci_si_ferma(tmp_path, monkeypatch):
    f = _rete_finta(monkeypatch, tmp_path)

    def cboe(s):
        if s == "WPUT":
            raise ConnectionError("CBOE non risponde")
        return f["indici"][s]
    monkeypatch.setattr(p059, "indice_cboe", cboe)
    monkeypatch.setattr(p059, "spy", lambda *a: pytest.fail("Yahoo non si interroga"))
    with pytest.raises(SystemExit, match="WPUT della CBOE"):
        p059.main()
    monkeypatch.setattr(p059, "indice_cboe", lambda s: f["indici"][s])

    def yahoo(*a):
        raise ConnectionError("Yahoo non risponde")
    monkeypatch.setattr(p059, "spy", yahoo)
    with pytest.raises(SystemExit, match="SPY di Yahoo"):
        p059.main()
    assert not (tmp_path / "P059_risultati.md").exists()


# --- il programma intero ---------------------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    f = _rete_finta(monkeypatch, tmp_path)
    viste = []
    vera = asticella.sharpe_corretto
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera(c, t, **k))
    p059.main()

    testo = (tmp_path / "P059_risultati.md").read_text()
    for pezzo in ("# Prova 59 — risultati", "ambiguità chiuse così", "**Esito da sola**", "Esito da sola (da leggere: non decide)",
                  "Esito della miscela", "| PUT | 2016-2024", "| WPUT |", "| BXM |", "febbraio 2018", "marzo 2020", "il 2022",
                  "La prova 52 (SVXY) sugli stessi giorni", "I giorni in avanti", "condor XSP", "2020-10-16 (buco del file)",
                  "2019-04-18 (festa)", "Costi / premio", "rendimenti grezzi", "## Esito"):
        assert pezzo in testo, pezzo
    assert "nan" not in testo.split("## L'esame da sola")[1].split("## Da leggere")[0]
    assert "| PUT | 1994-2015 (dal 2007-01-03)" in testo                   # i punti sparsi prima del 2007 restano fuori
    # le serie salvate: i rendimenti con i costi del 2016-2024, non oltre i contanti
    tassi = f["tassi"]
    sp = f["spy"]
    c = p059.calcola(f["indici"], sp[sp.index <= date(2024, 12, 31)], tassi)
    gc = c["campioni"]["ricerca"]["serie"]["costi"]
    assert gc.index.min() == date(2016, 1, 4) and gc.index.max() == date(2024, 12, 31) and max(c["cal"]) == date(2024, 12, 31)
    salvata = pd.read_csv(tmp_path / "serie" / "P059_condor.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy())
    misc = p001.carica_serie()["P025_miscela"]
    comuni = misc.index.intersection(gc.index)
    m59 = pd.read_csv(tmp_path / "serie" / "P059_miscela.csv", index_col=0)["rendimento"]
    assert np.allclose(m59.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    # l'asticella: la candidata e tutte le serie del conto oltre i contanti
    assert len(viste) == 2
    candidata, tutte = viste[0]
    assert np.allclose(candidata.to_numpy(), oltre_i_contanti(gc, tassi).to_numpy())
    assert np.allclose(tutte["P025_miscela"].to_numpy(), oltre_i_contanti(misc, tassi).to_numpy())
    assert {"P059_condor", "P059_miscela"} <= set(tutte)
    assert viste[1][0].index.min() == date(1994, 1, 3) and viste[1][0].index.max() == date(2015, 12, 31)
    av = p059.calcola_avanti(f["indici"], sp, tassi)
    assert av["partenza"] == date(2026, 9, 30) and list(av["cambi"]["paga"]) == [date(2026, 10, 16), date(2026, 11, 20)]


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p059, "RISULTATI", tmp_path / "P059_risultati.md")
    for nome in ("dtb3", "indice_cboe", "spy"):
        monkeypatch.setattr(p059, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p059.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P059_risultati.md").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


def test_la_condizione_2_la_decide_la_probabilita_di_battere_lo_spy(monkeypatch):
    """Decisione del proprietario dell'11 dicembre 2026 (`METODO.md`, sezione 1): la condizione (2) la decide la probabilità che lo
    Sharpe dell'idea sia davvero più alto di quello dello SPY, solo con i dati dell'idea (Jobson e Korkie con Memmel); lo Sharpe corretto
    per le prove, di prima e come le crypto, resta accanto («passa_prima», «passa_crypto») e non decide."""
    from stock.prove import banco
    from stock.simulatore import confronti, conto_crypto
    assert banco.come_le_crypto is conto_crypto.come_le_crypto
    cal = feriali("2015-12-31", "2024-12-31")
    tassi = pd.Series(0.0, index=feriali("2015-01-02", "2024-12-31"))
    rng = np.random.default_rng(80)
    g = pd.Series(rng.normal(8e-4, 0.005, len(cal)), index=cal)       # Sharpe alto: (1), (3) e (4) passano
    spy_r = pd.Series(rng.normal(1e-4, 0.01, len(cal)), index=cal)
    serie = {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}
    tutte_o = {f"x{i}": pd.Series(rng.normal(0, 0.01, len(cal)), index=cal) for i in range(6)}
    vero = confronti.differenza_sharpe
    e = p059.esame_da_sola(serie, spy_r, tutte_o, tassi, date(2016, 1, 1), date(2025, 1, 1))
    cs = e["contro_spy"]
    assert cs["probabilita"] == pytest.approx(1 - vero(e["go"]["costi"], e["spy_o"])["p"]) and cs["probabilita"] > 0.99
    assert e["condizioni"][1] and e["passa"]

    def finto(p_spy, p_crypto, p_prima):
        monkeypatch.setattr(confronti, "differenza_sharpe", lambda a, b: {**vero(a, b), "p": 1 - p_spy})
        def come(candidata, tutte, rho=0.5):
            cr = conto_crypto.come_le_crypto.__wrapped__(candidata, tutte, rho) if hasattr(conto_crypto.come_le_crypto, "__wrapped__") \
                else vero_cr(candidata, tutte, rho)
            cr["conti"]["20 giorni"]["probabilita"] = p_crypto
            return cr
        monkeypatch.setattr(conto_crypto, "come_le_crypto", come)
        monkeypatch.setattr(asticella, "sharpe_corretto", lambda candidata, tutte: {"sharpe_corretto": p_prima, "t_sharpe": 0.0})
        return p059.esame_da_sola(serie, spy_r, tutte_o, tassi, date(2016, 1, 1), date(2025, 1, 1))
    vero_cr = conto_crypto.come_le_crypto
    e = finto(0.85, 0.10, 0.10)                     # batte lo SPY con 0,85 sui suoi dati: passa, anche se lo sconto per le prove no
    assert e["condizioni"][1] and e["passa"] and not e["passa_crypto"] and not e["passa_prima"]
    e = finto(0.70, 0.95, 0.95)                     # al contrario: lo sconto per le prove passerebbe, ma decide la probabilità contro lo SPY
    assert not e["condizioni"][1] and not e["passa"] and e["passa_crypto"] and e["passa_prima"]
    e = finto(0.80, 0.0, 0.0)                       # la soglia 0,80 compresa
    assert e["condizioni"][1]
