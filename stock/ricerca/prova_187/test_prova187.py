"""Prova 187: controlli piccoli sui gemelli. python3 -m pytest stock/ricerca/prova_187/test_prova187.py -q"""
import numpy as np, pandas as pd, pytest
from stock.ricerca.prova_187 import gemelli as G

FATTI = (G.D / "gemelli_partenza.parquet").exists()


def test_parole_troppo_comuni_tolte_e_vettori_lunghi_uno():
    d = pd.DataFrame({"parole": [np.array(x, "uint32").tobytes() for x in ([1, 2, 3], [1, 2, 3], [1, 4], [1, 5], [1, 6], [1, 7], [1, 8], [1, 9])]})
    V, pieno = G.vettori(G.matrice(d), np.arange(8), np.arange(8)); C = (V @ V.T).toarray()
    assert pieno.all() and C[0, 1] == pytest.approx(1) and C[0, 2] == 0                    # la parola 1 (in tutti) non conta
    assert np.allclose(np.diag(C), 1)


def test_scelta_gemelli_settore_minimo_cinque():
    n = 40; C = np.zeros((n, n), "float32"); ciks = np.arange(n)
    for j in range(1, 7): C[0, j] = C[j, 0] = .5 + j / 100                               # 6 simili alla società 0
    C[0, 7] = C[7, 0] = .9                                                                 # stesso settore: non conta
    sett = {i: "20" for i in range(n)}; sett[0] = sett[7] = "10"
    soglia, _, gem = G.scegli(C, ciks, sett)
    assert [j for j, _ in gem[0]] == [6, 5, 4, 3, 2, 1] and gem[1] == []
    sett[5] = sett[6] = "10"; assert G.scegli(C, ciks, sett)[2][0] == []                  # ne restano 4: nessun segnale


@pytest.mark.skipif(not FATTI, reason="gemelli non calcolati")
def test_liste_vere():
    E = pd.read_parquet(G.D / "gemelli_partenza.parquet"); sett = G.settori()
    k = E.groupby(["mese", "cik"]).size(); assert k.min() >= G.MIN_G and k.max() <= G.MAX_G
    assert (E.cik.map(sett) != E.gemello.map(sett)).all() and (E.cik != E.gemello).all()
    # coseno rifatto a mano (insiemi) per i primi 5 gemelli di JPMorgan (cik 19617) a fine 2019
    T = G.documenti(); taglio = pd.Timestamp("2019-12-31 15:30"); T = T[(T.n > 0) & (T.t <= taglio)]; f = T[T.t > taglio - pd.Timedelta(days=365)]
    parole = lambda b: set(np.frombuffer(b, "uint32").tolist())
    from collections import Counter
    df = Counter(w for b in f.parole for w in parole(b)); comuni = {w for w, n in df.items() if n > .25 * len(f)}
    ultimo = T.drop_duplicates("cik", keep="last").set_index("cik").parole
    a = parole(ultimo[19617]) - comuni; L = E[(E.mese == "2019-12") & (E.cik == 19617)].head(5); assert len(L) == 5
    for x in L.itertuples():
        b = parole(ultimo[x.gemello]) - comuni
        assert len(a & b) / (len(a) * len(b)) ** .5 == pytest.approx(x.coseno, abs=1e-5)
