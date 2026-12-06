"""La prova 67b (la prova 67 con lo SPY e PCEF venduti nelle quote della regressione) senza rete: il rendimento e il paniere, la regressione
fatta a mano (l'intercetta, i coefficienti sotto zero a zero, almeno 200 giorni, la matrice senza rango pieno), le 252 sedute che finiscono a
T−1 e nessuno sguardo nel futuro, il conto con b_SPY = 0 e b_PCEF = 1 uguale a quello della prova 67, il conto fatto a mano con le due
vendite (prestiti, commissioni dello SPY dalla chiusura come scambiata, chiusura finale), i costi dello SPY nelle tre versioni, le fermate
con il nome della 67b e il programma intero su dati finti (niente rete, niente prezzi veri)."""
import math
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from stock.prove import p001, p067, p067b
from stock.prove.p054 import contanti
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella
from stock.simulatore.costi import Costi

PB = 1e-4
TASSI = pd.Series(3.6, index=[d.date() for d in pd.bdate_range("1990-01-02", "2025-01-31")])
IB = {"per_azione": 0.005, "minima": 1.0, "massima_percentuale": 0.01}


def ib(n: int, prezzo: float) -> float:
    """Interactive Brokers «fisso» fatto a mano: 0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore."""
    return min(max(1.0, 0.005 * n), 0.01 * n * prezzo)


@pytest.fixture(scope="module")
def calcolo():
    """La prova 67b intera sui dati finti della prova 67 (una volta per tutti i test)."""
    return p067b.calcola_con(p067.fonti_finte(), TASSI)


# --- il rendimento, il paniere e la regressione --------------------------------------------------------------------------------------------
def test_il_rendimento_e_il_paniere():
    nan = float("nan")
    R = pd.DataFrame({"A": [10.0, 11.0, nan, 12.0, 12.0], "B": [20.0, 20.0, 21.0, nan, 22.0]})
    r = p067b.rendimenti(R)
    assert np.allclose(r["A"].to_numpy(), [nan, 0.1, nan, nan, 0.0], equal_nan=True)     # niente rendimento sopra un giorno senza riga
    assert np.allclose(r["B"].to_numpy(), [nan, 0.0, 0.05, nan, nan], equal_nan=True)
    assert np.allclose(p067b.paniere(r.to_numpy()), [nan, 0.05, 0.05, nan, 0.0], equal_nan=True)   # la media di quelli che ci sono
    assert np.isnan(p067b.paniere(np.empty((3, 0)))).all()                                # nessun fondo: nessun giorno


def test_la_regressione_fatta_a_mano():
    rng = np.random.default_rng(5)
    n = 252
    xs, xp = rng.normal(0, 0.01, n), rng.normal(0, 0.01, n)
    r = p067b.coefficienti(0.0002 + 0.3 * xs + 0.8 * xp, xs, xp)
    assert (r["b_spy"], r["b_pcef"], r["grezzi"][0], r["r2"]) == pytest.approx((0.3, 0.8, 0.0002, 1.0))
    assert r["giorni"] == 252 and not r["mancata"] and not r["zero_spy"] and not r["zero_pcef"]
    y = 0.0002 + 0.3 * xs + 0.8 * xp + rng.normal(0, 0.005, n)                         # con il rumore: le equazioni normali a mano
    X = np.column_stack([np.ones(n), xs, xp])
    assert p067b.coefficienti(y, xs, xp)["grezzi"] == pytest.approx(tuple(np.linalg.solve(X.T @ X, X.T @ y)))
    r = p067b.coefficienti(-0.5 * xs + 0.9 * xp, xs, xp)                               # sotto zero vale zero, l'altro non si rifà
    assert r["b_spy"] == 0.0 and r["zero_spy"] and r["grezzi"][1] == pytest.approx(-0.5) and r["b_pcef"] == pytest.approx(0.9)
    r = p067b.coefficienti(0.4 * xs - 0.2 * xp, xs, xp)
    assert r["b_pcef"] == 0.0 and r["zero_pcef"] and not r["zero_spy"] and r["b_spy"] == pytest.approx(0.4)
    r = p067b.coefficienti(-0.4 * xs - 0.2 * xp, xs, xp)
    assert (r["b_spy"], r["b_pcef"], r["zero_spy"], r["zero_pcef"], r["mancata"]) == (0.0, 0.0, True, True, False)


def test_almeno_200_giorni_con_tutti_e_tre_e_la_regressione_che_non_si_puo_fare():
    rng = np.random.default_rng(6)
    xs, xp = rng.normal(0, 0.01, 252), rng.normal(0, 0.01, 252)
    y = 0.5 * xs + 0.5 * xp
    y[:20], xs[20:40], xp[40:52] = np.nan, np.nan, np.nan                             # 200 giorni con tutti e tre: basta
    r = p067b.coefficienti(y, xs, xp)
    assert r["giorni"] == 200 and not r["mancata"] and r["b_spy"] == pytest.approx(0.5)
    xp[52] = np.nan                                                                   # 199: la copertura della prova 67
    r = p067b.coefficienti(y, xs, xp)
    assert r["giorni"] == 199 and r["mancata"] and (r["b_spy"], r["b_pcef"]) == (0.0, 1.0) and r["grezzi"] is None
    assert not r["zero_spy"] and not r["zero_pcef"]
    xs, y = rng.normal(0, 0.01, 252), rng.normal(0, 0.01, 252)
    r = p067b.coefficienti(y, xs, 2 * xs)                                             # SPY e PCEF uguali a meno di un fattore: rango 2
    assert r["mancata"] and (r["b_spy"], r["b_pcef"]) == (0.0, 1.0)
    assert (p067b.MINIMO_GIORNI, p067b.FINESTRA, p067b.SENZA_REGRESSIONE) == (200, 252, {"SPY": 0.0, "PCEF": 1.0})


def test_le_252_sedute_che_finiscono_a_t_meno_1_e_nessuno_sguardo_nel_futuro(calcolo):
    b = calcolo["base"]
    d, dec, cop = b["dati"], b["dec"], calcolo["cop"]
    cal = d["cal"]
    R, spy, pcef = d["R"], d["spy"], d["pcef"]["rettificata"].reindex(cal)
    T = sorted(dec)[40]
    k = cal.index(T)
    # fatta a mano: i rendimenti delle righe da k−252 a k−1 (il primo usa la chiusura della riga k−253)
    rf = R.iloc[k - 253:k].pct_change(fill_method=None).iloc[1:]
    y = rf[dec[T]["scelti"]].mean(axis=1, skipna=True)
    xs, xp = spy.iloc[k - 253:k].pct_change(fill_method=None).iloc[1:], pcef.iloc[k - 253:k].pct_change(fill_method=None).iloc[1:]
    assert y.index[-1] == cal[k - 1] and len(y) == 252
    ok = (y.notna() & xs.notna() & xp.notna()).to_numpy()
    X = np.column_stack([np.ones(ok.sum()), xs.to_numpy()[ok], xp.to_numpy()[ok]])
    atteso = np.linalg.lstsq(X, y.to_numpy()[ok], rcond=None)[0]
    assert cop[T]["grezzi"] == pytest.approx(tuple(atteso)) and cop[T]["giorni"] == ok.sum()
    assert cop[T]["b_spy"] == pytest.approx(max(atteso[1], 0.0)) and cop[T]["b_pcef"] == pytest.approx(max(atteso[2], 0.0))
    # da T in poi tutto cambia: i coefficienti di T no; cambiare T−1 li cambia
    rng = np.random.default_rng(1)
    R2, spy2, pcef2 = R.copy(), spy.copy(), pcef.copy()
    R2.iloc[k:] = R2.iloc[k:] * rng.uniform(0.2, 5.0, R2.iloc[k:].shape)
    spy2.iloc[k:] = spy2.iloc[k:] * rng.uniform(0.2, 5.0, len(spy2) - k)
    pcef2.iloc[k:] = pcef2.iloc[k:] * rng.uniform(0.2, 5.0, len(pcef2) - k)
    assert p067b.coperture(cal, {T: dec[T]}, R2, spy2, pcef2)[T] == cop[T]
    spy2.iloc[k - 1] *= 1.05
    assert p067b.coperture(cal, {T: dec[T]}, R2, spy2, pcef2)[T]["grezzi"] != cop[T]["grezzi"]


def test_le_coperture_sui_dati_finti(calcolo):
    cop, dec = calcolo["cop"], calcolo["base"]["dec"]
    assert sorted(cop) == sorted(dec) and len(cop) == 107
    assert not any(x["mancata"] for x in cop.values())                                # dal 2015 i 252 giorni ci sono sempre
    assert all(x["b_spy"] >= 0 and x["b_pcef"] >= 0 and x["giorni"] >= 200 for x in cop.values())
    assert calcolo["quote"] == {T: {"SPY": x["b_spy"], "PCEF": x["b_pcef"]} for T, x in cop.items()}
    rib = calcolo["out"]["costi"]["registro"]["ribilanciamenti"]
    assert [(r["b_spy"], r["b_pcef"]) for r in rib[:-1]] == [(cop[T]["b_spy"], cop[T]["b_pcef"]) for T in sorted(cop)]
    assert rib[-1]["giorno"] == date(2024, 12, 31) and (rib[-1]["b_spy"], rib[-1]["b_pcef"]) == (0.0, 0.0)


def test_senza_la_storia_la_copertura_della_prova_67():
    cal = [d.date() for d in pd.bdate_range("2020-01-01", periods=240)]
    rng = np.random.default_rng(3)
    R = pd.DataFrame({s: 10 * np.exp(np.cumsum(rng.normal(0, 0.01, 240))) for s in ("AAA", "BBB")}, index=cal)
    spy = pd.Series(300 * np.exp(np.cumsum(rng.normal(0, 0.01, 240))), index=cal)
    pcef = pd.Series(20 * np.exp(np.cumsum(rng.normal(0, 0.01, 240))), index=cal)
    dec = {cal[150]: {"scelti": ["AAA", "BBB"]}, cal[230]: {"scelti": ["AAA"]}, cal[235]: {"scelti": []}}
    cop = p067b.coperture(cal, dec, R, spy, pcef)
    assert cop[cal[150]]["mancata"] and cop[cal[150]]["giorni"] == 149                # 150 righe prima di T, il primo senza rendimento
    assert (cop[cal[150]]["b_spy"], cop[cal[150]]["b_pcef"]) == (0.0, 1.0)
    assert not cop[cal[230]]["mancata"] and cop[cal[230]]["giorni"] == 229
    assert cop[cal[235]]["mancata"] and cop[cal[235]]["giorni"] == 0                  # nessun fondo scelto: nessun giorno


# --- il conto ---------------------------------------------------------------------------------------------------------------------------------
def test_con_b_spy_0_e_b_pcef_1_il_conto_e_quello_della_prova_67(calcolo):
    b = calcolo["base"]
    quote = {T: {"SPY": 0.0, "PCEF": 1.0} for T in calcolo["scelte"]}
    for k in ("costi", "costi doppi", "senza costi"):
        o = p067b.conto(b["giorni"], calcolo["px"], calcolo["scelte"], quote, *calcolo["varianti"][k], b["cassa"])
        atteso, reg67, reg = b["out"][k]["rendimenti"], b["out"][k]["registro"], o["registro"]
        assert list(o["rendimenti"].index) == list(atteso.index)
        assert np.allclose(o["rendimenti"].to_numpy(), atteso.to_numpy(), rtol=0, atol=1e-13), k
        for x in ("commissioni", "scarto", "prestito", "interessi"):
            assert reg[x] == pytest.approx(reg67[x], rel=1e-12), (k, x)
        assert reg["scambiato"]["SPY"] == 0 and reg["parti"]["SPY"] == {"commissioni": 0.0, "scarto": 0.0, "prestito": 0.0}
        assert reg["scambiato"]["fondi"] == pytest.approx(reg67["scambiato_fondi"]) and reg["scambiato"]["PCEF"] == pytest.approx(
            reg67["scambiato_pcef"])
    # gli stessi fondi comprati della prova 67: il lato comprato prima dei costi è lo stesso con la copertura nuova
    lungo, lungo67 = calcolo["out"]["senza costi"]["registro"]["lungo"], b["out"]["senza costi"]["registro"]["lungo"]
    assert list(lungo) == list(lungo67) and np.allclose(list(lungo.values()), list(lungo67.values()), rtol=0, atol=1e-12)


CAL = [date(2020, 1, 31), date(2020, 2, 3), date(2020, 2, 28), date(2020, 3, 2)]       # venerdì, lunedì, venerdì, lunedì
COSTI_A = Costi(mezzo_scarto=10 * PB, slittamento=2 * PB, **IB)
COSTI_P = Costi(mezzo_scarto=3 * PB, slittamento=2 * PB, prestito_annuo=0.01, **IB)
COSTI_S = Costi(mezzo_scarto=1 * PB, slittamento=2 * PB, prestito_annuo=0.005, **IB)


def test_il_conto_fatto_a_mano_con_le_due_vendite():
    rett = {"A": [10.0, 11.0, 12.1, 12.1], "PCEF": [50.0, 55.0, 50.0, 50.0], "SPY": [300.0, 297.0, 330.0, 330.0]}
    scamb = {"A": [10.0, 11.0, 12.1, 12.1], "PCEF": [50.0, 55.0, 50.0, 50.0], "SPY": [320.0, 320.0, 352.0, 352.0]}
    px = p067.Prezzi(CAL, pd.DataFrame(rett, index=CAL), pd.DataFrame(scamb, index=CAL))
    quote = {CAL[0]: {"SPY": 0.4, "PCEF": 0.7}, CAL[2]: {"SPY": 0.0, "PCEF": 0.5}}
    o = p067b.conto(CAL, px, {CAL[0]: ["A"], CAL[2]: ["A"]}, quote, {"A": COSTI_A}, {"PCEF": COSTI_P, "SPY": COSTI_S},
                    contanti(CAL, TASSI))
    r, reg = o["rendimenti"], o["registro"]
    # l'ingresso: A per metà conto, PCEF venduto per 0,7 × 50'000, lo SPY per 0,4 × 50'000 (le azioni dalla scambiata: 62,5 → 63 a 320)
    spesa0 = (ib(5000, 10.0) + 50_000 * 12 * PB) + (ib(700, 50.0) + 35_000 * 5 * PB) + (ib(63, 320.0) + 20_000 * 3 * PB)
    assert spesa0 == pytest.approx((25 + 60) + (3.5 + 17.5) + (1 + 6))
    c0 = 100_000 - 50_000 + 35_000 + 20_000 - spesa0
    # 3 febbraio (3 giorni): i contanti al tasso, i due prestiti sul venduto di ieri, le vendite seguono la rettificata
    c1 = c0 * (1 + 0.036 / 360 * 3) - 35_000 * 0.01 / 360 * 3 - 20_000 * 0.005 / 360 * 3
    v1 = c1 + 55_000 - 38_500 - 19_800
    assert r[CAL[1]] == pytest.approx(v1 / 100_000 - 1)
    # 28 febbraio, decisione: A a metà conto, PCEF a 0,5 della metà, lo SPY ricomprato tutto (b_SPY = 0)
    c2 = c1 * (1 + 0.036 / 360 * 25) - 38_500 * 0.01 / 360 * 25 - 19_800 * 0.005 / 360 * 25
    v = c2 + 60_500 - 35_000 - 22_000
    meta = v / 2
    da, dp = meta - 60_500, 0.5 * meta - 35_000
    spesa2 = (ib(math.ceil(abs(da) / 12.1), 12.1) + abs(da) * 12 * PB + ib(math.ceil(abs(dp) / 50.0), 50.0) + abs(dp) * 5 * PB
              + ib(math.ceil(22_000 / 352.0), 352.0) + 22_000 * 3 * PB)
    v2 = v - spesa2
    assert r[CAL[2]] == pytest.approx(v2 / v1 - 1)
    # 2 marzo, l'ultimo giorno: prezzi fermi, si chiude tutto pagando i costi (lo SPY è già a zero: niente)
    c3 = (v2 - meta + 0.5 * meta) * (1 + 0.036 / 360 * 3) - 0.5 * meta * 0.01 / 360 * 3
    spesa3 = ib(math.ceil(meta / 12.1), 12.1) + meta * 12 * PB + ib(math.ceil(0.5 * meta / 50.0), 50.0) + 0.5 * meta * 5 * PB
    assert r[CAL[3]] == pytest.approx((c3 + meta - 0.5 * meta - spesa3) / v2 - 1)
    assert reg["parti"]["SPY"]["prestito"] == pytest.approx(20_000 * 0.005 / 360 * 3 + 19_800 * 0.005 / 360 * 25)
    assert reg["parti"]["SPY"]["commissioni"] == pytest.approx(ib(63, 320.0) + ib(63, 352.0))
    assert reg["parti"]["SPY"]["scarto"] == pytest.approx(42_000 * 3 * PB) and reg["scambiato"]["SPY"] == pytest.approx(42_000)
    assert reg["prestito"] == pytest.approx(sum(reg["parti"][s]["prestito"] for s in ("fondi", "PCEF", "SPY")))
    assert reg["commissioni"] == pytest.approx(sum(reg["parti"][s]["commissioni"] for s in ("fondi", "PCEF", "SPY")))
    rib = reg["ribilanciamenti"]
    assert [(x["b_spy"], x["b_pcef"]) for x in rib] == [(0.4, 0.7), (0.0, 0.5), (0.0, 0.0)]
    assert rib[0]["spy"] == pytest.approx(20_000) and rib[1]["spy"] == pytest.approx(22_000) and rib[2]["spy"] == 0.0
    # una decisione senza fondi scelti: niente vendite, anche con le quote
    o = p067b.conto(CAL, px, {CAL[0]: []}, {CAL[0]: {"SPY": 0.4, "PCEF": 0.7}}, {}, {"PCEF": COSTI_P, "SPY": COSTI_S},
                    contanti(CAL, TASSI))
    assert o["registro"]["scambiato"] == {"fondi": 0.0, "PCEF": 0.0, "SPY": 0.0}


def test_i_costi_dello_spy_e_le_tre_versioni():
    v = p067b.costi_varianti(["AAA"], {"AAA": 7 * PB, "PCEF": 4 * PB, "BBB": 9 * PB})
    cf, cc = v["costi"]
    assert set(cf) == {"AAA"} and cf["AAA"] == Costi(mezzo_scarto=7 * PB, slittamento=2 * PB, **IB)
    assert cc["PCEF"] == Costi(mezzo_scarto=4 * PB, slittamento=2 * PB, prestito_annuo=0.01, **IB)          # come la prova 67
    assert cc["SPY"] == Costi(mezzo_scarto=1 * PB, slittamento=2 * PB, prestito_annuo=0.005, **IB)          # le regole della 67b
    df, dc = v["costi doppi"]
    assert (dc["SPY"].mezzo_scarto, dc["SPY"].slittamento, dc["SPY"].prestito_annuo, dc["SPY"].minima) == pytest.approx(
        (2 * PB, 4 * PB, 0.01, 2.0))
    assert dc["PCEF"].prestito_annuo == pytest.approx(0.02) and df["AAA"].mezzo_scarto == pytest.approx(14 * PB)
    zf, zc = v["senza costi"]
    assert zf == {"AAA": Costi()} and zc == {"PCEF": Costi(), "SPY": Costi()}


# --- le fermate e il programma intero ---------------------------------------------------------------------------------------------------
def test_le_fermate_hanno_il_nome_della_67b(tmp_path, monkeypatch):
    monkeypatch.setattr(p067b, "RISULTATI", tmp_path / "P067b_risultati.md")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p067, "_INIZIO", [])

    def rotta(*a, **k):
        raise ConnectionError("FRED non risponde")
    monkeypatch.setattr(p067, "dtb3", rotta)
    monkeypatch.setattr(p067, "fonti_vere", lambda: pytest.fail("prima del Nasdaq ci si ferma"))
    with pytest.raises(SystemExit, match="^prova 67b fermata: il tasso dei buoni del Tesoro.*FRED non risponde"):
        p067b.main()
    assert not (tmp_path / "P067b_risultati.md").exists() and not (tmp_path / "serie").exists()


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    for f in (tmp_path / "serie").glob("P067b_*.csv"):                 # come prima del primo lancio
        f.unlink()
    prima = {f.stem for f in (tmp_path / "serie").glob("*.csv")}
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p067b, "RISULTATI", tmp_path / "P067b_risultati.md")
    monkeypatch.setattr(p067, "fonti_vere", p067.fonti_finte)
    monkeypatch.setattr(p067, "dtb3", lambda: TASSI)
    monkeypatch.setattr(p067, "_INIZIO", [])
    # la serie della 67 salvata con gli stessi dati (finti): senza, la 67b si ferma (i dati devono essere quelli della 67)
    vera_67 = (tmp_path / "serie" / f"{p067.SERIE}.csv").read_bytes()
    (tmp_path / "serie" / f"{p067.SERIE}.csv").write_bytes(vera_67.replace(b"2016-02-01,", b"2016-02-01,1"))   # diversa
    with pytest.raises(SystemExit, match="prova 67b fermata: la prova 67 ricalcolata non è uguale"):
        p067b.main()
    for f in (tmp_path / "serie").glob("P067b_*.csv"):
        f.unlink()
    p001.salva_serie(p067.SERIE, p067.calcola_con(p067.fonti_finte(), TASSI)["g"]["costi"])
    della_67 = {f.name: f.read_bytes() for f in (tmp_path / "serie").glob("P067_*.csv")}
    tenuto, viste = {}, []
    vera_calcola, vera_asticella = p067b.calcola, asticella.sharpe_corretto
    monkeypatch.setattr(p067b, "calcola", lambda finta=False: tenuto.setdefault("c", vera_calcola(finta)))
    monkeypatch.setattr(asticella, "sharpe_corretto", lambda c, t, **k: viste.append((c, t)) or vera_asticella(c, t, **k))
    p067b.main()

    c = tenuto["c"]
    gc = c["g"]["costi"]
    assert gc.index.min() == date(2016, 2, 1) and gc.index.max() == date(2024, 12, 31)
    salvata = pd.read_csv(tmp_path / "serie" / f"{p067b.SERIE}.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy()) and len(salvata) == len(gc)
    misc = p001.carica_serie()["P025_miscela"]
    comuni = misc.index.intersection(gc.index)
    m = pd.read_csv(tmp_path / "serie" / f"{p067b.SERIE_MISCELA}.csv", index_col=0)["rendimento"]
    assert np.allclose(m.to_numpy(), (0.75 * misc.loc[comuni] + 0.25 * gc.loc[comuni]).to_numpy())
    assert len(viste) == 1 and set(viste[0][1]) == prima | {p067b.SERIE, p067b.SERIE_MISCELA}       # le due della 67 contano
    assert {"P067_sconto_fondi_chiusi", "P067_miscela"} <= set(viste[0][1])
    assert np.allclose(viste[0][0].to_numpy(), oltre_i_contanti(gc, TASSI).to_numpy())
    assert {f.name: f.read_bytes() for f in (tmp_path / "serie").glob("P067_*.csv")} == della_67   # le serie della 67 non si toccano
    assert c["out"]["costi doppi"]["registro"]["prestito"] > c["out"]["costi"]["registro"]["prestito"]
    assert c["out"]["costi"]["registro"]["parti"]["SPY"]["prestito"] > 0
    testo = (tmp_path / "P067b_risultati.md").read_text()
    for pezzo in ("# Prova 67b — risultati", "ambiguità chiuse così", "## I dati", "**Esito da sola**", "Esito della miscela",
                  "L'alfa contro lo SPY", "Sharpe contro quello dello SPY come differenza", "Senza il mese migliore", "Anno per anno",
                  "Le quote delle vendite", "b_SPY messo a zero", "regressione che non si è potuta fare", "La 67b contro la prova 67",
                  "Correlazione con la miscela della prova 25", "la serie salvata `P067_sconto_fondi_chiusi`", "**2020**", "**2022**",
                  "I costi pagati", "lo SPY: commissioni", "## Esito", "163 in tutto", "2016: b_SPY", "2024: b_SPY"):
        assert pezzo in testo, pezzo
    esame = testo.split("## L'esame da sola")[1].split("## Esito")[0]
    assert "nan" not in esame


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(p067b, "RISULTATI", tmp_path / "P067b_risultati.md")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    for modulo, nome in ((p067, "dtb3"), (p067, "fonti_vere"), (p067b, "salva_serie"), (p067, "chiedi_nasdaq"),
                         (p067, "misura_un_minuto")):
        monkeypatch.setattr(modulo, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete e niente file"))
    monkeypatch.setattr(requests.Session, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    p067b.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert "b_SPY" in out and "regressione mancata" in out
    assert not (tmp_path / "P067b_risultati.md").exists() and not (tmp_path / "dati").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima
