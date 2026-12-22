"""Paper delle prove 20 (20-vigilia) e 50 (50-VIX9D): parita' con prova.py sul 2016-2024 contro le serie salvate, nessuna riga prima
del 18/12/2026, idempotenza giorno per giorno."""
import filecmp
import shutil

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_020 import prova as P20
from stock.ricerca.prova_050 import prova as P50, scarica as S50

N20, N50 = "20-vigilia", "50-VIX9D"


def _v20():
    return next(x for x in A.G20.griglia() if x["nome"] == A.V20[N20])


def _v50():
    return next(x for x in P50.VARIANTI if x["nome"] == A.V50[N50])


def test_versioni_fissate():
    assert A.V20[N20] == "CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo"
    assert A.V50[N50] == "B3_VIX9D_sopra_VIX_fuori"
    v = _v20()
    assert (v["entrata"], v["uscita"], v["strumento"], v["segno"]) == (-5, 5, "SPY", "lungo")
    assert A.FB.COSTO_TOP100 == 0.0002 and P50.LATO == 0.00015


def test_parita_prova20():
    """Sui dati di sviluppo (SPY di Alpaca come la prova, 4/1/2016-31/12/2024), il motore del paper da' la serie netta salvata."""
    f = dc.DATI / "alpaca_SPY_1Day_2016-01-01_2024-12-31_all.csv.gz"
    if not f.exists():
        pytest.skip("dati della prova 20 assenti (stock/ricerca/dati/)")
    b = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    b.index = b.index.tz_localize(None).normalize()
    adj = b["Close"].astype(float)
    assert adj.index[-1] <= vault.FINE_SVILUPPO
    rif = pd.read_csv(P20.QUI / "risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)[A.V20[N20]].dropna()
    df, fin = A.linea_20(adj, _v20(), adj.index[0], [])
    assert len(df) == len(rif) == 2264 and (df.index == rif.index).all()
    assert np.allclose(df["netto"].to_numpy(), rif.to_numpy(), atol=1e-12)
    assert len(fin) == 73 and all(e < x for e, x in fin)                # 9-10 feste l'anno, meno le finestre sovrapposte (saltate)
    assert all(fin[i][0] >= fin[i - 1][1] for i in range(1, len(fin)))
    assert df.attrs["spostate"] == []                                    # sul 2016-2024 il calendario parte dal primo giorno, come la prova
    c = P20.Ctx()
    c.T = len(adj)
    G = P20.eventi_fondi(c, P20.calendari(adj.index)["vigilia di festa"], -5, 5, "SPY", "lungo")
    assert fin == [(adj.index[e], adj.index[x]) for e, x in zip(G.e, G.x)]   # le stesse finestre della prova


def test_parita_prova50():
    """Sui dati della prova (SPY e VIX di Yahoo, VIX9D del Cboe, fino al 31/12/2024), stessa serie netta salvata dal secondo giorno."""
    try:
        spy = vault.taglia(pd.read_csv(dc.DATI / "SPY.csv", index_col=0, parse_dates=True))["Adj Close"].astype(float)
        vix = vault.taglia(pd.read_csv(dc.DATI / "p34_yahoo_VIX.csv", index_col=0, parse_dates=True))["Close"]
        if not S50.file("VIX9D").exists():
            raise FileNotFoundError
        v9 = S50.indice("VIX9D")["Close"]
    except FileNotFoundError:
        pytest.skip("dati della prova 50 assenti (stock/ricerca/dati/)")
    rif = pd.read_csv(P50.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[A.V50[N50]].dropna()
    a = spy.index.get_loc(rif.index[0])
    df, sig = A.linea_50(spy, v9, vix, _v50(), spy.index[a - 2])         # la prova pesa dal rendimento di t+2: decisione due giorni prima
    assert df.index[0] == spy.index[a - 1] and df["pos"].iloc[0] == 0
    mio = df.loc[rif.index[0]:]
    assert len(mio) == len(rif) == 3519 and (mio.index == rif.index).all()
    # l'ultima riga della prova non paga l'ordine dell'ultima chiusura (fine dei dati); il paper si', come ogni altro giorno
    assert np.allclose(mio["netto"].to_numpy()[:-1], rif.to_numpy()[:-1], atol=1e-12)
    assert np.isclose(mio["lordo"].iloc[-1], rif.iloc[-1], atol=1e-12) or np.isclose(mio["netto"].iloc[-1], rif.iloc[-1], atol=1e-12)


def test_guardia_e_controllo():
    m = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_20(m["SPY_solo"]["AdjClose"], _v20(), pd.Timestamp("2026-12-16"), [])
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_50(m["SPY_solo"]["AdjClose"], m["VIX9D"], m["VIX"], _v50(), pd.Timestamp("2026-12-16"))
    for linea in A.LINEE_20_50:
        with pytest.raises(vault.PeriodoChiuso):
            A.controlla_righe([{"data": "2026-12-17", "linea": linea, "tipo": "giorno"}])


def test_nessuna_riga_prima_del_18_dicembre(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2026-12-17", 15, 0))           # la chiusura del 17/12 non c'e': nessuna riga di 20 e 50
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert not f["linea"].isin(A.LINEE_20_50).any()
    A.aggiorna(_dati(), tmp_path, _ora("2026-12-17", 17, 0))           # chiusa: solo le partenze, datate 18/12
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"].isin(A.LINEE_20_50)]
    assert len(g) == 2 and (g["tipo"] == "partenza").all() and (g["data"] == A.INIZIO_NUOVE).all() and (g["valore"] == 100).all()
    A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"].isin(A.LINEE_20_50)]
    assert g["data"].min() == A.INIZIO_NUOVE
    gg = g[g["tipo"] == "giorno"]
    assert gg.groupby("linea")["data"].min().eq(A.INIZIO_NUOVE).all()
    assert (gg.loc[gg["data"] == A.INIZIO_NUOVE, "lordo"] == 0).all()   # il 18/12 si parte da zero: primo ordine alla chiusura


def test_vigilia_finestre_di_fine_2026(tmp_path):
    """Le finestre si contano su un calendario che parte dal 2/11/2026 (solo date; revisione del 18/12/2026, Alto 1): la regola tiene Natale
    (entrata alla chiusura del 17/12, uscita alla chiusura del 4/1/2027) e salta Capodanno (23/12 -> 8/1: si sovrappone, REGOLE.md riga 48);
    poi la festa del 18/1/2027 (8/1 -> 25/1). Il 17/12 e' prima della partenza: il paper entra alla prima chiusura possibile (18/12) ed esce
    alla chiusura del 4/1, come la regola."""
    out = A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    i = out["info"][N20]
    T = pd.Timestamp
    assert i["finestre"][:2] == [(T("2026-12-18"), T("2027-01-04")), (T("2027-01-08"), T("2027-01-25"))]
    assert i["spostate"] == [(T("2026-12-17"), T("2027-01-04"))]
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    p0 = f[(f["linea"] == N20) & (f["tipo"] == "partenza")]
    assert len(p0) == 1 and p0["quota"].iloc[0] == "SPY=1.0000"           # comprato alla chiusura del 18/12
    g = f[(f["linea"] == N20) & (f["tipo"] == "giorno")].set_index("data")
    g = g[g.index <= "2027-01-07"]
    dentro = g["quota"] == "SPY=1.0000"
    assert dentro[dentro].index.min() == T("2026-12-21") and dentro[dentro].index.max() == T("2027-01-04")
    assert (g.loc[~dentro, "lordo"] == 0).all() and (g.loc["2027-01-05":"2027-01-07", "rendimento_netto"] == 0).all()
    assert g.loc["2026-12-18", "lordo"] == 0 and g.loc["2026-12-18", "costi"] > 0      # entrata alla chiusura del 18/12
    assert g.loc["2027-01-04", "costi"] > 0                                            # uscita alla chiusura del 4/1
    assert np.isclose(g["costi"].sum(), g.loc["2026-12-18", "costi"] + g.loc["2027-01-04", "costi"])


def test_vigilia_come_la_regola_di_continuo():
    """Le finestre del paper sono quelle della regola applicata di continuo (calendario pubblicato dal 2/1/2026, solo date): stesse uscite fino
    a fine 2027 e stesse entrate, tranne la prima (17/12 -> 18/12); partire dal 2/1/2026 o dal 2/11/2026 non cambia niente."""
    v = _v20()
    cal = pd.DatetimeIndex(A.pubblicati("2025-06-02", A.INIZIO_NUOVE))
    uni = pd.Series(1.0, index=cal)
    _, fin = A.linea_20(uni, v, A.INIZIO_NUOVE, A.futuri(cal[-1]))
    _, fin2 = A.linea_20(uni, v, A.INIZIO_NUOVE, A.futuri(cal[-1]), prima=A.pubblicati("2026-01-02", A.INIZIO_NUOVE))
    assert fin == fin2 and len(fin) >= 9
    tutte = pd.DatetimeIndex(A.pubblicati("2026-01-02", A.INIZIO_NUOVE) + A.futuri(cal[-1]))
    c = P20.Ctx()
    c.T = len(tutte)
    G = P20.eventi_fondi(c, P20.calendari(tutte)[v["calendario"]], v["entrata"], v["uscita"], v["strumento"], v["segno"])
    regola = [(tutte[e], tutte[x]) for e, x in zip(G.e, G.x) if tutte[x] > A.INIZIO_NUOVE]
    assert [x for _, x in regola] == [x for _, x in fin]
    assert regola[0][0] == pd.Timestamp("2026-12-17") and fin[0][0] == A.INIZIO_NUOVE and regola[1:] == fin[1:]
    assert pd.Timestamp("2026-12-23") not in [e for e, _ in fin]                       # Capodanno saltata


def test_idempotente_giorno_per_giorno(tmp_path):
    """Un giro ogni giorno (con una finestra della 20 e un peso della 50 a cavallo dell'ultimo giorno) da' lo stesso file di un giro solo."""
    dati = _dati()
    giorni = [d for d in pd.bdate_range("2026-12-17", "2027-02-12") if d.date() not in A.FESTIVI]
    for d in giorni:
        out = A.aggiorna(dati, tmp_path, _ora(str(d.date())))
        assert not out["avvisi"], out["avvisi"][:2]
    copia = tmp_path / "copia.csv"
    shutil.copy(tmp_path / A.NOME_CSV, copia)
    out = A.aggiorna(dati, tmp_path, _ora("2027-02-12"))
    assert out["nuove"] == 0 and filecmp.cmp(copia, tmp_path / A.NOME_CSV, shallow=False)
    altro = tmp_path / "altro"
    altro.mkdir()
    A.aggiorna(dati, altro, _ora("2027-02-12"))
    a = pd.read_csv(altro / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    b = pd.read_csv(tmp_path / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)
    g = b[(b["linea"] == N50) & (b["tipo"] == "giorno")]
    assert g["quota"].nunique() == 2                                   # nei dati finti il segnale cambia davvero
    assert (g.loc[g["quota"] == "SPY=0.0000", "lordo"] == 0).all()
    assert len(out["stato"].splitlines()) <= 40


def test_aspetta_il_cboe(tmp_path):
    """Senza il VIX9D del giorno prima la riga della 50 non si scrive (si aspetta il giro dopo)."""
    dati = _dati()
    dati["VIX9D"] = dati["VIX9D"][dati["VIX9D"].index <= "2026-12-21"]
    A.aggiorna(dati, tmp_path, _ora("2026-12-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    assert f.loc[(f["linea"] == N50) & (f["tipo"] == "giorno"), "data"].max() == pd.Timestamp("2026-12-22")
