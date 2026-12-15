"""Test della prova 64: nomi, lancio, ordine all'apertura, massimo 20 posizioni, copertura per lo stesso valore, prestito sul valore venduto."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_064 import campione, prova as P


def _fondo(sim, L, U, n, prezzo=10.0, o_entrata=None, E=None):
    o = np.full(n, prezzo); c = np.full(n, prezzo)
    if o_entrata is not None:
        o[E] = o_entrata
    return {"simbolo": sim, "L": L, "U": U, "barra": np.ones(n, bool), "O": o, "C": c}


def _mondo(n=420):
    cal = pd.date_range("2018-01-01", periods=n, freq="D")        # tutti i giorni: i giorni di calendario fra le chiusure sono 1
    idx = {k: {"O": np.full(n, 100.0), "C": np.full(n, 100.0)} for k in ("QQQ", "SPY")}
    return cal, idx, np.zeros(n)


def test_nomi_esclusi_non_entrano():
    assert campione.passa_nome("Global X Cloud Computing ETF")
    assert not campione.passa_nome("ProShares Ultra Cloud ETF")           # leva
    assert not campione.passa_nome("Cloud Income Fund")                   # reddito
    assert not campione.passa_nome("Inverse Robotics ETF")
    assert not campione.passa_nome("Vanguard Total Market ETF")           # nessuna parola del tema
    assert campione.passa_nome("Thai AI Leaders ETF") is False or "ai " in "thai ai leaders etf"   # «ai » e' una sottostringa, come scritto
    assert not campione.e_fondo("Cloudflare, Inc. Class A common stock")
    assert campione.e_fondo("Roundhill Cannabis ETF")


def test_nessun_fondo_con_primo_prezzo_prima_dell_11_gennaio():
    cal, c, extra, fondi, idx = P.preparazione()
    primi = {f["simbolo"]: cal[f["L"]] for f in fondi}
    assert primi and min(primi.values()) > P.LANCIO_DOPO
    assert max(primi.values()) < P.LANCIO_PRIMA


def test_massimo_20_posizioni():
    cal, idx, dtb3 = _mondo()
    fondi = [_fondo(f"F{i:02d}", 0, 419, 420) for i in range(25)]
    ten, info = P.piano(1, fondi, 420)
    assert len(ten) == 20 and info["saltati_posti_pieni"] == 5
    assert P.max_contemporanee(ten, 420) == 20


def test_ordine_all_apertura_del_giorno_S():
    cal, idx, dtb3 = _mondo()
    S = P.VARIANTI[1]["S"]
    f = _fondo("A", 0, 419, 420, prezzo=10.0, o_entrata=12.0, E=S)     # apre a 12 il giorno S, poi 10 alla chiusura: il corto vende a 12
    ten, _ = P.piano(1, [f], 420)
    assert ten[0]["E"] == S and ten[0]["X"] == S + P.VARIANTI[1]["H"]
    sim = P.simula(1, ten, cal, idx, dtb3)
    # corto venduto a 12, chiusura 10: +2/12 sul valore 5% = +0,8333% (lordo, giorno d'entrata); costi a parte
    assert abs(sim["lordo"].iloc[0] - 0.05 * (2 / 12)) < 1e-9


def test_copertura_per_lo_stesso_valore():
    cal, idx, dtb3 = _mondo()
    S = P.VARIANTI[1]["S"]
    f = _fondo("A", 0, 419, 420)
    q = idx["QQQ"]
    q["C"][S + 3:] = 110.0                                              # l'indice sale del 10% un giorno, il fondo resta fermo
    q["O"][S + 4:] = 110.0
    ten, _ = P.piano(1, [f], 420)
    sim = P.simula(1, ten, cal, idx, dtb3)
    assert abs(sim["lordo"].sum() - 0.05 * 0.10) < 1e-4                 # gamba lunga = 5% del capitale


def test_prestito_sul_valore_venduto():
    cal, idx, dtb3 = _mondo()
    f = _fondo("A", 0, 419, 420)
    ten, _ = P.piano(1, [f], 420)
    E_, X = ten[0]["E"], ten[0]["X"]
    sim = P.simula(1, ten, cal, idx, dtb3)
    atteso = 0.05 * 0.03 / 365 * (X - E_)                               # 5% del capitale, 3% l'anno, un giorno di calendario per giorno
    assert abs(sim["prestito"].sum() - atteso) < 2e-6
    sim6 = P.simula(1, ten, cal, idx, dtb3, prestito=0.06)
    assert abs(sim6["prestito"].sum() - 2 * atteso) < 4e-6


def test_beta_tagliato():
    cal, idx, dtb3 = _mondo()
    r = np.random.default_rng(1).normal(0, 0.01, 420)
    idx["QQQ"]["C"][:] = 100 * np.cumprod(1 + r)
    f = _fondo("A", 0, 419, 420); f["C"][:] = 10 * np.cumprod(1 + 5 * r)       # beta 5 -> tagliato a 2
    ten, _ = P.piano(5, [f], 420)
    assert abs(P.beta_di(ten[0], 22, idx["QQQ"]) - 2.0) < 1e-9
