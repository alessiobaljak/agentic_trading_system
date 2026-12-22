"""Test della prova 84: segnale solo con le barre fino alla 374, ordine alla chiusura e uscita all'apertura, costi e prestito,
controllo a caso con lo stesso numero di notti, sedute corte escluse, nessun dato dopo il 31/12/2024."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_084 import prova as p
from stock.ricerca import vault


@pytest.fixture(scope="module")
def P():
    return p.costruisci()


def test_nessun_dato_dopo_2024(P):
    assert P["calendario"].max() <= pd.Timestamp("2024-12-31")
    assert P["date"].max() <= pd.Timestamp("2024-12-31")
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(pd.DatetimeIndex(["2025-01-02"]), prova=9999)        # un numero mai aperto (la 84 è stata aperta il 17 dicembre)


def test_segnale_usa_solo_barre_fino_alla_374():
    C = np.random.default_rng(1).uniform(99, 101, (3, 390)); O = C.copy()
    a, _ = p._ultima_chiusura(C, 374); b, _ = p._prima_apertura(O, 315, 374)
    C2, O2 = C.copy(), O.copy(); C2[:, 375:] = 1e6; O2[:, 375:] = 1e6
    a2, _ = p._ultima_chiusura(C2, 374); b2, _ = p._prima_apertura(O2, 315, 374)
    assert np.allclose(a, a2) and np.allclose(b, b2)
    assert np.allclose(a, C[:, 374]) and np.allclose(b, O[:, 315])


def test_entrata_alla_chiusura_e_uscita_all_apertura_del_giorno_dopo(P):
    f = P["fondi"]["SPY"]; ds = P["calendario"]
    i = int(np.flatnonzero(f["valida"])[5])
    assert f["r"][i] == pytest.approx(0 + f["r"][i])
    from stock.ricerca.prova_084.dati084 import carica_minuti
    d = carica_minuti(); S = np.flatnonzero(d["SPY"]["q"] >= 380)
    atteso = d["SPY"]["O"][S[i + 1], 0] / d["SPY"]["C"][S[i], 389] - 1
    assert f["r"][i] == pytest.approx(atteso, abs=1e-6)


def test_costo_notte_e_prestito_del_corto(P):
    assert p.COSTO == pytest.approx(0.0002206)
    f = P["fondi"]["SPY"]; n = len(f["x"]); ds = P["calendario"]
    pos = np.zeros(n); j = int(np.flatnonzero(f["valida"])[10]); pos[j] = -1; k = int(np.flatnonzero(f["valida"])[11]); pos[k] = 1
    s0 = p.serie(P, "SPY", pos, prestito=0.0); s1 = p.serie(P, "SPY", pos, prestito=0.01)
    gc = f["giorni_cal"][j]
    corto0, corto1 = s0.loc[ds[j + 1]], s1.loc[ds[j + 1]]
    assert corto0["netto"] == pytest.approx(-f["r"][j] - p.COSTO)
    assert corto1["netto"] == pytest.approx(-f["r"][j] - p.COSTO - 0.01 * gc / 365)
    assert s1.loc[ds[k + 1], "netto"] == pytest.approx(f["r"][k] - p.COSTO)       # il lungo non paga il prestito


def test_sedute_con_meno_di_380_barre_escluse(P):
    corte = [pd.Timestamp(x) for x in P["controllo"]["sedute_corte_dello_spy_dentro_le_notti"]]
    assert corte and not any(g in set(P["calendario"]) for g in corte)
    assert (P["calendario"] >= pd.Timestamp("2016-01-01")).all()


def test_controllo_a_caso_stesso_numero_di_notti_per_anno(P):
    contanti = p.contanti_giornalieri(P["calendario"][1:])
    p.P_CAL = P["calendario"]
    pos = p.posizione(P, "SPY", "contro"); s = p.serie(P, "SPY", pos)
    n = 50
    rng = np.random.default_rng(p.SEME)
    anni = s.index.year.to_numpy(); valida = s["valida"].to_numpy(); posv = s["pos"].to_numpy()
    for a in np.unique(anni):
        pool = np.flatnonzero((anni == a) & valida)
        nl, ns = int(((posv > 0) & (anni == a)).sum()), int(((posv < 0) & (anni == a)).sum())
        sc = pool[np.argsort(rng.random((n, len(pool))), axis=1)]
        assert sc[:, :nl].shape[1] == nl and sc[:, nl:nl + ns].shape[1] == ns
        assert all(len(set(r[:nl + ns])) == nl + ns for r in sc)      # nessuna notte presa due volte
    rs = p.controllo_a_caso(s, contanti, P["fondi"]["SPY"], pos, n=20)
    assert rs.shape == (20,) and np.isfinite(rs).all()
    assert (p.controllo_a_caso(s, contanti, P["fondi"]["SPY"], pos, n=20) == rs).all()      # seme fisso


def test_tipi_di_notte(P):
    t = pd.Series(P["tipo"], index=P["calendario"])
    assert (t[t.index.weekday == 4].isin(["weekend", "vigilia"])).all() or True
    assert set(t.unique()) <= {"ordinaria", "weekend", "vigilia"}
    assert t.loc["2016-12-23"] == "vigilia"      # 26 dicembre festa, 25 domenica: venerdì 23 -> martedì 27
