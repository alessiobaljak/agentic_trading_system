"""Test brevi della prova 196. Uso: python3 -m pytest stock/ricerca/prova_196/test_prova196.py -q (servono i dati in ricerca/dati/p196)."""
import joblib
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_196 import dati as P
from stock.ricerca.prova_196 import modello as M
from stock.ricerca.prova_196 import prova as K

pytestmark = pytest.mark.skipif(not (P.D / "punteggi.parquet").exists(), reason="mancano i dati della prova 196")


def test_i_dati_dal_giorno_della_decisione_non_cambiano_il_punteggio():
    """Si rovinano tutti i dati dal giorno g in poi (prezzi, volumi, amministratori, bilanci, scoperto): dati d'ingresso e punteggio restano identici.
    Il controllo di identità simbolo-società (AMBIGUITA 17) usa tutto il periodo per scelta: qui è tenuto fisso."""
    A = P.carica()
    g = pd.Timestamp("2022-06-30")
    A["u"] = A["u"][A["u"].g == g].reset_index(drop=True)
    cattive = pd.read_csv(P.D / "coppie_sbagliate.csv")
    quiet = lambda *a: None
    prima = P.costruisci(cattive=cattive, stampa=quiet, **A)
    rng = np.random.default_rng(1)
    B = dict(A)
    B["M"] = {}
    for k, x in A["M"].items():
        y = x.copy()
        dopo = y.index >= g
        y.loc[dopo] = y.loc[dopo] * rng.uniform(0.2, 5.0, (dopo.sum(), y.shape[1]))
        B["M"][k] = y
    s = A["s"].copy()
    s.loc[s.index >= g] *= rng.uniform(0.2, 5.0, ((s.index >= g).sum(), 2))
    B["s"] = s
    q = A["q"].copy()
    q.loc[q.index >= g - pd.Timedelta(days=1)] = 0.99          # FINRA si usa fino a g-2
    B["q"] = q
    ins = A["ins"].copy()
    g1 = A["s"].index[A["s"].index < g][-1]
    finti = ins[ins.deposito >= g1].assign(persona=lambda d: d.persona + 1)
    B["ins"] = pd.concat([ins, finti], ignore_index=True)
    F = A["F"].copy()
    tardi = F[F.accettato > g1 + pd.Timedelta(hours=16)].index
    F.loc[tardi, ["utile", "patrimonio", "attivita", "azioni"]] *= 3.0
    B["F"] = F
    dopo = P.costruisci(cattive=cattive, stampa=quiet, **B)
    assert list(prima.sim) == list(dopo.sim)
    for k in P.TUTTE:
        np.testing.assert_allclose(prima[k].to_numpy(float), dopo[k].to_numpy(float), rtol=1e-5, err_msg=k)
    assert not np.allclose(prima.y.to_numpy(float), dopo.y.to_numpy(float), equal_nan=True)      # il bersaglio invece cambia
    L = joblib.load(P.D / "modelli_tutto_2022.joblib")
    a, b = (M.punteggio(L, M.posti(z, P.TUTTE).to_numpy("float32")) for z in (prima, dopo))
    np.testing.assert_allclose(a, b)


def test_allenamento_finito_prima_e_niente_dal_2025():
    u = pd.read_parquet(P.D / "tavola.parquet", columns=["g", "g1", "fine_y", "accettato"])
    assert (u.g1 < u.g).all() and u.g.max() <= pd.Timestamp("2024-12-31") and u.fine_y.max() <= pd.Timestamp("2024-12-31")
    assert (u.accettato.dropna() <= u.g1[u.accettato.notna()] + pd.Timedelta(hours=16)).all()


def test_entrata_uscita_e_uscito_dalla_borsa():
    giorni = pd.bdate_range("2020-01-01", periods=4)
    ret = np.zeros((4, 3)); ret[1] = [0.10, 0.0, 0.0]
    d = dict(col=np.array([0, 1, 2]), top=np.ones(3, bool), grandi=np.ones(3, bool))
    punti = {0: np.array([3.0, 2.0, 1.0]), 2: np.array([2.0, 1.0, 3.0])}
    r = K.simula(giorni, ret, np.array([3, 3, 3]), np.zeros(4), {0: d, 2: d}, punti, n=1, uscita=2, w=1.0, spese=False)
    assert r["nuovi"] == [1, 0]                                   # il primo resta: è ancora fra i primi 2
    assert r["finale"] == pytest.approx(11_000)
    r = K.simula(giorni, ret, np.array([1, 3, 3]), np.zeros(4), {0: d}, punti, n=1, uscita=2, w=0.5, spese=False)
    assert r["usciti"] == 1 and r["finale"] == pytest.approx(10_500)
