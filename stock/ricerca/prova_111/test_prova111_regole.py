"""Prova 111: i controlli chiesti dalle regole."""
import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca import dati_comuni as DC
from stock.ricerca.prova_111 import prova as P


def _panel(n=420, k=6, seme=3):
    rng = np.random.default_rng(seme)
    idx = pd.bdate_range("2015-01-02", periods=n)
    C = 50 * np.cumprod(1 + rng.normal(0.001, 0.015, (n, k)), axis=0)
    return idx, C, C * 1.01, C * 0.99


def test_segnale_non_usa_dati_dopo_la_chiusura_del_giorno_segnale():
    idx, C, H, L = _panel()
    j = 300
    a = P.calcola_segnale(C, H, L, j, 90, 100)
    C2, H2, L2 = C.copy(), H.copy(), L.copy()
    C2[j + 1:] *= 7; H2[j + 1:] *= 7; L2[j + 1:] *= 7
    b = P.calcola_segnale(C2, H2, L2, j, 90, 100)
    for k in ("S", "ok", "atr"):
        assert np.array_equal(np.nan_to_num(a[k]), np.nan_to_num(b[k]))


def test_ordine_all_apertura_di_mercoledi_con_segnale_il_giorno_prima():
    idx = pd.bdate_range("2016-01-04", "2016-12-30")
    for j, i in P.giorni_ordine(idx):
        assert idx[i].weekday() >= 2 and i == j + 1
        assert idx[j].weekday() in (1, 2)
    festa = idx.drop(pd.Timestamp("2016-03-02"))        # mercoledi di festa: si ordina il giovedi
    o = [(festa[j], festa[i]) for j, i in P.giorni_ordine(festa)]
    assert (pd.Timestamp("2016-03-01"), pd.Timestamp("2016-03-03")) in o


def test_negli_scambi_il_prezzo_e_l_apertura_del_giorno_ordine():
    P_ = P.carica_pannello(); spy = P.carica_spy()
    p = P.prepara(P_, spy, P.carica_universo(list(P_["Close"].columns), P_["Close"].index))
    c = pd.Series(0.0, index=spy.index)
    log = []
    P.simula(p, P.VARIANTI["V1"], c, log=log)
    ordini = {p.idx[i] for _, i in p.ordini}
    assert len(log) > 100
    pos = {s: k for k, s in enumerate(p.simboli)}
    for d, s, lato, px in log[:400]:
        assert d in ordini and d.weekday() >= 2
        assert abs(px - p.OF[p.idx.get_loc(d), pos[s]]) < 1e-9


def test_media_200_di_spy_non_usa_il_giorno_dell_ordine():
    spy = P.carica_spy()["Adj Close"]
    f = P.filtro_indice(spy)
    t = spy.index[1000]
    s2 = spy.copy(); s2.iloc[1001:] *= 5
    assert P.filtro_indice(s2).loc[t] == f.loc[t]


def test_nessun_fondo_quotato_nell_universo():
    u = DC.universo_mensile(500)
    assert not set(u["simbolo"]) & set(DC.FONDI)
    nomi = DC.elenco_titoli().set_index("simbolo")["nome"].astype(str)
    assert not nomi.reindex(sorted(set(u["simbolo"]))).str.contains(r"\bETF\b|\bETN\b|iShares|SPDR|ProShares|Direxion|\b[23]X\b", case=False, regex=True).any()


def test_nessun_dato_dal_2025():
    P_ = P.carica_pannello()
    assert P_["Close"].index.max() <= vault.FINE_SVILUPPO
    vault.controlla_serie(P_["Close"])


def test_seme_111_e_riproducibile():
    assert P.SEME == 111
    a = np.random.default_rng(np.random.SeedSequence(P.SEME).spawn(2)[0]).integers(0, 10**6, 5)
    b = np.random.default_rng(np.random.SeedSequence(P.SEME).spawn(2)[0]).integers(0, 10**6, 5)
    assert (a == b).all()


def test_somma_dei_pesi_non_supera_il_100_per_cento():
    P_ = P.carica_pannello(); spy = P.carica_spy()
    p = P.prepara(P_, spy, P.carica_universo(list(P_["Close"].columns), P_["Close"].index))
    c = pd.Series(0.0, index=spy.index)
    for v in ("V1", "V4", "V6"):
        _, st = P.simula(p, P.VARIANTI[v], c)
        assert st["max_somma_pesi"] <= 1.0 + 1e-9
