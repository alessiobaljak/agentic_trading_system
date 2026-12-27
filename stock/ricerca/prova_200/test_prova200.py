"""Test della prova 200: python3 -m pytest stock/ricerca/prova_200/test_prova200.py -q"""
import numpy as np, pandas as pd, pytest
from stock.ricerca.prova_200 import base as K, prova as P

pytestmark = pytest.mark.skipif(not (K.D / "barre").exists(), reason="mancano i dati in dati/p200")


@pytest.fixture(scope="module")
def T():
    return K.Tavola()


def test_dati_successivi_non_cambiano_gli_ordini(T):
    M = P.sedute_del_mese(T); t = M[70][-1]
    prima = P.ordini(T, [t], 0.02)[0]
    salva = {k: getattr(T, k).copy() for k in ("C", "V", "AP", "AQ", "med", "prima", "storia_prima")}
    T.C[t:] *= 0.5; T.V[t:] *= 9; T.AP[t + 1:] = 1.0; T.AQ[t + 1:] = 1e9
    T.prima = np.full_like(T.C, np.nan); T.prima[1:] = T.C[:-1]                  # rifatti dai dati cambiati
    T.med = pd.DataFrame(np.where(T.B, T.C * np.nan_to_num(T.V), 0.0)).rolling(60).median().shift(1).to_numpy()
    dopo = P.ordini(T, [t], 0.02)[0]
    for k, v in salva.items(): setattr(T, k, v)
    assert [x[:4] for x in prima] == [x[:4] for x in dopo] and len(prima) == 20


def test_ordine_eseguito_solo_sotto_il_limite_e_con_asta_grande(T):
    t = P.sedute_del_mese(T)[70][-1]; j = P.scelti(T, t)[0]; lim = P.limite(T, t, j, 0.02); q = int(500 // lim)
    ap, aq = T.AP[t, j], T.AQ[t, j]
    esiti = []
    for prezzo, quantita in ((lim - 0.01, 10 * q), (lim, 10 * q), (lim - 0.01, 10 * q - 1)):
        T.AP[t, j], T.AQ[t, j] = prezzo, quantita
        esiti.append(next(x[4] for x in P.ordini(T, [t], 0.02)[0] if x[1] == j))
    T.AP[t, j], T.AQ[t, j] = ap, aq
    assert esiti == [True, False, False]


def test_conto_senza_ordini_uguale_allo_spy_e_niente_dopo_il_2024(T):
    r = K.simula(T, {}, 10, None, None, None)[0]
    assert np.allclose(np.prod(1 + r.to_numpy()), T.spy[-1] / T.spy[T.i0 - 1])
    assert r.index.max().year == 2024 and T.cal.max().year == 2024


def test_cedola_abbassa_il_limite(T):
    t = P.sedute_del_mese(T)[70][-1]; j = P.scelti(T, t)[0]; d = T.DIV[t, j]
    T.DIV[t, j] = 0.0; a = P.limite(T, t, j, 0.02); T.DIV[t, j] = 0.5; b = P.limite(T, t, j, 0.02); T.DIV[t, j] = d
    assert b < a and abs((a - b) - 0.49) <= 0.011
