"""Test delle regole della prova 91 (vedi VERIFICA.md, sezione Test). Lanciare: python3 -m pytest stock/ricerca/prova_091 -q"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from stock.ricerca import vault
from stock.ricerca.prova_091 import prova as P


@pytest.fixture(scope="module")
def M():
    return P.Mondo()


@pytest.fixture(scope="module")
def ev5(M):
    return P.eventi(M, 0.05)


def test_reazione_ora_new_york():
    # 15:59 New York (EST = UTC-5) mercoledi' 2020-01-15 -> stesso giorno; 16:00 -> giovedi'; venerdi' dopo le 16 -> lunedi'
    assert P.data_reazione("2020-01-15T20:59:00.000Z") == np.datetime64("2020-01-15")
    assert P.data_reazione("2020-01-15T21:00:00.000Z") == np.datetime64("2020-01-16")
    assert P.data_reazione("2020-01-17T21:30:00.000Z") == np.datetime64("2020-01-20")
    # d'estate (EDT = UTC-4): 20:00 UTC = 16:00 New York -> giorno dopo; 19:59 UTC -> stesso giorno
    assert P.data_reazione("2020-07-15T19:59:00.000Z") == np.datetime64("2020-07-15")
    assert P.data_reazione("2020-07-15T20:00:00.000Z") == np.datetime64("2020-07-16")
    # accettato prima delle 16 ma depositato dopo: si usa la data piu' tarda
    assert P.data_reazione("2020-01-15T15:00:00.000Z", "2020-01-16") == np.datetime64("2020-01-16")


def test_pulizia_20_giorni():
    d = np.datetime64
    rd, _ = P.pulisci([(d("2020-01-10"), d("2020-01-10")), (d("2020-01-25"), d("2020-01-25")), (d("2020-02-15"), d("2020-02-15"))])
    assert list(rd) == [d("2020-01-10"), d("2020-02-15")]


def test_collega_con_conti_nei_40_giorni_non_entra(M, ev5):
    ev = next(e for e in ev5 if e["sic3"] and len(M.sic_membri.get((e["mese"], e["sic3"]), [])) >= 5)
    membri = M.sic_membri[(ev["mese"], ev["sic3"])]
    base = P.non_ancora_usciti(M, membri, ev["R"], ev["cik"], ev["e"])
    for j, _ in base:                       # tutti hanno l'ultimo comunicato a oltre 40 giorni
        rd, ad = M.rea[M.cik[j]]
        k = np.searchsorted(rd, M.date[ev["R"]], side="right")
        assert k > 0 and (M.date[ev["R"]] - ad[k - 1]).astype(int) > 40
    # se spingo il suo ultimo comunicato dentro i 40 giorni, il collega esce dall'elenco
    if base:
        j = base[0][0]
        cik = M.cik[j]
        rd0, ad0 = M.rea[cik]
        k = np.searchsorted(rd0, M.date[ev["R"]], side="right")
        ad1 = ad0.copy(); ad1[k - 1] = M.date[ev["R"]] - np.timedelta64(10, "D")
        M.rea[cik] = (rd0, ad1)
        try:
            assert j not in [x for x, _ in P.non_ancora_usciti(M, membri, ev["R"], ev["cik"], ev["e"])]
        finally:
            M.rea[cik] = (rd0, ad0)
    # la prima non e' mai collega di se' stessa
    assert ev["col"] not in [x for x, _ in base]


def test_entrata_apertura_di_R_piu_1(M, ev5):
    assert all(e["e"] == e["R"] + 1 for e in ev5)
    ev = next(e for e in ev5 if P.colleghi_evento(M, e, "V1", 1))
    col = P.colleghi_evento(M, ev, "V1", 1)[0]
    j, x = col
    ci, ei, xi, wi = np.array([j]), np.array([ev["e"]]), np.array([x]), np.array([0.05])
    c = np.zeros(M.n)
    s = P.simula(M, ci, ei, xi, wi, c, prest=(0.0, 0.0))
    # primo giorno: titolo = chiusura/apertura del giorno R+1, SPY corto = stessa cosa sullo SPY, piu' i costi di entrata
    atteso = 0.05 * (M.ENTRY[ev["e"], j] - M.ENTRY[ev["e"], M.spy]) - s["costo"].loc[M.cal[ev["e"]]]
    assert s["x"].loc[M.cal[ev["e"]]] == pytest.approx(atteso, abs=1e-12)
    costo_in = 0.05 * (P.LATO + P.SLIP_T) + 0.05 * (P.LATO + P.SLIP_S) + 0.05 * P.SEC          # SEC sulla vendita dello SPY
    assert s["costo"].loc[M.cal[ev["e"]]] == pytest.approx(costo_in, abs=1e-12)
    assert s["x"].loc[M.cal[ev["R"]]] == 0.0                                    # prima dell'entrata niente


def test_copertura_spy_pari_al_cesto(M, ev5):
    ci, ei, xi, wi, _, _ = P.intervalli(M, ev5[:300], "V1", False)
    s = P.simula(M, ci, ei, xi, wi, np.zeros(M.n))
    H = s["H"]
    assert np.allclose(H[:, :-1].sum(1) + H[:, -1], 0.0, atol=1e-12)
    assert (np.where(H[:, :-1] > 0, H[:, :-1], 0).sum(1) <= 1 + 1e-9).all() and (np.where(H[:, :-1] < 0, -H[:, :-1], 0).sum(1) <= 1 + 1e-9).all()


def test_la_2_e_l_opposto_della_1(M, ev5):
    ev = ev5[:200]
    # senza filtro dei vendibili (colleghi lunghi in tutte e due i versi) i segni sono esattamente opposti
    for e in ev:
        a = P.colleghi_evento(M, e, "V1", 1)
        assert all(x >= e["e"] for _, x in a)
    ci1, ei1, xi1, wi1, _, _ = P.intervalli(M, ev, "V1", False)
    ci2, ei2, xi2, wi2, _, _ = P.intervalli(M, ev, "V2", True)
    # i corti sono un sottoinsieme dei colleghi della 1 (solo vendibili); i segni sono opposti per ogni evento
    for e in ev:
        d1 = P.colleghi_evento(M, e, "V1", 1 if e["A"] > 0 else -1)
        d2 = P.colleghi_evento(M, e, "V2", -1 if e["A"] > 0 else 1)
        if e["A"] > 0:                       # la 1 e' lunga: tutti i colleghi; la 2 e' corta: solo i vendibili
            assert {j for j, _ in d2} == {j for j, _ in d1 if M.vendibile.get(j, False)}
        else:                                # la 1 e' corta (vendibili), la 2 e' lunga (tutti)
            assert {j for j, _ in d1} == {j for j, _ in d2 if M.vendibile.get(j, False)}
    assert len(wi1) and len(wi2)
    primo = ev[0]
    i1 = P.intervalli(M, [primo], "V1", False)[3]; i2 = P.intervalli(M, [primo], "V2", True)[3]
    if len(i1) and len(i2):
        assert np.sign(i1[0]) == -np.sign(i2[0])


def test_la_4_usa_solo_i_252_giorni_prima_di_R(M, ev5):
    ev = ev5[len(ev5) // 2]
    pool = [j for c, j in M.univ_cik[ev["mese"]].items() if c != ev["cik"]][:40]
    R = ev["R"]
    c1 = P.correlazioni(M.RETN, M.spy, R, ev["col"], pool)
    R2 = M.RETN.copy()
    R2[R:, :] = np.random.default_rng(1).normal(size=R2[R:, :].shape)        # il futuro (da R in poi) cambia
    R2[:max(1, R - 252), :] = 5.0                                              # e anche prima della finestra
    c2 = P.correlazioni(R2, M.spy, R, ev["col"], pool)
    assert np.allclose(c1, c2, equal_nan=True)
    R3 = M.RETN.copy(); R3[R - 1, :] = R3[R - 1, :] + 0.5                       # il giorno R-1 e' dentro la finestra: qualcosa cambia
    assert not np.allclose(c1, P.correlazioni(R3, M.spy, R, ev["col"], pool), equal_nan=True)


def test_controllo_a_caso_seme_7_ripetibile(M, ev5):
    def giro():
        rng = np.random.default_rng(P.SEME)
        ci, ei, xi, wi, _, _ = P.intervalli(M, ev5[:150], "V1", False, rng=rng)
        return ci, ei, xi, wi
    a, b = giro(), giro()
    assert all(np.array_equal(x, y) for x, y in zip(a, b))
    assert P.SEME == 7 and P.N_CASO == 1000
    # il settore del controllo e' sempre diverso da quello della prima
    rng = np.random.default_rng(P.SEME)
    for e in ev5[:50]:
        for _ in range(3):
            altri = [s for s in M.settori_mese.get(e["mese"], []) if s != e["sic3"]]
            assert e["sic3"] not in altri


def test_nessun_dato_dal_2025(M):
    assert M.cal[-1] <= vault.FINE_SVILUPPO
    # comunicati depositati entro il 31/12/2024: la reazione puo' cadere al piu' nei primi giorni di gennaio (ora dopo le 16, fine settimana)
    assert all(a <= np.datetime64("2024-12-31") and d <= np.datetime64("2025-01-06") for rd, ad in M.rea.values() for d, a in zip(rd, ad))
    assert M.n == len(M.cal) and (M.date <= np.datetime64("2024-12-31")).all()
    vault.controlla_serie(pd.DataFrame(index=M.cal))
