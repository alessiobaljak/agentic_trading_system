"""Paper della prova 35 (35-IBS-QQQ e QQQ): parita' con prova.py sul 2000-2024, nessuna riga prima del 18/12/2026, idempotenza."""
import filecmp
import shutil

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import vault
from stock.ricerca.prova_035 import prova as P35

NOME = "35-IBS-QQQ"
COLONNA = "A IBS|QQQ|soglia=0.1|uscita=t+2"
V = A.V35[NOME]


def test_versione_fissata():
    assert V == {"fondo": "QQQ", "soglia": 0.1, "U": 2}
    assert P35.LATO_FONDO == 0.0002


def test_parita_prova35():
    try:
        q = P35.carica_fondi()["QQQ"]
    except FileNotFoundError:
        pytest.skip("dati della prova 35 assenti (stock/ricerca/dati/)")
    assert q.index[-1] <= vault.FINE_SVILUPPO
    rif = pd.read_csv(P35.RIS / "serie_nette.csv.gz", index_col=0, parse_dates=True)[COLONNA]
    df, _, _ = A.linea_35(q, V, P35.INIZIO_FONDI)
    assert rif.iloc[0] == 0 and rif.index[0] == P35.INIZIO_FONDI        # la prova parte da zero il giorno del primo segnale
    assert df.index[0] == rif.index[1] and len(df) == len(rif) - 1 == 6288
    assert np.allclose(df["netto"].to_numpy(), rif.loc[df.index].to_numpy(), atol=1e-12)
    assert int(df["pos"].sum()) == 2 * 638                              # 638 operazioni di due giorni (risultati.json)


def test_guardia_e_controllo():
    m = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_35(m["QQQ"], V, pd.Timestamp("2026-12-16"))
    for linea in A.LINEE_35:
        with pytest.raises(vault.PeriodoChiuso):
            A.controlla_righe([{"data": "2026-12-17", "linea": linea, "tipo": "giorno"}])


def test_nessuna_riga_prima_del_18_dicembre(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2026-12-17", 15, 0))           # la chiusura del 17/12 non c'e': nessuna riga della 35
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert not f["linea"].isin(A.LINEE_35).any()
    A.aggiorna(_dati(), tmp_path, _ora("2026-12-17", 17, 0))           # chiusa: solo le partenze, datate 18/12
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"].isin(A.LINEE_35)]
    assert len(g) == 2 and (g["tipo"] == "partenza").all() and (g["data"] == A.INIZIO_35).all() and (g["valore"] == 100).all()
    A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"].isin(A.LINEE_35)]
    assert g["data"].min() == A.INIZIO_35
    assert g.loc[g["tipo"] == "giorno", "data"].min() == A.INIZIO_35    # primo rendimento: il 18/12 (dall'apertura)
    assert (g.loc[g["linea"] == NOME, "quota"].isin(["QQQ=0.0000", "QQQ=1.0000"])).all()
    assert "2026-12-17" not in (tmp_path / A.NOME_CSV).read_text(encoding="utf-8").split("2026-12-18")[-1]


def test_idempotente_giorno_per_giorno(tmp_path):
    """Un giro ogni giorno (anche con un'operazione aperta a cavallo dell'ultimo giorno) da' lo stesso file di un giro solo, senza avvisi."""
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
    g = b[(b["linea"] == NOME) & (b["tipo"] == "giorno")]
    assert (g["quota"] == "QQQ=1.0000").sum() >= 4                      # nei dati finti ci sono operazioni vere
    # costo: 0,02% all'entrata e all'uscita; zero fuori posizione
    assert np.isclose(g["costi"].sum(), 0.0002 * (g["quota"] == "QQQ=1.0000").sum(), atol=1e-12)
    assert (g.loc[g["quota"] == "QQQ=0.0000", "rendimento_netto"] == 0).all()
