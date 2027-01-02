"""La linea 350 del paper: stessa regola e stesso conto della prova (stock/ricerca/prova_350/conto.py)."""
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.paper import notte_350 as N
from stock.paper import ordine

RADICE = Path(__file__).resolve().parents[2]
TAVOLA = RADICE / "stock" / "ricerca" / "dati" / "p176d" / "tavola.parquet"


def _vix(ultimo=40.0, fine="2027-01-01"):
    g = pd.bdate_range("2000-01-03", fine)
    v = pd.Series(20.0, index=g)
    v.iloc[-1] = ultimo
    return v


def test_la_somma_usa_solo_il_vix_di_prima():
    g = pd.Timestamp("2027-01-04")
    assert N.somma(_vix(30.0), g) == (1.5, pd.Timestamp("2027-01-01"))
    assert N.somma(_vix(90.0), g)[0] == 1.9 and N.somma(_vix(10.0), g)[0] == 1.0
    dentro = _vix(30.0, "2027-01-05")                                    # il VIX di g e di dopo non conta
    dentro.loc["2027-01-04":] = 90.0
    assert N.somma(dentro, g)[0] == 1.0
    with pytest.raises(ValueError):
        N.somma(_vix(30.0, "2026-12-28"), g)                              # troppo vecchio


def _notte(g="2027-01-04"):
    s = [f"A{i}" for i in range(50)]
    return pd.DataFrame({"g": pd.Timestamp(g), "dopo": pd.Timestamp(g) + pd.Timedelta(days=1), "sim": s, "lato": [1] * 25 + [-1] * 25, "P1": 50.0, "ch": 50.0,
                         "y": [0.01] * 25 + [-0.01] * 25, "giorni": 1})


def test_una_notte_a_mano():
    r = N.conto_notte(_notte(), 1.5, 0.0, 0.0)                            # 1,5 x 200 / 50,5 = 5 azioni a titolo
    azioni = 5 * 50
    assert r["netto"] == pytest.approx((azioni * 50 * 0.01 - 2 * 0.0043 * azioni - 0.000166 * azioni) / 1e4) and r["investito"] == pytest.approx(azioni * 50 / 1e4)
    assert r["comprati"] == r["venduti"] == 25


def test_il_giro_scrive_e_recupera(tmp_path, monkeypatch):
    for a in ("F_TITOLI", "F_NOTTI", "F_PAGINA"):
        monkeypatch.setattr(N, a, tmp_path / getattr(N, a).name)
    monkeypatch.setattr(ordine, "controlla", lambda *a, **k: None)
    W = _notte().assign(V2=np.arange(50.0), giu=0.0)
    monkeypatch.setattr(N, "titoli", lambda W, dopo, pos: W[N.COLONNE])
    N.main(None, None, vix=_vix())
    assert pd.read_csv(tmp_path / "paper_350.csv").tipo.tolist() == ["partenza"]
    with pytest.raises(ValueError):
        N.main(W, {}, vix=_vix(30.0, "2026-12-20"))                       # senza il VIX la notte resta da fare, ma i titoli sono salvati
    assert len(pd.read_csv(tmp_path / "notte_350_titoli.csv")) == 50 and not (tmp_path / "notte_350.csv").exists()
    N.main(None, None, vix=_vix(30.0))
    N.main(W, {}, vix=_vix(30.0))                                         # rifatto: nessun doppione
    n, p = pd.read_csv(tmp_path / "notte_350.csv"), pd.read_csv(tmp_path / "paper_350.csv")
    assert len(n) == 1 and n.m[0] == 1.5 and p.tipo.tolist() == ["partenza", "giorno"] and p.data[1] == "2027-01-05"
    assert p.valore[1] == pytest.approx(100 * (1 + n.netto[0]), abs=1e-5)


def test_la_linea_ha_fatto_il_percorso():
    assert ordine.PROVA["350-notte-paura"] == 350 and ordine.passata(350)
    ordine.controlla({"350-notte-paura"})


@pytest.mark.skipif(not TAVOLA.exists(), reason="la tavola della ricerca non c'è")
def test_uguale_alla_prova_notte_per_notte():
    """In un processo a parte, perché conto.py blocca la rete. 60 notti sparse del 2018-2024: stessi titoli, stessa somma, stesso netto."""
    codice = """
import numpy as np, pandas as pd
from stock.ricerca.prova_350 import conto as C
from stock.ricerca.prova_172 import prova as Q
from stock.paper import notte_350 as N
f, d = C.prepara()
m, _ = C.somme(d["cal"])
x, _ = C.conto(d, m["V0"])
v = pd.read_csv(C.DATI / "p34_yahoo_VIX.csv", parse_dates=["Date"]).set_index("Date").Close.dropna()
W = C.B.pronta(C.B.tavola())
N.INIZIO = pd.Timestamp("2018-01-01")
t = N.titoli(W, {}, Q.posizioni)
assert len(t) == len(f) and (t.sort_values(["g", "sim"])[["sim", "lato"]].to_numpy() == f.sort_values(["g", "sim"])[["sim", "lato"]].to_numpy()).all()
scarti = []
for i in np.linspace(0, len(d["cal"]) - 1, 60).astype(int):
    g = d["cal"][i]
    k, _ = N.somma(v, g)
    assert abs(k - m["V0"][i]) < 1e-12
    scarti.append(N.conto_notte(t[t.g == g], k, Q.SEC, Q.PRESTITO)["netto"] + d["c"][i] * max(0, 1 - k / 2) - x.iloc[i])
print("SCARTO", max(abs(s) for s in scarti))
assert max(abs(s) for s in scarti) < 1e-12
"""
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", codice], cwd=RADICE, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0 and "SCARTO" in r.stdout, r.stdout[-500:] + r.stderr[-800:]
