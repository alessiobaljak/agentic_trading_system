"""Paper della prova 56 (56-incertezza, V4 «DZ4 sopra 1 fuori»): parita' con prova.py sul 2016-2024 contro la serie salvata, nessuna riga
prima del 18/12/2026, attesa del dato FRED, decisioni gia' prese fisse, idempotenza giorno per giorno."""
import filecmp
import shutil

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_056 import prova as P56

NOME = "56-incertezza"


def test_versione_fissata():
    assert A.V56[NOME] == 4 and P56.VARIANTI[4]["nome"] == "V4_DZ4_sopra_1_fuori"
    assert P56.COSTO_LATO == 0.0001 and P56.TASSA_SEC == 0.0000206 and P56.FINESTRA == 156


def test_parita_prova56():
    """Sui dati di sviluppo della prova (SPY.csv, FRED e VIX fino al 31/12/2024), stessa serie netta e stessi pesi della prova."""
    try:
        spy = vault.taglia(pd.read_csv(dc.DATI / "SPY.csv", index_col=0, parse_dates=True))["Adj Close"].astype(float)
        epu = pd.read_csv(dc.DATI / "p56_fred_USEPUINDXD.csv", index_col=0, parse_dates=True)["EPU"]
        vix = pd.read_csv(dc.DATI / "p56_yahoo_VIX.csv", index_col=0, parse_dates=True)["Close"]
    except FileNotFoundError:
        pytest.skip("dati della prova 56 assenti (stock/ricerca/dati/)")
    assert max(spy.index[-1], epu.index[-1], vix.index[-1]) <= vault.FINE_SVILUPPO
    rif = pd.read_csv(P56.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["4"].dropna()
    pesi = pd.read_csv(P56.RIS / "pesi_per_ordine.csv", index_col=0, parse_dates=True)["4"].dropna()
    df, ev, _ = A.linea_56(spy, epu, vix, 4, P56.INIZIO)
    assert (P56.INIZIO, P56.FINE) == (pd.Timestamp("2016-01-04"), vault.FINE_SVILUPPO)      # i valori del modulo sono rimessi
    assert len(df) == len(rif) and (df.index == rif.index).all() and len(rif) > 2200
    assert np.allclose(df["netto"].to_numpy(), rif.to_numpy(), atol=1e-12, rtol=0)
    assert len(ev) == len(pesi) and (ev.index == pesi.index).all() and (ev.to_numpy() == pesi.to_numpy()).all()


def test_guardia_e_controllo():
    m = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_56(m["SPY_solo"]["AdjClose"], m["EPU"], m["VIX_Y"], 4, pd.Timestamp("2026-12-11"))
    with pytest.raises(vault.PeriodoChiuso):
        A.controlla_righe([{"data": "2026-12-17", "linea": NOME, "tipo": "giorno"}])


def test_nessuna_riga_prima_del_18_dicembre(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2027-01-29"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = f[f["linea"] == NOME]
    assert len(g) > 20 and g["data"].min() == A.INIZIO_56
    p = g[g["tipo"] == "partenza"]
    assert len(p) == 1 and p["valore"].iloc[0] == 100
    gi = g[g["tipo"] == "giorno"]
    assert gi["data"].iloc[0] == A.INIZIO_56 and gi["lordo"].iloc[0] == 0      # il 18/12 solo il costo del primo ordine alla chiusura
    dec = gi[gi["quota"].str.contains("ordine=")]
    assert all(A.chiude_settimana(d) for d in dec["data"])                     # decisioni solo l'ultimo giorno di borsa della settimana


def test_attende_il_dato_fred(tmp_path):
    """Senza l'indice fino al giovedi', la decisione del venerdi' e i giorni dopo aspettano; quando arriva, il file continua uguale."""
    dati = _dati()
    corto = dict(dati)
    corto["EPU"] = dati["EPU"][dati["EPU"].index <= "2026-12-30"]             # l'indice si ferma al 30/12
    out = A.aggiorna(corto, tmp_path, _ora("2027-01-08"))
    g = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    g = g[g["linea"] == NOME]
    # venerdi' 1/1/2027 e' festa: la decisione e' giovedi' 31/12 con il dato fino al 30/12, che c'e'; si ferma prima dell'8/1 (dato del 7/1 mancante)
    assert g["data"].max() == pd.Timestamp("2027-01-07")
    assert "in attesa" in out["stato"] or "righe ferme" in out["stato"]
    A.aggiorna(dati, tmp_path, _ora("2027-01-08"))
    altro = tmp_path / "altro"
    altro.mkdir()
    A.aggiorna(dati, altro, _ora("2027-01-08"))
    a = pd.read_csv(altro / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    b = pd.read_csv(tmp_path / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


def test_decisioni_gia_prese_non_cambiano(tmp_path):
    """Se FRED rivede l'indice, i pesi gia' scritti restano (si legge `ordine=` dal file)."""
    dati = _dati()
    A.aggiorna(dati, tmp_path, _ora("2027-01-15"))
    g0 = pd.read_csv(tmp_path / A.NOME_CSV)
    g0 = g0[g0["linea"] == NOME]
    rivisto = dict(dati)
    rivisto["EPU"] = dati["EPU"] * np.where(dati["EPU"].index >= "2026-11-01", 3.0, 1.0)   # salto finto: cambierebbe le decisioni
    out = A.aggiorna(rivisto, tmp_path, _ora("2027-01-15"))
    assert out["nuove"] == 0 and not out["avvisi"]
    f = A.leggi(tmp_path / A.NOME_CSV)
    fisse = A._fisse_56(f, NOME)
    m = A.prepara(rivisto, _ora("2027-01-15"))
    _, ev, _ = A.linea_56(m["SPY_solo"]["AdjClose"], m["EPU"], m["VIX_Y"], 4, A.INIZIO_56, A.futuri(m["SPY_solo"].index[-1]), fisse)
    assert all(ev.loc[d] == w for d, w in fisse.items())


def test_idempotente(tmp_path):
    dati = _dati()
    A.aggiorna(dati, tmp_path, _ora("2026-12-17", 17, 0))      # prima della decisione del 18/12: nessuna riga della 56, solo il segnale provvisorio
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert not (f["linea"] == NOME).any()
    assert "segnale provvisorio" in (tmp_path / A.NOME_STATO).read_text(encoding="utf-8")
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
    g = b[b["linea"] == NOME]
    assert np.isclose(g["valore"].iloc[-1], 100 * np.prod(1 + g["rendimento_netto"].fillna(0.0)), rtol=1e-6)
