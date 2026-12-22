"""Verifiche della prova 136. Lancio dalla radice:
    PYTHONDONTWRITEBYTECODE=1 python3 -m pytest stock/ricerca/prova_136/verifiche_prova136.py -q -p no:cacheprovider
La quadratura a mano richiede di nuovo le barre ad Alpaca (richiesta indipendente dai file salvati)."""
import json

import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_136 import prova as P
from stock.ricerca.prova_136 import universo as U

RIS = P.RIS


@pytest.fixture(scope="module")
def M():
    return P.Mercato()


def finestra(M, nome):
    return next(f for f in M.fin if f["nome"] == nome)


def test_nessun_dato_dal_2025_nello_sviluppo():
    for f in U.DATI.glob("*_dic*.csv.gz"):
        d = pd.read_csv(f, usecols=["data"], keep_default_na=False)
        assert d["data"].max() <= "2024-12-31", f.name
    r = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    assert r.index.max() <= vault.FINE_SVILUPPO


def test_conto_senza_finestre_uguale_allo_spy(M):
    s = P.simula(M, [], True)
    assert np.allclose(s["x"], M.r["SPY"], atol=1e-14)


def test_fuori_dalle_finestre_v1_uguale_allo_spy():
    r = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    g = r["2020-02-19":"2020-03-23"]
    assert np.allclose(g["V1"], g["SPY"], atol=2e-8)


def test_selezione_senza_sguardo_avanti(M):
    """Tagliando i file della finestra al sesto ultimo giorno, i 30 peggiori restano gli stessi."""
    cal = U.S.calendario()
    el = pd.read_csv(U.DATI / "elenco.csv", dtype=str, keep_default_na=False)
    op, sp = U.Operazioni(), U.scorpori_prezzi()
    vera = U.S.leggi
    for w in U.S.finestre(cal):
        if w[0] not in ("dic2018", "dic2022"):
            continue
        sesto = str(w[4].date())
        U.S.leggi = lambda file, s=sesto: (lambda d: d[d["data"] <= s])(vera(file))
        try:
            quinto_finto = list(w)
            quinto_finto[5] = w[4]
            f = U.finestra(*quinto_finto, cal, el, op, sp, [], [])
        finally:
            U.S.leggi = vera
        assert U.peggiori(f) == U.peggiori(finestra(M, w[0]))


@pytest.mark.parametrize("nome,sym", [("dic2022", "TREE"), ("dic2020", "WPG"), ("dic2021", "EAR"), ("dic2016", "CEMP")])
def test_quadratura_a_mano(M, nome, sym):
    """Richiesta nuova ad Alpaca (rettificata per frazionamenti): perdita dell'anno e rendimento in finestra a mano."""
    f = finestra(M, nome)
    x = U.S.barre([sym], "split", str(f["primo"].date()), str(f["u10"].date()), str(f["quinto"].date()))
    d = pd.DataFrame(x, columns=["s", "data", "c", "v"]).set_index("data")
    c = d[d["v"] > 0]["c"]
    perdita = c[str(f["sesto"].date())] / c.iloc[0] - 1
    rend = c[str(f["u10"].date())] / c[str(f["quinto"].date())] - 1
    assert sym in U.peggiori(f)
    assert perdita == pytest.approx(f["titoli"][sym]["perdita"], abs=0.005)
    assert rend == pytest.approx(P.percorso_titolo(f, sym, "u10")[0][-1] - 1, abs=0.005)


def test_finestra_v1_ricostruita_a_parte(M):
    """Conto V1 di ogni finestra = SPY + 50% titoli, meno costi e debito, rifatto con la formula a mano."""
    r = pd.read_csv(RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    fin = pd.read_csv(RIS / "finestre.csv")
    for w in fin[fin.variante == "V1"].itertuples():
        g = r[(r.index > w.entrata) & (r.index <= w.uscita)]
        conto = float(np.prod(1 + g["V1"]) - 1)
        giorni = (pd.Timestamp(w.uscita) - pd.Timestamp(w.entrata)).days
        atteso = w.rend_SPY + 0.5 * w.rend_titoli - 0.5 * 0.0675 * giorni / 360 - 0.5 * 0.001 * (1 + w.rend_titoli)
        assert conto == pytest.approx(atteso, abs=0.0025), w.finestra


def test_correzioni_note(M):
    reg = pd.DataFrame(M.registro)
    for s, data in (("BIP", "2020-03-31"), ("BEP", "2020-07-30"), ("LILA", "2016-06-21")):
        g = reg[(reg.simbolo == s) & (reg.data == data)]
        assert len(g) and (g["usato"] - g["grezzo"]).abs().max() < 1e-3
    assert ((reg.simbolo == "ARNC") & reg.tipo.str.contains("escluso")).any()


def test_rettifica_spostata():
    g = pd.DatetimeIndex(pd.bdate_range("2020-01-01", periods=5))
    rr = np.array([1.0, 1.0, 1.0, 10.0, 1.0])          # salto vero il quarto giorno
    sr = np.array([1.0, 1.0, 0.1, 10.0, 1.0])          # Alpaca mette la rettifica un giorno prima
    out = U.rettifiche_spostate(rr, sr, g, [], "X", "x")
    assert out == pytest.approx([1, 1, 1, 1, 1])


def test_contabilita_leva_e_margine():
    d = pd.read_csv(RIS / "riepilogo.csv")
    assert (d["lordo_max"] <= 2.0 + 1e-6).all() and (d["margine_violato"] == 0).all()
    v = pd.read_csv(P.REGISTRO)
    assert {"V1", "V2", "V3", "V4", "V5", "V6"} <= set(v["variante"])
