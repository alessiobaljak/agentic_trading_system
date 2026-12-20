"""Paper della prova 116 (116-DIX-GEX, V5 «quota dosata»): parita' con prova.py sul 2016-2024 contro la serie salvata, quote del 2025-2026
uguali a quelle della serie salvata del periodo chiuso, nessuna riga prima del 21/12/2026, ordine all'apertura di t+2, attesa del DIX e del
DTB3 (solo con la quota sotto 1), idempotenza (dati finti, senza rete)."""
import filecmp
import shutil

import numpy as np
import pandas as pd
import pytest

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora
from stock.ricerca import contanti as CT, dati_comuni as dc, vault
from stock.ricerca.prova_116 import prova as P116

N = "116-DIX-GEX"
PARTENZA = pd.Timestamp("2026-12-21")


def _righe(cartella, tipo=None):
    f = pd.read_csv(cartella / A.NOME_CSV, parse_dates=["data"])
    f = f[f["linea"] == N]
    return f if tipo is None else f[f["tipo"] == tipo].set_index("data")


def _quota(g):
    return g["quota"].str.split("=").str[1].astype(float)


def test_versione_fissata():
    assert A.V116 == {N: "V5"} and A.INIZIO_116 == PARTENZA and A.DECISIONE_116 == pd.Timestamp("2026-12-17")
    assert P116.LAG == 2 and P116.FINESTRA == 504 and P116.PRESTITO == 0.03 and P116.SCARTO == 0.0002 and P116.TASSA_SEC == 20.60e-6
    s = pd.DataFrame({"D50": [True, True, False, False], "D20": False, "G20": [False, True, False, True], "dD": False, "valido": True})
    assert list(P116.bersagli(s)["V5"]) == [1.25, 0.5, 1.0, 0.5]                     # 125% se non G20 e D50, 50% se G20, 100% altrimenti
    assert A.FONTI[N] == ("SPY_116", "DIX") and "DTB3" not in A.FONTI[N]


def test_parita_prova116():
    """Sui dati di sviluppo della prova (DIX salvato, SPY di Alpaca e DTB3 fino al 31/12/2024), partendo dal 4/1/2016 come la prova: stesse
    quote di posizioni.csv e stessi rendimenti netti di rendimenti_giornalieri.csv (colonna V5)."""
    if not (dc.DATI / "alpaca_SPY_1Day_2015-01-01_2024-12-31_all.csv.gz").exists() or not (P116.DATI / "DIX_raw.csv").exists():
        pytest.skip("dati della prova 116 assenti")
    spy, dix = P116.carica_spy(), P116.carica_dix()
    assert spy.index[-1] <= vault.FINE_SVILUPPO and dix.index[-1] <= vault.FINE_SVILUPPO
    df, attesa = A.linea_116(spy, dix, CT._leggi(), pd.Timestamp(P116.INIZIO))
    rif = pd.read_csv(P116.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)["V5"]
    pos = pd.read_csv(P116.RIS / "posizioni.csv", index_col=0, parse_dates=True)["V5_quota"]
    assert attesa is None and len(df) == len(rif) == len(pos) == 2264 and (df.index == rif.index).all()
    assert np.abs(df["netto"].to_numpy() - rif.to_numpy()).max() < 1e-12
    assert (df["quota"].to_numpy() == pos.to_numpy()).all()


def test_quote_uguali_al_periodo_chiuso():
    """Con la stessa funzione della linea (quote_116) e il DIX scaricato dalla prova il 20/12/2026, le quote dei 488 giorni dal 2/1/2025
    all'11/12/2026 sono quelle della serie salvata del periodo chiuso (chiuso_2025_2026_serie_completa.csv, colonna quota). Solo segnali,
    nessun rendimento; il periodo chiuso della 116 e' aperto (vault.aperta)."""
    f = P116.RIS / "chiuso_2025_2026_serie_completa.csv"
    if not f.exists() or not (P116.DATI / "DIX_raw.csv").exists():
        pytest.skip("serie del periodo chiuso della prova 116 assente")
    assert vault.aperta(116)
    salvata = pd.read_csv(f, index_col=0, parse_dates=True)
    dix = pd.read_csv(P116.DATI / "DIX_raw.csv", index_col=0, parse_dates=True)
    qq, _ = A.quote_116(dix, salvata.index)
    assert len(qq) == len(salvata) == 488 and qq["pronta"].all()
    assert (qq["quota"].to_numpy() == salvata["quota"].to_numpy()).all()
    assert set(qq["quota"]) == {0.5, 1.0, 1.25}
    righe = list(dix.index)
    assert all(righe.index(d) - righe.index(x) == 2 for d, x in qq["fonte"].items())   # la riga del DIX che decide: due righe prima


def test_guardia_e_controllo():
    m = A.prepara(_dati(), _ora("2027-01-15"))
    with pytest.raises(vault.PeriodoChiuso):
        A.linea_116(m["SPY_116"], m["DIX"], m["DTB3"], pd.Timestamp("2026-12-18"))
    with pytest.raises(vault.PeriodoChiuso):
        A.controlla_righe([{"data": "2026-12-18", "linea": N, "tipo": "giorno"}])
    A.controlla_righe([{"data": "2026-12-21", "linea": N, "tipo": "partenza"}])


def test_partenza_e_ordine_a_t_piu_2(tmp_path):
    dati = _dati()
    A.aggiorna(dati, tmp_path, _ora("2027-01-15"))
    f = _righe(tmp_path)
    p = f[f["tipo"] == "partenza"]
    assert len(p) == 1 and p["data"].iloc[0] == PARTENZA and p["valore"].iloc[0] == 100 and f["data"].min() == PARTENZA
    g = _righe(tmp_path, "giorno")
    assert g.index.min() == PARTENZA and len(g) == 18
    assert np.isclose(g["valore"].iloc[-1], 100 * np.prod(1 + g["rendimento_netto"]), rtol=1e-6)
    # la quota di ogni giorno e' quella della riga del DIX di due giorni di borsa prima (contata qui sulle righe, senza sul_calendario)
    dix = dati["DIX"]
    s = P116.segnali(dix["dix"].to_numpy(float), dix["gex"].to_numpy(float))
    s.index = dix.index
    tg = P116.bersagli(s)["V5"]
    w = _quota(g)
    righe = list(dix.index)
    assert all(w[d] == tg.iloc[righe.index(d) - 2] for d in g.index)
    assert tg[A.DECISIONE_116] == w[PARTENZA] and set(w) == {0.5, 1.0, 1.25}
    # il primo giorno parte dai contanti e compra all'apertura: costo = quota x 0,02%; poi ogni apertura si riporta alla quota (come la prova):
    # costo quando la quota cambia, piccolo con la quota ferma a 50% o 125% (la posizione si sposta con i prezzi), zero con la quota ferma a 100%
    assert np.isclose(g["costi"].iloc[0], w.iloc[0] * P116.SCARTO, rtol=1e-6)
    cambi = w.diff().fillna(1.0) != 0
    assert (g.loc[cambi, "costi"] > 0).all() and (g.loc[~cambi & (w == 1), "costi"] == 0).all() and (g.loc[~cambi, "costi"] < 2e-5).all()


def test_oggi_nessuna_riga(tmp_path):
    """Domenica 20/12 e il 21/12 prima che la barra di Alpaca sia intera (16:31): nessuna riga, lo stato dice «in attesa della prima chiusura»
    con la quota del primo giorno gia' decisa dal DIX del 17/12."""
    dati = _dati()
    for ora in (_ora("2026-12-20", 12, 0), _ora("2026-12-21", 16, 25)):
        out = A.aggiorna(dati, tmp_path, ora)
        assert not len(_righe(tmp_path)) and out["info"][N]["stato"] == "attesa"
        assert "116-DIX-GEX: **in attesa della prima chiusura**" in out["stato"] and "dal DIX del 2026-12-17" in out["stato"]
        assert "2026-12-21: SPY" in out["stato"] and len(out["stato"].splitlines()) <= 30
    out = A.aggiorna(dati, tmp_path, _ora("2026-12-21", 16, 35))
    g = _righe(tmp_path, "giorno")
    assert list(g.index) == [PARTENZA] and out["info"][N]["stato"] == "ok"
    assert "116-DIX-GEX: 2026-12-21: quota SPY" in out["stato"] and "| 116-DIX-GEX |" in out["stato"]


def _confronta(a, b):
    """Le righe della 116 nei due file sono le stesse (il valore entro gli arrotondamenti del file: continua dal valore scritto)."""
    x, y = (_righe(c).sort_values(["data", "tipo"]).reset_index(drop=True) for c in (a, b))
    pd.testing.assert_frame_equal(x, y)


def test_attende_il_dix_e_il_dtb3(tmp_path):
    """Senza la riga del DIX che decide un giorno, o senza il DTB3 in un giorno con la quota sotto 1, quel giorno e i seguenti aspettano;
    quando arrivano, il file continua uguale a un calcolo fatto tutto insieme. Con la quota da 1 in su il DTB3 non serve."""
    dati = _dati()
    tutto = tmp_path / "tutto"
    tutto.mkdir()
    A.aggiorna(dati, tutto, _ora("2027-01-15"))
    g = _righe(tutto, "giorno")
    w = _quota(g)
    corto = dict(dati)
    corto["DIX"] = dati["DIX"][dati["DIX"].index <= "2027-01-05"]            # la riga del 6/1 decide l'8/1
    a = tmp_path / "a"
    a.mkdir()
    out = A.aggiorna(corto, a, _ora("2027-01-15"))
    assert _righe(a, "giorno").index.max() == pd.Timestamp("2027-01-07") and "manca ancora la riga del DIX del 2027-01-06" in out["stato"]
    A.aggiorna(dati, a, _ora("2027-01-15"))
    _confronta(a, tutto)
    primo = w[w < 1].index.min()                                              # il primo giorno al 50%
    corto = dict(dati)
    corto["DTB3"] = dati["DTB3"][dati["DTB3"].index < primo - pd.Timedelta(days=3)]
    b = tmp_path / "b"
    b.mkdir()
    out = A.aggiorna(corto, b, _ora("2027-01-15"))
    assert _righe(b, "giorno").index.max() < primo and "manca il tasso DTB3" in out["stato"] and N not in out["ferme"]
    assert _righe(b, "giorno").index.max() == g.index[g.index.get_loc(primo) - 1]
    A.aggiorna(dati, b, _ora("2027-01-15"))
    _confronta(b, tutto)
    senza = {k: v for k, v in dati.items() if k != "DTB3"}                    # nessun DTB3: i giorni da 1 in su si scrivono uguali
    c = tmp_path / "c"
    c.mkdir()
    A.aggiorna(senza, c, _ora("2027-01-15"))
    gc = _righe(c, "giorno")
    assert len(gc) == g.index.get_loc(primo) and np.array_equal(gc["rendimento_netto"].to_numpy(), g["rendimento_netto"].iloc[:len(gc)].to_numpy())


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
    _confronta(altro, tmp_path)


class _Risposta:
    def __init__(self, testo):
        self.text = testo

    def raise_for_status(self):
        pass


def test_file_dix_controllato(monkeypatch):
    buono = "date,price,dix,gex\n2026-12-17,7196.6,0.43,3.1e9\n2026-12-18,7301.3,0.47,8.5e9\n"
    monkeypatch.setattr(A.requests, "get", lambda *a, **k: _Risposta(buono))
    d = A._dix()
    assert list(d.index) == [pd.Timestamp("2026-12-17"), pd.Timestamp("2026-12-18")] and d["gex"].iloc[-1] == 8.5e9
    for cattivo in (buono + "2026-12-18,7301.3,0.47,8.5e9\n", buono.replace("0.47", ""), "date,price,dix\n2026-12-18,1,0.4\n"):
        monkeypatch.setattr(A.requests, "get", lambda *a, t=cattivo, **k: _Risposta(t))
        with pytest.raises(RuntimeError, match="DIX"):
            A._dix()
