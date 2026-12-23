"""Paper della prova 153 (153-SPY-IEF): stessa contabilita' della versione pratica, nessuna riga prima del 23/12/2026, fuori finestra uguale allo SPY,
fonti, idempotenza giorno per giorno (dati finti, senza rete)."""
import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import vault
from stock.ricerca.prova_153 import prova as P

N = "153-SPY-IEF"


def _righe(cartella):
    f = pd.read_csv(cartella / A.NOME_CSV, parse_dates=["data"])
    return f[f["linea"] == N].reset_index(drop=True)


def test_versione_fissata():
    assert A.LINEE_153 == [N] and A.INIZIO_153 == pd.Timestamp("2026-12-23") and A.P153.PESO_PRATICO == 0.95 and P.DEBITO == 0.0675
    assert A.FONTI[N] == ("SPY", "IEF")


def test_parita_sviluppo():
    """Sul 2016-2024 la linea del paper e' il conto pratico della prova: rendimento annuo 15,86% e discesa -32,79% (chiuso_2025_2026.py)."""
    f = [P.QUI.parent / "dati" / f"chiuso_g1_yahoo_{s}.csv" for s in ("SPY", "IEF")]
    if not all(x.exists() for x in f):
        pytest.skip("dati assenti (stock/ricerca/dati/)")
    spy, ief = (vault.taglia(pd.read_csv(x, index_col=0, parse_dates=True))["AdjClose"] for x in f)
    d, fin = A.linea_153(spy, ief, pd.Timestamp("2015-12-31"))
    assert len(d) == 2264 and len(fin) == 108 and abs(P.annuo(d["x"]) - 0.1586) < 5e-4 and abs(P.discesa(d["x"]) + 0.3279) < 5e-4
    assert d["leva"].max() < 2.0


def test_righe_e_fuori_finestra(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2027-02-26"))
    g = _righe(tmp_path)
    assert g["tipo"].iloc[0] == "partenza" and g["data"].iloc[0] == A.INIZIO_153 and (g["data"] >= A.INIZIO_153).all()
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"]); spy = f[(f["linea"] == "SPY") & (f["tipo"] == "giorno")].set_index("data")["rendimento_netto"]
    x = g.iloc[1:].set_index("data")
    fuori = x[~x["quota"].str.contains("IEF=0.95")]
    pari = (fuori["rendimento_netto"] - spy.reindex(fuori.index)).abs()
    assert (pari < 1e-3).all() and pari.median() < 2e-5       # costi d'entrata, interessi del regolamento (4 giorni il 4/1) e il piccolo debito che lasciano
    dentro = [str(d.date()) for d in x.index[x["quota"].str.contains("IEF=0.95")]]
    assert dentro[:4] == ["2026-12-29", "2026-12-30", "2026-12-31", "2027-01-27"]


def test_prima_della_partenza_e_guardia(tmp_path):
    out = A.aggiorna(_dati(), tmp_path, _ora("2026-12-22"))
    assert not len(_righe(tmp_path)) and "153-SPY-IEF: **in attesa**" in out["stato"]
    m = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_153(m["SPY"]["AdjClose"], m["IEF"]["AdjClose"], pd.Timestamp("2026-12-11"))
    with pytest.raises(vault.PeriodoChiuso):
        A.controlla_righe([{"data": "2026-12-22", "linea": N, "tipo": "giorno"}])


def test_un_giro_al_giorno(tmp_path):
    dati, uno, tutti = _dati(), tmp_path / "uno", tmp_path / "tutti"
    uno.mkdir(); tutti.mkdir()
    for d in [d for d in pd.bdate_range("2026-12-22", "2027-01-08") if d.date() not in A.FESTIVI]:
        out = A.aggiorna(dati, uno, _ora(str(d.date())))
        assert not out["avvisi"], out["avvisi"][:2]
    A.aggiorna(dati, tutti, _ora("2027-01-08"))
    a, b = _righe(uno), _righe(tutti)
    assert len(a) == len(b) > 8 and np.allclose(a["valore"], b["valore"], rtol=1e-9) and (a["quota"] == b["quota"]).all()
