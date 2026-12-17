"""Prove delle regole della prova 94 (dati finti, tranne l'ultima: il caricatore vero).  python3 -m pytest stock/ricerca/prova_094 -q"""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_094 import prova as P


def finto(n=40, ng=12, np_=12, seme=3):
    """Due settori (101 e 102) piu' altri sei, ognuno con 2 grandi e 2 piccole; prezzi a caso."""
    rng = np.random.default_rng(seme)
    nc = ng + np_
    cal = pd.bdate_range("2020-01-06", periods=n)
    Cn = 100 * np.cumprod(1 + rng.normal(0, 0.01, (n, nc + 1)), axis=0)
    O = Cn * (1 + rng.normal(0, 0.002, Cn.shape))
    secs = np.array([101, 102, 103, 104, 105, 106])
    grandi = {int(s): np.array([2 * i, 2 * i + 1]) for i, s in enumerate(secs)}
    piccole = {int(s): np.array([ng + 2 * i, ng + 2 * i + 1]) for i, s in enumerate(secs)}
    bigs = np.arange(ng)
    B = np.array([[1.0 if b in grandi[int(s)] else 0.0 for b in bigs] for s in secs])
    mese = pd.Timestamp("2020-01-01")
    d = dict(cal=cal, n=n, spy=nc, Cn=Cn, O=O, CF=Cn.copy(), simboli=[f"S{i}" for i in range(nc)] + ["__SPY__"],
             mese_riga=pd.PeriodIndex(cal, freq="M").to_timestamp(), vendibile=np.ones(nc + 1, bool),
             mesi={mese: {"secs": secs, "bigs": bigs, "B": B, "picc": piccole, "gran": grandi, "n_grandi": ng, "n_piccole": np_},
                   pd.Timestamp("2020-02-01"): {"secs": secs, "bigs": bigs, "B": B, "picc": piccole, "gran": grandi, "n_grandi": ng, "n_piccole": np_}})
    prev = np.vstack([np.full((1, nc + 1), np.nan), Cn[:-1]])
    d["RET"] = np.nan_to_num(Cn / prev - 1); d["ENTRY"] = np.nan_to_num(Cn / O - 1); d["RETN"] = Cn / prev - 1
    d["date"] = cal.to_numpy("datetime64[D]")
    return P.Mondo(finto=d), grandi, piccole


def test_le_grandi_non_entrano():
    M, grandi, piccole = finto()
    per = P.periodi_variante(M, "V1")
    assert per
    tutte_grandi = set(np.concatenate(list(grandi.values())).tolist())
    for a, b, cols, w in per:
        assert not (set(cols.tolist()) & tutte_grandi)
        assert set(cols.tolist()) <= set(np.concatenate(list(piccole.values())).tolist())
        assert abs(w[w > 0].sum() - 0.5) < 1e-9 and abs(w[w < 0].sum() + 0.5) < 1e-9      # 50% lungo, 50% corto


def test_il_segnale_usa_solo_la_chiusura_del_giorno():
    M, _, _ = finto()
    t = 9
    me, secs, G = P.segnale_G(M, t, 4)
    M2, _, _ = finto()
    M2.Cn[t + 1:] *= 5.0                              # prezzi dopo t cambiati: G non cambia
    M2.Cn[:, :12] = np.where(np.arange(M2.n)[:, None] > t, M2.Cn[:, :12] * 3, M2.Cn[:, :12])
    me2, secs2, G2 = P.segnale_G(M2, t, 4)
    assert np.allclose(G, G2) and (secs == secs2).all()
    # e l'entrata e' dopo il segnale
    for a, b, cols, w in P.periodi_variante(M, "V1"):
        assert a > 0 and b >= a


def test_entrata_dopo_il_segnale_settimana():
    M, _, _ = finto()
    we = P.fine_settimana(M.cal)
    per = P.periodi_variante(M, "V1")
    assert all(p[0] in set((we + 1).tolist()) for p in per)         # si entra il giorno dopo l'ultimo giorno della settimana


def test_universo_mese_prima():
    # il rango dell'universo viene da dati_comuni.universo_mensile: i dollari del mese PRIMA (mese M = primo giorno del mese dopo)
    import inspect
    from stock.ricerca import dati_comuni as dc
    src = inspect.getsource(dc.universo_mensile)
    assert "(m + 1).to_timestamp()" in src and "mese PRIMA" in src


def test_gamba_corta_solo_vendibili():
    M, _, piccole = finto()
    M.vendibile[:] = False
    cols, w = P.pesi_gamba(M, 5, list(piccole[101]), corto=True)
    assert len(cols) == 0
    cols, w = P.pesi_gamba(M, 5, list(piccole[101]), corto=False)
    assert len(cols) == 2 and abs(w.sum() - 0.5) < 1e-9


def test_carry_senza_costo():
    M, _, piccole = finto()
    c = np.zeros(M.n)
    cols = np.array(piccole[101], int)
    w = np.array([0.25, 0.25])
    s1 = P.simula(M, [(1, 5, cols, w)], c)
    s2 = P.simula(M, [(1, 5, cols, w), (6, 10, cols, w)], c)
    # il secondo periodo con le stesse posizioni non ha costi di entrata ne' di uscita in piu' (solo quelli finali spostati)
    assert abs(s2["costo"].sum() - s1["costo"].sum()) < 1e-12


def test_seme_7_ripetibile():
    M, _, _ = finto()
    def draw(seed):
        r = np.random.default_rng(seed)
        return [tuple(p[2].tolist()) for p in P.periodi_variante(M, "V1", perm=r)]
    assert draw(P.SEME) == draw(P.SEME)
    assert P.SEME == 7 and P.N_CASO == 1000


def test_nessun_dato_dal_2025():
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(pd.Series([1.0], index=pd.DatetimeIndex(["2025-01-02"])))
    ser = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True) if (P.RIS / "rendimenti_giornalieri.csv").exists() else None
    if ser is not None:
        assert ser.index.max() <= vault.FINE_SVILUPPO
