"""Paper della prova 13 (13-notte: la notte fra azioni, variante 1 «C_posizioni», W = 252, 50 lunghi e 50 corti): parita' con prova.py sul
2016-2024 contro la serie salvata, nessuna riga prima del 18/12/2026, idempotenza, tre serie di costo in ordine (prova, +1 e +2 punti base)."""
import filecmp
import shutil

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import vault
from stock.ricerca.prova_013 import prova as P13

NOMI = A.LINEE_13


@pytest.fixture(scope="module")
def sviluppo():
    """I dati della prova 6 e 13 (giornalieri dell'universo, SPY, universo mensile), fino al 31/12/2024, dai file salvati."""
    try:
        P, spy, u = A.P6.carica()
    except FileNotFoundError:
        pytest.skip("dati della prova 6/13 assenti (stock/ricerca/dati/)")
    rif = pd.read_csv(P13.RIS / "serie_1.csv", index_col=0, parse_dates=True)
    return P, u, rif


def test_versione_fissata():
    assert A.V13 == {"13-notte": 0.0, "13-notte+1pb": 0.0001, "13-notte+2pb": 0.0002}
    assert P13.W == 252 and P13.N_LATO == 50 and P13.PESO == 0.01
    t = A.tassi_13(0.0)
    assert t == {g: (max(0.0, c), max(0.0, a)) for g, (c, a) in P13.tassi_da_costi()["1 C_posizioni"].items()}
    assert all(A.tassi_13(0.0001)[g] == (c + 0.0001, a + 0.0001) for g, (c, a) in t.items())


@pytest.mark.parametrize("inizio,da", [("2019-01-02", None), ("2019-06-03", "2018-01-02")])
def test_parita_prova13(sviluppo, inizio, da):
    """Sul 2019-2020 (dati di sviluppo), stesse righe nette e lorde di prova_013/risultati/serie_1.csv entro 1e-10; anche con i dati che
    cominciano solo un anno e mezzo prima (come nel paper, che scarica dal giugno 2025)."""
    P, u, rif = sviluppo
    Q = {c: x.loc[(x.index >= (da or x.index[0])) & (x.index <= "2020-12-31")] for c, x in P.items()}
    assert Q["Close"].index[-1] <= vault.FINE_SVILUPPO
    out, pos, n = A.linea_13(Q, u, pd.Timestamp(inizio), {"13-notte": 0.0})
    df = out["13-notte"]
    atteso = rif[(rif.index > inizio) & (rif.index <= "2020-12-31")]
    assert len(df) == len(atteso) > 390 and (df.index == atteso.index).all()
    assert np.allclose(df["netto"].to_numpy(), atteso["netto"].to_numpy(), atol=1e-10, rtol=0)
    assert np.allclose(df["lordo"].to_numpy(), atteso["lordo"].to_numpy(), atol=1e-10, rtol=0)
    assert pos and len(pos[0]) == len(pos[1]) == 50 and not set(pos[0]) & set(pos[1])


def test_guardia_e_controllo():
    m = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_13(m["P13"]["P"], m["P13"]["u"], pd.Timestamp("2026-12-11"))
    with pytest.raises(vault.PeriodoChiuso):
        A.controlla_righe([{"data": "2026-12-17", "linea": NOMI[2], "tipo": "giorno"}])


def test_nessuna_riga_prima_del_18_dicembre_e_costi_in_ordine(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"].isin(NOMI)]
    assert set(g["linea"]) == set(NOMI) and g["data"].min() == A.INIZIO_13
    p = g[g["tipo"] == "partenza"]
    assert len(p) == 3 and (p["valore"] == 100).all() and (p["data"] == A.INIZIO_13).all()
    gi = {n: g[(g["linea"] == n) & (g["tipo"] == "giorno")].set_index("data") for n in NOMI}
    a, b, c = (gi[n] for n in NOMI)
    assert a.index[0] == pd.Timestamp("2026-12-21") and len(a) > 20           # prima notte: chiusura del 18/12, apertura del 21/12
    assert (a.index == b.index).all() and (a.index == c.index).all()
    assert (a["lordo"] == b["lordo"]).all() and (a["lordo"] == c["lordo"]).all()
    assert (a["rendimento_netto"] >= b["rendimento_netto"]).all() and (b["rendimento_netto"] >= c["rendimento_netto"]).all()
    assert (a["valore"] >= b["valore"]).all() and (b["valore"] >= c["valore"]).all()
    assert np.allclose(a["rendimento_netto"] - b["rendimento_netto"], 0.0002, atol=1e-8)   # 100 titoli x 0,01 x 2 aste x 1 punto base
    assert np.allclose(b["rendimento_netto"] - c["rendimento_netto"], 0.0002, atol=1e-8)


def test_prima_della_decisione_solo_segnale(tmp_path):
    out = A.aggiorna(_dati(), tmp_path, _ora("2026-12-17", 17, 0))
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert not f["linea"].isin(NOMI).any()
    assert "13-notte" in out["stato"] and "segnale provvisorio" in out["stato"]


def test_dati_mancanti_o_giorno_incompleto(tmp_path):
    dati = _dati()
    senza = {k: v for k, v in dati.items() if k != "P13"}
    out = A.aggiorna(senza, tmp_path, _ora("2026-12-23"))
    assert "13-notte: **dati non arrivati**" in out["stato"]
    corto = dict(dati)                                    # il 23/12 Alpaca ha solo meta' dei titoli: quel giorno aspetta
    b = dati["P13"]["barre"]
    tolti = (b["ora"] == "2026-12-23") & (b["simbolo"] < "S065")
    corto["P13"] = {**dati["P13"], "barre": b[~tolti]}
    m = A.prepara(corto, _ora("2026-12-23"))
    assert m["P13"]["P"]["Close"].index[-1] == pd.Timestamp("2026-12-22")


def test_idempotente(tmp_path):
    dati = _dati()
    A.aggiorna(dati, tmp_path, _ora("2026-12-23"))
    copia = tmp_path / "copia.csv"
    shutil.copy(tmp_path / A.NOME_CSV, copia)
    out = A.aggiorna(dati, tmp_path, _ora("2026-12-23"))
    assert out["nuove"] == 0 and not out["avvisi"] and filecmp.cmp(copia, tmp_path / A.NOME_CSV, shallow=False)
    A.aggiorna(dati, tmp_path, _ora("2027-02-26"))
    assert (tmp_path / A.NOME_CSV).read_text(encoding="utf-8").startswith(copia.read_text(encoding="utf-8"))
    altro = tmp_path / "altro"
    altro.mkdir()
    A.aggiorna(dati, altro, _ora("2027-02-26"))
    a = pd.read_csv(altro / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    b = pd.read_csv(tmp_path / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)
    for n in NOMI:
        g = b[b["linea"] == n]
        assert np.isclose(g["valore"].iloc[-1], 100 * np.prod(1 + g["rendimento_netto"].fillna(0.0)), rtol=1e-6)


def test_leva_2(tmp_path):
    """22/12/2026, richiesta del proprietario: la 13-notte a leva 2 e' la stessa linea con lordo, costi e netto per 2, dalla stessa data."""
    assert A.LEVA_13 == {"13-notte-L2": 2.0} and max(A.LEVA_13.values()) <= 2.0
    A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    uno, due = (f[f["linea"] == n].reset_index(drop=True) for n in ("13-notte", "13-notte-L2"))
    assert len(uno) == len(due) > 20 and (uno["data"] == due["data"]).all() and (uno["tipo"] == due["tipo"]).all()
    assert due["data"].iloc[0] == A.INIZIO_13 and due["valore"].iloc[0] == 100
    for k in ("lordo", "costi", "rendimento_netto"):
        assert np.allclose(due[k].iloc[1:], 2 * uno[k].iloc[1:], atol=2e-8)
    assert np.isclose(due["valore"].iloc[-1], 100 * np.prod(1 + 2 * uno["rendimento_netto"].fillna(0.0)), rtol=1e-5)
