"""Verifiche della prova 120 (lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_120.verifiche_prova120)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_118 import prova as P118
from stock.ricerca.prova_120 import prova as P, serie as S

_C = {}


def _pannello():
    if "p" not in _C:
        _C["p"], _C["spy"] = P.pannello(list(S.S20), "2024-12-31", piena=False)
    return _C["p"]


def test_controllo_leva1_20_su_20():
    d = pd.read_csv(P.RIS / "controllo_leva1.csv")
    assert len(d) == 20 and d["coincide"].all()


def test_pesi_somma_uno_tetto_e_ingresso_tardivo():
    p = _pannello()
    W = p.pesi("inv")
    assert np.allclose(W.sum(1), 1) and (W <= 0.25 + 1e-9).all()
    j55, j62 = p.nomi.index(55), p.nomi.index(62)
    prima62 = p.cal[p.reb] < pd.Timestamp("2019-01-14")
    assert (W[prima62, j62] == 0).all()
    prima55 = p.cal[p.reb] <= pd.Timestamp("2017-04-04")
    assert (W[prima55, j55] == 0).all()
    primo = np.flatnonzero(W[:, j62] > 0)[0]
    assert p.storia[primo, j62] >= 126 and p.cal[p.reb][primo] > pd.Timestamp("2019-01-14")
    assert np.allclose(p.pesi("uguali").sum(1), 1)


def test_nessuno_sguardo_avanti():
    """Cambiando i dati degli ultimi 100 giorni, tutto ciò che viene prima resta uguale (pesi, leva, conto)."""
    p = _pannello()
    a = p.simula(p.pesi("inv"), "vol")
    q = P.pannello(list(S.S20), "2024-12-31", piena=False)[0]
    q.conto[-100:] = q.conto[-100:] * 0.5 - 0.01
    b = q.simula(q.pesi("inv"), "vol")
    k = len(p.cal) - 100
    assert np.allclose(a["L"][:k], b["L"][:k]) and np.allclose(a["x"][:k], b["x"][:k])


def test_formula_come_la_118_su_giorni_a_caso():
    p = _pannello(); r = p.simula(p.pesi("inv"), "vol")
    gc = np.r_[1, np.diff(p.cal.values).astype("timedelta64[D]").astype(int)].astype(float)
    rng = np.random.default_rng(120)
    for t in rng.choice(np.arange(1, len(p.cal)), 5, replace=False):
        w = r["peso"][t]
        cas = float((w * p.cassa[t]).sum()); ins = float((w * p.ins[t]).sum())
        x = P118.rendimento(r["L"][t], r["L"][t - 1], r["rb"][t], cas, r["lunga"][t], ins, gc[t], "principale")
        assert abs(x - r["x"][t]) < 1e-12


def test_leva1_miscela_e_somma_pesata():
    p = _pannello(); r = p.simula(p.pesi("uguali"), "uno")
    assert np.allclose(r["L"], 1.0)
    ins = (r["peso"] * p.ins).sum(1)                      # la 116 (quota sopra 1): prestito 3% tolto e debito 6,75% rimesso, come la 118
    assert np.allclose(r["x"], r["rb"] + ins - r["debito"])
    assert r["debito"].max() < 1e-3


def test_118_sette_leva2_torna():
    S18, cal, c, spy, conto, lunga, lorda, cassa, inside = P118.carica()
    B2 = P118.base2(cal, c, conto, lunga, lorda, cassa, inside, S18)
    df, _, _ = P118.percorso(B2, "A")
    v = P118.valuta(df["x"], c, spy)
    assert abs(v["annuo_conto"] - 0.198) < 0.001 and abs(v["discesa_max"] + 0.246) < 0.001


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
