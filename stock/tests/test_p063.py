"""La prova 63 (IJR comprato, IWM venduto) senza rete: gli ultimi giorni del mese, il conto fatto a mano (l'ingresso, le parti che
seguono i prezzi, il ribilanciamento a metà alla chiusura dell'ultimo giorno del mese, i tempi), i costi (scarto, slittamento, commissioni
sulle azioni come scambiate per eccesso, il prestito per giorno di calendario) e i costi doppi, i contanti al tasso, lo Sharpe dell'esame
oltre i contanti, i campioni e i loro ingressi, le fermate senza dati, e il programma intero su dati finti (niente rete, niente prezzi
veri)."""
import math
import shutil
from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest
import requests

from stock.prove import p001, p063
from stock.prove.p035 import sr
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

TASSI = pd.Series(3.6, index=[d.date() for d in pd.bdate_range("1990-01-02", "2025-01-31")])
CAL = [date(2020, 1, 31), date(2020, 2, 3), date(2020, 2, 28), date(2020, 3, 2)]     # venerdì, lunedì, venerdì, lunedì
RETT = {"IJR": dict(zip(CAL, (100.0, 110.0, 121.0, 121.0))), "IWM": dict(zip(CAL, (50.0, 55.0, 50.0, 50.0)))}
SCAMBIATE = {"IJR": dict(zip(CAL, (200.0, 220.0, 242.0, 242.0))), "IWM": dict(zip(CAL, (50.0, 55.0, 50.0, 50.0)))}


def ib(n: int, prezzo: float, volte: float = 1.0) -> float:
    """Interactive Brokers «fisso» fatto a mano: 0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore."""
    return volte * min(max(1.0, 0.005 * n), 0.01 * n * prezzo)


def conto_a_mano(cal=CAL, rett=RETT, costi=p063.COSTI, ribilancia=frozenset({CAL[2]})):
    return p063.conto(cal, rett, SCAMBIATE, contanti(cal, TASSI), costi, set(ribilancia))


# --- gli ultimi giorni del mese --------------------------------------------------------------------------------------------------------
def test_gli_ultimi_giorni_del_mese_nel_calendario_comune():
    cal = [date(2020, 1, 30), date(2020, 1, 31), date(2020, 2, 3), date(2020, 2, 27), date(2020, 3, 2), date(2020, 3, 27)]
    assert p063.ultimi_del_mese(cal) == {date(2020, 1, 31), date(2020, 2, 27)}       # il 28 febbraio manca: vale l'ultimo comune
    assert date(2020, 3, 31) in p063.ultimi_del_mese(cal + [date(2020, 3, 31)])      # l'ultimo dei dati, senza feriali dopo nel mese
    assert p063.ultimi_del_mese([date(2024, 12, 30), date(2024, 12, 31)]) == {date(2024, 12, 31)}
    assert p063.ultimi_del_mese([]) == set()


# --- il conto fatto a mano --------------------------------------------------------------------------------------------------------------
def test_il_conto_fatto_a_mano_ingresso_prezzi_ribilanciamento_e_tempi():
    o = conto_a_mano()
    r, pos, reg = o["rendimenti"], o["posizioni"], o["registro"]
    assert list(r.index) == CAL[1:]
    # l'ingresso alla chiusura del 31 gennaio: 50'000 per parte; le azioni dalla chiusura come scambiata (IJR 200, non 100)
    spesa0 = ib(250, 200.0) + ib(1000, 50.0) + 2 * 50_000 * 3e-4
    assert spesa0 == pytest.approx(1.25 + 5.0 + 30.0)
    c0 = 100_000 - spesa0
    assert pos.loc[CAL[0]].tolist() == pytest.approx([50_000, 50_000, c0, c0])
    # 3 febbraio (3 giorni di calendario): le parti seguono i prezzi, i contanti rendono il tasso, il prestito sul venduto di ieri
    c1 = c0 * (1 + 0.036 / 360 * 3) - 50_000 * 0.005 / 360 * 3
    v1 = c1 + 55_000 - 55_000
    assert r[CAL[1]] == pytest.approx(v1 / 100_000 - 1)                 # il costo d'ingresso sta nel rendimento del primo giorno
    # 28 febbraio, ultimo giorno del mese: il rendimento con le parti di prima, poi alla chiusura le parti tornano a metà
    c2 = c1 * (1 + 0.036 / 360 * 25) - 55_000 * 0.005 / 360 * 25
    v = c2 + 60_500 - 50_000
    meta = v / 2
    dl, dc = abs(meta - 60_500), abs(meta - 50_000)
    spesa2 = ib(math.ceil(dl / 242.0), 242.0) + ib(math.ceil(dc / 50.0), 50.0) + (dl + dc) * 3e-4
    v2 = v - spesa2
    assert r[CAL[2]] == pytest.approx(v2 / v1 - 1)
    assert pos.loc[CAL[2], "lungo"] == pytest.approx(meta) and pos.loc[CAL[2], "corto"] == pytest.approx(meta)
    assert pos.loc[CAL[1], "lungo"] == pytest.approx(55_000)              # fra due ribilanciamenti niente si riporta a metà
    # 2 marzo: prezzi fermi, il conto cambia solo per i contanti e il prestito sulle parti nuove
    c3 = (v2 - meta + meta) * (1 + 0.036 / 360 * 3) - meta * 0.005 / 360 * 3
    assert r[CAL[3]] == pytest.approx(c3 / v2 - 1)
    assert reg["giri"] == [pytest.approx((dl + dc) / v)]                  # un ribilanciamento (l'ingresso non conta)
    assert reg["commissioni"] == pytest.approx(1.25 + 5.0 + ib(math.ceil(dl / 242.0), 242.0) + ib(math.ceil(dc / 50.0), 50.0))


def test_senza_l_ultimo_giorno_del_mese_le_parti_seguono_i_prezzi():
    o = conto_a_mano(ribilancia=frozenset())
    assert o["posizioni"].loc[CAL[3], "lungo"] == pytest.approx(60_500) and o["posizioni"].loc[CAL[3], "corto"] == pytest.approx(50_000)
    assert o["registro"]["giri"] == []


def test_i_costi_doppi_sono_il_doppio_e_senza_costi_niente():
    v = {nome: 100_000 * (1 + conto_a_mano(costi=c)["rendimenti"][CAL[1]]) for nome, c in p063.VARIANTI}
    assert v["senza costi"] == pytest.approx(100_000 * (1 + 0.036 / 360 * 3))     # niente costi, niente prestito: solo i contanti
    assert v["senza costi"] - v["costi doppi"] == pytest.approx(2 * (v["senza costi"] - v["costi"]))
    assert p063.COSTI.mezzo_scarto == pytest.approx(1e-4) and p063.COSTI.slittamento == pytest.approx(2e-4)
    assert p063.COSTI.prestito_annuo == 0.005 and p063.COSTI.raddoppiati().prestito_annuo == 0.01


def test_le_commissioni_per_eccesso_pagano_anche_un_ritocco_piccolo():
    rett = {"IJR": dict(zip(CAL, (100.0, 100.0, 100.0005, 100.0005))), "IWM": dict(zip(CAL, (50.0,) * 4))}
    zero = pd.Series(0.0, index=CAL[1:])                                               # contanti a zero: il ritocco resta piccolo
    o = p063.conto(CAL, rett, SCAMBIATE, zero, Costi(**p001.IB_FISSO), {CAL[2]})      # solo le commissioni
    assert 0 < o["registro"]["giri"][0] < 1e-4                                         # il ritocco è di pochi dollari
    # una azione per parte (per eccesso: con l'arrotondamento per difetto sarebbero zero azioni e zero commissioni): il minimo di un
    # dollaro, al massimo l'1% del valore (per l'IWM a 50 dollari, 50 centesimi)
    assert o["registro"]["commissioni"] == pytest.approx(ib(250, 200.0) + ib(1000, 50.0) + ib(1, 242.0) + ib(1, 50.0))
    assert ib(1, 242.0) == 1.0 and ib(1, 50.0) == 0.5


# --- i contanti al tasso e lo Sharpe oltre i contanti -----------------------------------------------------------------------------------
def test_con_i_prezzi_fermi_senza_costi_il_conto_rende_i_contanti():
    cal = [d.date() for d in pd.bdate_range("2020-01-31", "2020-06-30")]
    fermi = {s: dict.fromkeys(cal, 50.0) for s in ("IJR", "IWM")}
    cassa = contanti(cal, TASSI)
    o = p063.conto(cal, fermi, fermi, cassa, Costi(), p063.ultimi_del_mese(cal))
    assert np.allclose(o["rendimenti"].to_numpy(), cassa.reindex(cal[1:]).to_numpy())   # vendere l'IWM paga l'IJR: tutto in contanti
    assert np.allclose(oltre_i_contanti(o["rendimenti"], TASSI).iloc[1:].to_numpy(), 0.0)
    c = p063.conto(cal, fermi, fermi, cassa, p063.COSTI, p063.ultimi_del_mese(cal))
    assert (c["rendimenti"].iloc[1:] < cassa.reindex(cal[2:])).all()                    # il prestito si paga ogni giorno


def test_lo_sharpe_dell_esame_si_conta_oltre_i_contanti():
    rng = np.random.default_rng(63)
    camp = {}
    for nome, (dal, al) in p063.CAMPIONI.items():
        cal = [d.date() for d in pd.bdate_range(dal - timedelta(days=5), al)]
        cassa = contanti(cal, TASSI)
        rumore = rng.normal(0, 1e-5, len(cassa))
        g = cassa + (rumore - rumore.mean())                           # i soli contanti, con un rumore piccolo e a media zero
        g = g[g.index >= dal]
        spy_r = g * 0 + cassa.mean() + 0.0008 + rng.normal(0, 0.01, len(g))
        camp[nome] = {"g": {"costi": g, "costi doppi": g - 1e-6, "senza costi": g + 1e-6}, "spy": spy_r}
    g = camp["ricerca"]["g"]["costi"]
    miscela = pd.Series(rng.normal(3e-4, 0.005, len(g)), index=g.index)
    miscela = miscela[miscela.index >= date(2016, 11, 1)]
    tutte = {"P025_miscela": miscela, "X": pd.Series(rng.normal(0, 0.01, len(g)), index=g.index), p063.SERIE: g}
    c = {"campioni": camp}
    tutte_o = p063.esami(c, tutte, TASSI)
    e, mi = camp["ricerca"]["e"], c["mi"]
    assert sr(g) > 10 > sr(camp["ricerca"]["spy"])                     # sui rendimenti grezzi i contanti passerebbero
    assert not e["condizioni"][0] and not e["passa"]                   # oltre i contanti no
    assert e["go"]["costi"].equals(oltre_i_contanti(g, TASSI)) and e["spy_o"].equals(oltre_i_contanti(camp["ricerca"]["spy"], TASSI))
    assert set(tutte_o) == set(tutte) and all(tutte_o[k].equals(oltre_i_contanti(tutte[k].dropna(), TASSI)) for k in tutte)
    o = oltre_i_contanti(g, TASSI)
    assert e["ast"]["t_sharpe"] == pytest.approx(asticella.sharpe(o) * math.sqrt(len(o)))
    assert e["q"] and len(camp["studio"]["e"]["q"]) == 58                # i trimestri dal luglio 2001 all'ottobre 2015
    assert mi["sr_miscela"] == pytest.approx(sr(oltre_i_contanti(miscela, TASSI)))
    assert mi["corr"] == pytest.approx(float(np.corrcoef(miscela, g.loc[miscela.index])[0, 1])) and mi["entra"] == all(mi["condizioni"])


# --- i campioni sui dati finti -----------------------------------------------------------------------------------------------------------
def test_i_campioni_i_loro_ingressi_e_i_ribilanciamenti():
    finti = p063.fondi_finti()
    dati, tolti = p063.carica_fondi(finti.__getitem__)
    c = p063.calcola_con(dati, tolti, TASSI)
    ric, stu, p = c["campioni"]["ricerca"], c["campioni"]["studio"], c["dati"]
    assert tolti == {"IJR": 1, "IWM": 0, "SPY": 0}
    assert p["solo"] == {"IJR": [p063.SOLO_IJR_FINTO], "IWM": [p063.SENZA_PREZZO_FINTO]}
    assert p063.SOLO_IJR_FINTO not in p["cal"] and p063.SENZA_PREZZO_FINTO not in p["cal"]
    for camp, ingresso, primo, ultimo, mesi in ((ric, date(2015, 12, 31), date(2016, 1, 4), date(2024, 12, 31), 108),
                                                (stu, date(2000, 6, 30), date(2000, 7, 3), date(2015, 12, 31), 186)):
        gc = camp["g"]["costi"]
        assert camp["ingresso"] == ingresso and gc.index.min() == primo and gc.index.max() == ultimo
        assert len(camp["ribilancia"]) == mesi and camp["ribilancia"][-1] == ultimo           # anche l'ultimo giorno si ribilancia
        assert len({(d.year, d.month) for d in camp["ribilancia"]}) == mesi
        pos = camp["posizioni"]["costi"]
        assert np.allclose(pos.loc[camp["ribilancia"], "lungo"], pos.loc[camp["ribilancia"], "corto"])
        assert not np.allclose(pos["lungo"].iloc[5:15], pos["corto"].iloc[5:15])             # fra due ribilanciamenti le parti si muovono
        r1 = {k: x.iloc[0] for k, x in camp["g"].items()}
        assert r1["senza costi"] - r1["costi"] > 3e-4 and r1["senza costi"] - r1["costi doppi"] > 6e-4    # il costo d'ingresso
        assert camp["spy"].index.equals(gc.index)
    # i rendimenti dalla chiusura rettificata: il frazionamento finto dell'IJR (la chiusura come scambiata dimezza) non si vede
    gs = stu["g"]["senza costi"]
    assert abs(ric["g"]["senza costi"].loc[p063.FRAZIONAMENTO_FINTO]) < 0.2
    assert gs.index.min() == date(2000, 7, 3)


def test_senza_la_chiusura_d_ingresso_nel_mese_prima_ci_si_ferma():
    cal = [date(2015, 11, 30), date(2016, 1, 4), date(2016, 1, 5)]
    p = {"cal": cal, "fine_mese": p063.ultimi_del_mese(cal)}
    with pytest.raises(SystemExit, match="manca la chiusura d'ingresso"):
        p063.campione(p, TASSI, *p063.RICERCA)


# --- le fermate ------------------------------------------------------------------------------------------------------------------------
def test_fondo_yahoo_chiede_i_frazionamenti_e_tiene_le_due_chiusure(monkeypatch):
    from stock.dati import yahoo
    viste = []
    idx = pd.DatetimeIndex(["2000-06-01", "2000-06-02"]).tz_localize("America/New_York")

    def finto(simbolo, dal, al, frazionamenti=False):
        viste.append((simbolo, dal, al, frazionamenti))
        return pd.DataFrame({"open": [1.0, 2.0], "close": [10.0, 11.0], "rettificata": [5.0, None]}, index=idx)
    monkeypatch.setattr(yahoo, "prezzi", finto)
    x = p063.fondo_yahoo("IJR")
    assert viste == [("IJR", "2000-06-01", "2024-12-31", True)]
    assert list(x.index) == [date(2000, 6, 1), date(2000, 6, 2)] and x["scambiata"].tolist() == [10.0, 11.0]
    assert x["rettificata"].iloc[0] == 5.0 and np.isnan(x["rettificata"].iloc[1])


def test_senza_fred_o_yahoo_o_con_dati_monchi_ci_si_ferma(tmp_path, monkeypatch):
    monkeypatch.setattr(p063, "RISULTATI", tmp_path / "P063_risultati.md")
    monkeypatch.setattr(p001, "QUI", tmp_path)

    def rotta(chi):
        def f(*a, **k):
            raise ConnectionError(f"{chi} non risponde")
        return f
    monkeypatch.setattr(p063, "dtb3", rotta("FRED"))
    monkeypatch.setattr(p063, "fondo_yahoo", lambda *a: pytest.fail("prima di Yahoo ci si ferma"))
    with pytest.raises(SystemExit, match="DTB3 di FRED.*ConnectionError: FRED non risponde"):
        p063.main()
    monkeypatch.setattr(p063, "dtb3", lambda: pd.Series([2.0], index=[date(2016, 6, 1)]))          # non copre il 2000-2024
    with pytest.raises(SystemExit, match="DTB3 di FRED.*non copre"):
        p063.main()
    monkeypatch.setattr(p063, "dtb3", lambda: TASSI)
    finti = p063.fondi_finti()

    def con(simbolo, cambia):
        return lambda s: cambia(finti[s].copy()) if s == simbolo else finti[s]
    monkeypatch.setattr(p063, "fondo_yahoo", rotta("Yahoo"))
    with pytest.raises(SystemExit, match="IJR di Yahoo.*Yahoo non risponde"):
        p063.main()
    casi = [("IWM", lambda x: x[x.index >= date(2000, 7, 3)], "IWM di Yahoo.*non copre"),          # il giugno 2000 manca
            ("SPY", lambda x: x[x.index <= date(2020, 1, 1)], "SPY di Yahoo.*non copre"),
            ("IJR", lambda x: x.assign(scambiata=x["scambiata"].where(x.index != date(2010, 6, 1), 0.0)), "IJR di Yahoo.*non positivi"),
            ("IWM", lambda x: pd.concat([x, x.iloc[[100]]]), "IWM di Yahoo.*giorni doppi"),
            ("IWM", lambda x: x[(x.index < date(2012, 3, 1)) | (x.index > date(2012, 3, 20))], "buchi di più di 10 giorni")]
    for simbolo, cambia, messaggio in casi:
        monkeypatch.setattr(p063, "fondo_yahoo", con(simbolo, cambia))
        with pytest.raises(SystemExit, match=messaggio):
            p063.main()
    assert not (tmp_path / "P063_risultati.md").exists() and not (tmp_path / "serie").exists()
    tassi, fonte = p063.tassi_dei_buoni(finta=True)                                                 # la prova locale: niente FRED
    assert (tassi == 2.0).all() and "finto" in fonte


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P063_*.csv"):                  # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)                         # carica_serie e salva_serie: nella cartella finta
    monkeypatch.setattr(p063, "RISULTATI", tmp_path / "P063_risultati.md")
    finti = p063.fondi_finti()
    monkeypatch.setattr(p063, "fondo_yahoo", finti.__getitem__)
    monkeypatch.setattr(p063, "dtb3", lambda: TASSI)
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p063.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p063, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p063.main()

    c = tenuto["c"]
    gc = c["campioni"]["ricerca"]["g"]["costi"]
    misc = p001.carica_serie()["P025_miscela"]
    salvata = pd.read_csv(tmp_path / "serie" / f"{p063.SERIE}.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and len(salvata) == len(gc)          # con i costi e i contanti al tasso
    comuni = misc.index.intersection(gc.index)
    m = pd.read_csv(tmp_path / "serie" / f"{p063.SERIE_MISCELA}.csv", index_col=0)["rendimento"]
    assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    # l'asticella: 2 esami (2016-2024 e luglio 2000-2015), sempre lo stesso conto: le serie di prima più le 2 della prova
    assert len(viste) == 2
    for cand, tutte in viste:
        assert set(tutte) == prima | {p063.SERIE, p063.SERIE_MISCELA}
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(gc, TASSI).to_numpy())
    assert np.allclose(viste[0][1]["P025_miscela"].to_numpy(), oltre_i_contanti(misc, TASSI).to_numpy())
    testo = (tmp_path / "P063_risultati.md").read_text()
    for pezzo in ("# Prova 63 — risultati", "ambiguità chiuse così", "## I dati", "**Esito da sola**", "Esito della miscela",
                  "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza", "Senza il mese migliore",
                  "Correlazione con lo SPY", "Anno per anno", "**2020-2021**", "**2022**", "luglio 2000-2015", "## Esito",
                  "Nel conto: 2 prove", "I costi pagati", "solo nel file IJR: 1 (2010-03-15)"):
        assert pezzo in testo, pezzo
    esame = testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p063, "RISULTATI", tmp_path / "P063_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for nome in ("dtb3", "fondo_yahoo", "salva_serie"):
        monkeypatch.setattr(p063, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete e niente file"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p063.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P063_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
