"""Il legame fra serie di prezzi e societa', senza rete e senza dati di casa."""
import numpy as np, pandas as pd
from stock.ricerca import legame as L

G = pd.bdate_range("2018-01-01", periods=600)


def _mondo():
    r = np.random.default_rng(1); C = pd.DataFrame({s: 50 * np.exp(np.cumsum(r.normal(0, .02, len(G)))) for s in ("META", "COR", "ALTRO")}, index=G); g = G[::15]
    op = pd.concat([pd.DataFrame({"cik": 1, "giorno": g, "prezzo": C.META[g] * 1.005}), pd.DataFrame({"cik": 2, "giorno": g, "prezzo": C.COR[g] * .995}), pd.DataFrame({"cik": 3, "giorno": g, "prezzo": 400.0})])
    m = pd.DataFrame([(d, 1, "FB") for d in g] + [(d, 2, "ABC") for d in g[:30]] + [(d, 2, "COR") for d in g[30:]] + [(d, 3, "COR") for d in g[:25]] + [(d, 4, "ALTRO") for d in g], columns=["data", "cik", "sim"])
    return op, C, m


def test_cambio_di_nome_e_simbolo_riusato():
    op, C, m = _mondo(); T = L.scegli(L.impronte(op, C), m); d = pd.DataFrame({"g": G, "sim": "META"}); assert (L.attacca(d, T).cik == 1).all()          # si chiamava FB: si riconosce dai prezzi
    c = L.attacca(pd.DataFrame({"g": G, "sim": "COR"}), T).cik; assert (c == 2).all()                                                                        # il vecchio proprietario del simbolo (3) non entra


def test_senza_operazioni_vale_il_simbolo_di_allora_e_scade():
    op, C, m = _mondo(); T = L.scegli(L.impronte(op, C), m); assert set(T.tipo[T.sim == "ALTRO"]) == {"simbolo"}
    fuori = pd.DataFrame({"g": [G[-1] + pd.Timedelta(700, "D"), G[300]], "sim": ["ALTRO", "NIENTE"]}); assert L.attacca(fuori, T).cik.isna().all()


def test_mai_due_societa_lo_stesso_giorno_e_ordine_delle_righe():
    op, C, m = _mondo(); T = L.scegli(L.impronte(op, C), m)
    for _, x in T.groupby("sim"): x = x.sort_values("da"); assert (x.da.iloc[1:].to_numpy() > x.a.iloc[:-1].to_numpy()).all()
    d = pd.DataFrame({"g": [G[5], G[2], G[9]], "sim": ["COR", "META", "ALTRO"]}, index=[7, 3, 9]); e = L.attacca(d, T); assert list(e.index) == [7, 3, 9] and list(e.cik) == [2, 1, 4]
