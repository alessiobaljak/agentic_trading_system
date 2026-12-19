"""Prova 115: i controlli chiesti dalle regole."""
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pytest
from stock.ricerca.prova_115 import prova as P


@pytest.fixture(scope="module")
def d():
    return P.carica()


def test_v4_solo_dati_noti_alle_13_e_ordine_dopo(d):
    a = d.aste[~d.aste["festivo"] & d.aste["anni"].isin(P.LUNGHE)]
    assert (a["media8"].notna() | a["debole"].eq(False)).all()
    for r in a[a["debole"]].head(20).itertuples():
        assert r.bid_to_cover_ratio < r.media8
    # il segnale di t non cambia se si cambiano i rapporti delle aste dopo t
    b = d.aste.copy(); k = b.index[b["anni"] == 10][30]
    r0 = b.loc[b["anni"] == 10, "bid_to_cover_ratio"].astype(float).copy()
    r1 = r0.copy(); r1.loc[r1.index > k] = 99.0
    assert r0.shift(1).rolling(8).mean().loc[k] == r1.shift(1).rolling(8).mean().loc[k]
    # ordine: entrata all'apertura di t+1, cioe' dopo la chiusura di t (confine 2t+2)
    for r in a[a["debole"]].head(30).itertuples():
        w = [x for x in P.f_v4(d) if x[1] == 2 * (r.t + 1) + 1]
        assert w and all(x[1] >= 2 * r.t + 2 and x[2] == 2 * (r.t + 3) + 2 for x in w)


def test_media_rapporto_usa_le_8_aste_prima(d):
    a = d.aste
    for anni in (10, 30):
        g = a[a["anni"] == anni].reset_index(drop=True)
        b = g["bid_to_cover_ratio"].astype(float)
        for i in (8, 20, 50):
            assert abs(g.loc[i, "media8"] - b.iloc[i - 8:i].mean()) < 1e-12
        assert pd.isna(g.loc[7, "media8"])


def test_v5_solo_settimane_uscite_e_ordine_all_apertura_del_venerdi(d):
    z = d.pos
    for dt, r in z[z["z"] > 1].head(60).iterrows():
        assert r["uscita"] == dt + pd.Timedelta(days=8) and r["venerdi"].weekday() == 4
    for f, b0, b1, s in P.taglia_finestre(d, P.f_v5(d)):
        assert b0 % 2 == 1 and b1 % 2 == 1 and b1 - b0 == 10 and f == "IEF"
        assert d.idx[(b0 - 1) // 2].weekday() in (4, 0)       # venerdi' (o lunedi' se il venerdi' era festa)
    # la z di una settimana non cambia se cambiano le settimane dopo
    s = z["pos"].copy(); i = 100
    z1 = (s.iloc[i] - s.iloc[i - 52:i].mean()) / s.iloc[i - 52:i].std(ddof=1)
    s2 = s.copy(); s2.iloc[i + 1:] = 0
    z2 = (s2.iloc[i] - s2.iloc[i - 52:i].mean()) / s2.iloc[i - 52:i].std(ddof=1)
    assert z1 == z2 and abs(z1 - z["z"].iloc[i]) < 1e-9
    # la prima entrata e' dopo il giovedi' di uscita
    for dt, r in z[z["z"] > 1].iterrows():
        e = d.idx.searchsorted(r["venerdi"])
        if e < d.n: assert d.idx[e] >= r["uscita"] + pd.Timedelta(days=1)


def test_fondi_giusti_per_durata(d):
    assert P.FONDO_DI == {2: "SHY", 3: "SHY", 5: "IEI", 7: "IEI", 10: "IEF", 20: "TLT", 30: "TLT"}
    for r in d.aste.itertuples():
        assert r.fondo == P.FONDO_DI[r.anni]
    assert P.termine_in_anni("9-Year 10-Month") == 10 and P.termine_in_anni("29-Year 11-Month") == 30
    assert P.termine_in_anni("1-Year 11-Month") == 2 and P.termine_in_anni("19-Year 10-Month") == 20
    assert {w[0] for w in P.f_v1(d, P.LUNGHE)} == {"IEF", "TLT"}


def _finto(R, n):
    return SimpleNamespace(n=n, n0=0, R=R, cont=pd.Series(0.0, index=range(n)), idx=pd.RangeIndex(n))


def test_conti_mai_sotto_zero_e_chiusura_forzata():
    n = 12; R = np.zeros((4, 2 * n))
    R[0, 2 * 3 + 1] = 0.60                                # corto: il fondo sale del 60% in un giorno -> margine violato (30% del corto)
    d = _finto(R, n)
    fin = [("SHY", 2 * 1 + 2, 2 * 9 + 2, -1)]
    x = P.simula(d, fin)
    assert x.attrs["forzate"] == 1
    assert (1 + x).prod() > 0
    eq = (1 + x).cumprod(); assert (eq >= 0).all()
    # dopo la chiusura forzata niente posizione fino alla fine della finestra: giorni 5-8 senza rendimento di fondo (R=0 comunque), costo solo alla chiusura
    # fondo che crolla a -100% mentre lungo: conto a zero e resta a zero
    R2 = np.zeros((4, 2 * n)); R2[0, 2 * 3 + 1] = -1.0
    x2 = P.simula(_finto(R2, n), [("SHY", 2 * 1 + 2, 2 * 9 + 2, +1)])
    assert (1 + x2).cumprod().iloc[-1] == 0 or (1 + x2).cumprod().iloc[-1] < 1e-6
    assert ((1 + x2).cumprod() >= 0).all()


def test_nessun_dato_dal_2025(d):
    lim = pd.Timestamp("2024-12-31")
    assert d.idx.max() <= lim and d.aste["auction_date"].max() <= lim and d.pos.index.max() <= lim
    x = P.simula(d, P.taglia_finestre(d, P.f_v1(d)))
    assert x.index.max() <= lim
    for w in P.taglia_finestre(d, P.f_v1(d)):
        assert w[2] <= 2 * d.n


def test_seme_115_e_riproducibile(d):
    assert P.SEME == 115
    a = P.f_v7(d, np.random.default_rng(P.SEME)); b = P.f_v7(d, np.random.default_rng(P.SEME))
    assert a == b
    base = P.f_v1(d, P.LUNGHE)
    assert len(a) == len(base) and [w[0] for w in a] == [w[0] for w in base]
    assert all(w[2] - w[1] == 6 for w in a)
    assert all((w[1] - 2) // 2 not in d.giorni_con_asta for w in a)


def test_finestre_v6_spostate_di_10_giorni(d):
    v3, v6 = P.f_v1(d, P.LUNGHE), P.f_v6(d)
    assert len(v3) == len(v6)
    for a, b in zip(v3, v6):
        assert b[0] == a[0] and b[1] - a[1] == 20 and b[2] - a[2] == 20      # 20 pezzi = 10 giorni di borsa
