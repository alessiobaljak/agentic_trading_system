"""Paper delle prove 88 (88-IEF-fine-mese, V3) e 96 (96-volatilità, V4): parita' con prova.py sul 2016-2024 contro le serie salvate,
nessuna riga prima del 18/12/2026, tempi degli ordini, attesa del tasso DTB3, idempotenza giorno per giorno (dati finti, senza rete)."""
import filecmp
import shutil

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import contanti as CT, vault
from stock.ricerca.prova_088 import prova as P88
from stock.ricerca.prova_096 import prova as P96

N88, N96 = "88-IEF-fine-mese", "96-volatilità"
DEC = pd.Timestamp("2026-12-18")


def test_versioni_fissate():
    assert A.V88 == {N88: "V3"} and A.V96 == {N96: "V4"} and A.DECISIONE_88_96 == DEC
    assert P88.LATO == 0.0001 and P88.SEC == 0.0000206 and P96.COMM == 0.0005 and P96.SCARTO["SPY"] == 0.0001
    assert P96.PESO["V4"] == {0: (1.0, 0.0), 1: (0.0, 0.0)}


def _dtb3():
    try:
        return CT._leggi()
    except Exception:
        pytest.skip("DTB3 di sviluppo assente (stock/ricerca/dati/)")


def test_parita_prova88():
    """Sui dati di sviluppo della prova (IEF di Yahoo e DTB3 fino al 31/12/2024), stessa serie sul conto salvata della V3."""
    f = P88.DATI / "p28_yahoo_IEF.csv"
    if not f.exists():
        pytest.skip("dati della prova 88 assenti (stock/ricerca/dati/)")
    ief = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))["AdjClose"]
    d3 = _dtb3()
    assert ief.index[-1] <= vault.FINE_SVILUPPO
    rif = pd.read_csv(P88.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V3_sul_conto"]
    rif = rif[rif.index >= "2016-01-04"]
    df, fin = A.linea_88(ief, d3, pd.Timestamp("2015-12-31"))
    assert len(df) == len(rif) == 2264 and (df.index == rif.index).all()
    assert np.abs(df["netto"].to_numpy() - rif.to_numpy()).max() < 1e-10
    assert len(fin) == 108 and all(A._fine_mese_96(ief.index, ief.index.get_loc(b)) for _, b in fin)
    cal = ief.index[ief.index >= "2015-12-31"]
    assert np.array_equal(A.contanti_88_96(d3, cal).to_numpy(), CT.contanti_giornalieri(cal).to_numpy())


def test_parita_prova96():
    """Sui dati di sviluppo della prova (SPY.csv e DTB3 fino al 31/12/2024), stessa serie sul conto salvata della V4."""
    f = P96.DATI / "SPY.csv"
    if not f.exists():
        pytest.skip("dati della prova 96 assenti (stock/ricerca/dati/)")
    spy = vault.taglia(pd.read_csv(f, index_col=0, parse_dates=True))
    s = pd.DataFrame({"AdjClose": spy["Adj Close"], "AdjOpen": P96.apertura_corretta(spy, "Adj Close")})
    rif = pd.read_csv(P96.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V4"]
    df, seg, _ = A.linea_96(s, _dtb3(), pd.Timestamp("2015-12-31"))
    assert len(df) == len(rif) == 2264 and (df.index == rif.index).all()
    assert np.abs(df["netto"].to_numpy() - rif.to_numpy()).max() < 1e-10
    pos = pd.read_csv(P96.RIS / "posizioni.csv", index_col=0, parse_dates=True)["V4_SPY"]
    assert (df["pos"].to_numpy() == pos.to_numpy()).all()


def test_guardia_e_controllo():
    m = A.prepara(_dati(), _ora("2027-02-26"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_88(m["IEF"]["AdjClose"], m["DTB3"], pd.Timestamp("2026-12-11"), A.futuri(m["IEF"].index[-1]))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_96(m["SPY_96"], m["DTB3"], pd.Timestamp("2026-12-11"))
    for n in (N88, N96):
        with pytest.raises(vault.PeriodoChiuso):
            A.controlla_righe([{"data": "2026-12-17", "linea": n, "tipo": "giorno"}])


def test_nessuna_riga_prima_del_18_dicembre_e_tempi(tmp_path):
    A.aggiorna(_dati(), tmp_path, _ora("2027-02-26"))
    f = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    for n in (N88, N96):
        g = f[f["linea"] == n]
        p = g[g["tipo"] == "partenza"]
        assert len(p) == 1 and p["data"].iloc[0] == DEC and p["valore"].iloc[0] == 100
        gi = g[g["tipo"] == "giorno"]
        assert gi["data"].min() == pd.Timestamp("2026-12-21") and len(gi) > 40          # primo rendimento dopo la chiusura del 18/12
        assert np.isclose(gi["valore"].iloc[-1], 100 * np.prod(1 + gi["rendimento_netto"]), rtol=1e-6)
    g = f[(f["linea"] == N88) & (f["tipo"] == "giorno")].set_index("data")
    q = (g["quota"] == "IEF=1.0000").astype(float)
    entrate = [d for d, c in g["costi"].items() if c > 0 and q[d] == 0]              # compra alla chiusura di T-3 (fuori quel giorno)
    uscite = [d for d, c in g["costi"].items() if c > 0 and q[d] == 1]               # vende alla chiusura di T0 (dentro quel giorno)
    assert entrate[0] == pd.Timestamp("2026-12-28") and uscite[0] == pd.Timestamp("2026-12-31")   # dicembre 2026: la prima finestra
    assert all(A.chiude_mese(d) for d in uscite) and len(entrate) == len(uscite) == 3
    giorni = list(g.index)
    for e, u in zip(entrate, uscite):
        assert giorni.index(u) - giorni.index(e) == 3 and q[giorni[giorni.index(e) + 1]] == 1
    assert np.allclose(g.loc[uscite, "costi"], P88.LATO + P88.SEC) and np.allclose(g.loc[entrate, "costi"], P88.LATO)
    h = f[(f["linea"] == N96) & (f["tipo"] == "giorno")].set_index("data")
    w = h["quota"].str.split("=").str[1].astype(float)
    cambi = [d for i, d in enumerate(h.index) if w.iloc[i] != (w.iloc[i - 1] if i else 0.0)]
    prima = {d: (h.index[i - 1] if i else DEC) for i, d in enumerate(h.index)}
    assert all(prima[d] == DEC or A.chiude_mese(prima[d]) for d in cambi)             # ordini all'apertura dopo una decisione
    assert all(h.loc[d, "costi"] > 0 for d in cambi) and (h.drop(cambi)["costi"] == 0).all()


def test_attende_il_tasso(tmp_path):
    """Senza il DTB3 del giorno prima i giorni aspettano; quando arriva, il file continua uguale a un calcolo fatto tutto insieme."""
    dati = _dati()
    corto = dict(dati)
    corto["DTB3"] = dati["DTB3"][dati["DTB3"].index <= "2027-01-05"]
    A.aggiorna(corto, tmp_path, _ora("2027-01-15"))
    g = pd.read_csv(tmp_path / A.NOME_CSV, parse_dates=["data"])
    for n in (N88, N96):
        assert g[g["linea"] == n]["data"].max() == pd.Timestamp("2027-01-06")
    A.aggiorna(dati, tmp_path, _ora("2027-01-15"))
    altro = tmp_path / "altro"
    altro.mkdir()
    A.aggiorna(dati, altro, _ora("2027-01-15"))
    a = pd.read_csv(altro / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    b = pd.read_csv(tmp_path / A.NOME_CSV).sort_values(["data", "linea", "tipo"]).reset_index(drop=True)
    pd.testing.assert_frame_equal(a, b)


def test_idempotente(tmp_path):
    dati = _dati()
    out = A.aggiorna(dati, tmp_path, _ora("2026-12-17", 17, 0))      # prima della decisione del 18/12: nessuna riga, solo segnali provvisori
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert not f["linea"].isin([N88, N96]).any()
    assert "segnale provvisorio alla chiusura del 2026-12-17" in out["stato"] and "entrata alla chiusura del 2026-12-28" in out["stato"]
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


def test_dati_mancanti(tmp_path):
    dati = {k: v for k, v in _dati().items() if k not in ("IEF", "SPY_96")}
    dati["errore_88_96"] = "prova"
    out = A.aggiorna(dati, tmp_path, _ora("2027-01-15"))
    f = pd.read_csv(tmp_path / A.NOME_CSV)
    assert not f["linea"].isin([N88, N96]).any() and out["stato"].count("dati non arrivati") >= 2
