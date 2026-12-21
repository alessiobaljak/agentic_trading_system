"""Verifiche della prova 119 (contabilità della leva, tetto di Alpaca, controllo contro la fortuna, chiusura dei dati).
Lancio dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m pytest -q stock/ricerca/prova_119/verifiche_prova119.py -p no:cacheprovider"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_119 import prova as P


def _S(tipo, n=40, r=0.001, c=0.0001, lunga=1.0, lorda=1.0, giornata=False):
    cal = pd.bdate_range("2020-01-01", periods=n)
    rb = pd.Series(r, index=cal) + (c if tipo == "E" else 0)
    cassa = pd.Series(c if tipo == "E" else 0.0, index=cal)
    return {"cal": cal, "rb": rb, "cassa": cassa, "lunga": pd.Series(0.0 if tipo == "E" else lunga, index=cal), "lorda": pd.Series(lorda, index=cal),
            "inside": pd.Series(0.0, index=cal), "attivo": pd.Series(True, index=cal), "c": pd.Series(c, index=cal), "spy": pd.Series(0.0005, index=cal),
            "giornata": giornata, "gc": np.r_[1, np.diff(cal.values).astype("timedelta64[D]").astype(int)].astype(float)}


def test_leva_1_non_cambia_la_serie():
    for t in ("E", "C0"):
        S = _S(t)
        x, _ = P.conto_x(S, 1.0)
        assert np.allclose(x, S["rb"].to_numpy())


def test_tipo_E_contanti_una_volta_sola():
    S = _S("E", r=0.002, c=0.0001)               # serie oltre i contanti = 0.002
    x, _ = P.conto_x(S, 2.0)
    assert np.allclose(x, 0.0001 + 2 * 0.002)    # contanti + L x serie, nessun debito


def test_tipo_C0_debito_sul_solo_oltre_il_100():
    S = _S("C0", r=0.001)
    x, _ = P.conto_x(S, 2.0)
    atteso = 2 * 0.001 - P.DEBITO * S["gc"] * 1.0   # (L*lunga - 1) = 1
    assert np.allclose(x, atteso)
    S0 = _S("C0", r=0.001, lunga=0.0)               # fuori dalla borsa: nessun debito
    x0, _ = P.conto_x(S0, 2.0)
    assert np.allclose(x0, 2 * 0.001)


def test_tetto_di_alpaca_2_sulla_lorda():
    S = _S("C0", lorda=1.5)
    x, tagli = P.conto_x(S, 2.0)
    assert tagli == len(S["cal"])
    L = 2.0 / 1.5
    assert np.allclose(x, L * 0.001 - P.DEBITO * S["gc"] * max(0.0, L - 1))
    Sg = _S("C0", lorda=1.5, giornata=True)         # in giornata nessun tetto e nessun debito
    xg, tg = P.conto_x(Sg, 4.0)
    assert tg == 0 and np.allclose(xg, 4 * 0.001)


def test_serie_nulla_riproducibile_e_senza_vantaggio_proprio():
    S = _S("E", n=300)
    S["rb"] = S["rb"] + np.random.default_rng(1).normal(0, 0.003, 300)
    sp_ann, sp_dd, _ = P.mis_conto(S["spy"].to_numpy())
    a = P.nulla_max(S, [1.0, 2.0], sp_ann, sp_dd, np.random.default_rng(P.SEME))
    b = P.nulla_max(S, [1.0, 2.0], sp_ann, sp_dd, np.random.default_rng(P.SEME))
    for L in a:
        assert np.array_equal(a[L], b[L])


def test_le_sette_tornano_a_leva_1():
    e = P.elenco(); u = pd.read_csv(P.R / "prova_076/universo.csv", dtype=str); spy = P.spy_rend(); att = P.tabella_attesa()
    attesi = {"013": (1.17, .105), "020": (0.91, .099), "050": (0.74, .103), "056": (0.74, .123), "088": (1.00, .044), "096": (0.91, .124), "116": (0.79, .141)}
    for k, (sh, an) in attesi.items():
        r = e[e.prova == k].iloc[0]
        S = P.carica_una(r, u, spy)
        s, a, _ = P.quadratura(r, S, att)
        assert abs(s - sh) < 0.006 and abs(a - an) < 0.0006, (k, s, a)


def test_nessun_giorno_dopo_il_2024_e_registro_completo():
    e = P.elenco(); u = pd.read_csv(P.R / "prova_076/universo.csv", dtype=str); spy = P.spy_rend()
    r = e[e.prova == "013"].iloc[0]
    S = P.carica_una(r, u, spy)
    assert S["cal"].max() <= pd.Timestamp("2024-12-31")
    v = pd.read_csv(P.QUI / "varianti.csv")
    assert v["variante"].nunique() == 304 and (v["seme"] == 119).all()
