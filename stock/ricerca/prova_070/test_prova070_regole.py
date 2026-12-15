"""Test della prova 70 su serie inventate (nessun dato vero)."""
import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_070 import prova as P

N = 600
CAL = pd.bdate_range("2015-01-02", periods=N)
I0 = 250


def serie(D=300, fine=None, prezzo=20.0, split=False, inchiodato=True, nome="TST", primo_volume_0=False):
    C = np.full(N, np.nan); H = np.full(N, np.nan); L = np.full(N, np.nan); V = np.full(N, np.nan)
    ultimo = N - 1 if fine is None else fine
    c = prezzo
    for t in range(0, ultimo + 1):
        if t > D and t <= D + 5:
            c = c * (1.002 if inchiodato else (1.05 if t == D + 2 else 1.002))
        elif t > D + 5:
            c = c * (1.003 if t % 2 else 0.997)
        C[t] = c; H[t] = c * 1.005; L[t] = c * 0.995; V[t] = 1e6
    Cr = C.copy()
    if split:
        Cr[D + 2:] = Cr[D + 2:] * 2
    O = C.copy(); O[1:] = C[:-1]; O[np.isnan(C)] = np.nan
    pos = np.flatnonzero(~np.isnan(C))
    return {"s": nome, "pos": pos, "Cr": Cr, "H": H, "L": L, "V": V, "O": O, "C": C, "primo_volume_0": primo_volume_0}


def evento(sym, D, nome="TST", cik=1, forma="DEFM14A"):
    return {"sym": sym, "simbolo": nome, "cik": cik, "forma": forma, "D": D, "inchiodato": P.inchiodato(sym, D)}


# ------------------------------------------------------------------ simbolo dal documento: i tre casi verificati
def test_prefisso_documento_simbolo():
    assert P.simbolo_da_documento("ctxs-20220630.htm") == "CTXS"
    assert P.simbolo_da_documento("twtr-20220630.htm") == "TWTR"
    assert P.simbolo_da_documento("mdvn-10q_20160331.htm") == "MDVN"
    assert P.simbolo_da_documento("d123456d10k.htm") is None          # fornitore dei documenti
    assert P.simbolo_da_documento("abcdef-1.htm") is None             # sei lettere
    assert P.simbolo_da_documento("") is None


# ------------------------------------------------------------------ giorno D e un evento per volta
def test_giorno_D_dopo_le_16_e_weekend():
    cal = pd.bdate_range("2016-03-01", periods=30)
    # 15:59 New York (20:59 UTC, ora legale non ancora: 21 marzo 2016 e' EDT, UTC-4): stesso giorno
    assert cal[P.giorno_D("2016-03-14T19:59:00.000Z", cal)] == pd.Timestamp("2016-03-14")
    assert cal[P.giorno_D("2016-03-14T20:01:00.000Z", cal)] == pd.Timestamp("2016-03-15")      # 16:01 a New York
    assert cal[P.giorno_D("2016-03-12T15:00:00.000Z", cal)] == pd.Timestamp("2016-03-14")      # sabato


def test_un_evento_ogni_180_giorni_di_borsa():
    cal = pd.bdate_range("2015-01-02", periods=900)
    def m(forma, giorno):
        d = cal[giorno]
        return [forma, str(d.date()), f"{d.date()}T15:00:00.000Z", "", "x.htm"]
    soc = {"cik": 1, "nome": "X", "moduli": [m("PREM14A", 300), m("DEFM14A", 330), m("DEFM14A", 520), m("DEFM14A", 701)]}
    ev = P.eventi_di(soc, cal)
    # il secondo cade a 30 giorni (non e' evento), il terzo a 220 dal primo evento, il quarto a 181 dal terzo (a 180 sarebbe ancora dentro)
    assert [e["D"] for e in ev] == [300, 520, 701]
    assert ev[0]["forma"] == "PREM14A"


# ------------------------------------------------------------------ la decisione a D+5 e l'ordine a D+6
def test_decisione_D5_nessuna_informazione_dopo():
    s = serie()
    a = P.inchiodato(s, 300)
    u = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in s.items()}
    u["C"][306:] *= 0.3; u["Cr"][306:] *= 0.3; u["H"][306:] *= 0.3; u["L"][306:] *= 0.3
    assert P.inchiodato(u, 300) == a is True
    assert not P.inchiodato(serie(inchiodato=False), 300)


def test_ordine_all_apertura_di_D6():
    s = serie()
    ten, info, _ = P.piano(1, [evento(s, 300)], N)
    assert len(ten) == 1 and ten[0]["E"] == 306


# ------------------------------------------------------------------ pesi
def test_pesi_min_tetto_L_su_n():
    assert P.pesi(1, 0.10, 1.0) == 0.10 and P.pesi(10, 0.10, 1.0) == pytest.approx(0.10) and P.pesi(20, 0.10, 1.0) == pytest.approx(0.05)
    assert P.pesi(4, 0.20, 2.0) == 0.20 and P.pesi(0, 0.1, 1.0) == 0.0
    for n in range(1, 40):
        for tetto, L in ((0.10, 1.0), (0.20, 2.0), (0.05, 1.0), (0.20, 1.0)):
            assert n * P.pesi(n, tetto, L) <= L + 1e-12


def test_massimo_accordi_aperti_e_somma_dei_pesi():
    evs = []
    for k in range(14):
        s = serie(nome=f"S{k:02d}"); evs.append(evento(s, 300 + (k % 2), nome=f"S{k:02d}", cik=k))
    ten, info, p = P.piano(1, evs, N)
    assert len(ten) == 10 and info["posti_pieni"] == 4                  # L/tetto = 10, i piu' recenti si saltano
    ten4, info4, _ = P.piano(4, evs, N)
    assert len(ten4) == 5                                              # tetto 20%
    cont = np.full(N, 0.0); prest = np.full(N, 0.0)
    sim = P.simula(ten, CAL, I0, cont, prest, 1.0, 0.10)
    assert sim["esposizione"].max() <= 1.0 + 1e-9 and sim["posizioni"].max() == 10
    assert sim["esposizione"].iloc[0] == 0.0
    # subito dopo l'ingresso ogni accordo pesa il tetto: esposizione ~100% con 10 accordi uguali
    assert sim.loc[CAL[320], "esposizione"] == pytest.approx(1.0, abs=0.05)


def test_leva_2_costa_il_prestito():
    evs = [evento(serie(nome=f"S{k:02d}"), 300, nome=f"S{k:02d}", cik=k) for k in range(10)]
    ten, _, p = P.piano(2, evs, N)
    assert len(ten) == 10 and p["L"] == 2.0
    cont = np.full(N, 0.0); prest = np.full(N, 0.0001)
    sim = P.simula(ten, CAL, I0, cont, prest, 2.0, 0.20)
    assert sim["esposizione"].max() > 1.5
    sim0 = P.simula(ten, CAL, I0, cont, np.zeros(N), 2.0, 0.20)
    assert sim["netto"].sum() < sim0["netto"].sum()                    # il prestito riduce il rendimento


# ------------------------------------------------------------------ scarti
def test_frazionamento_scartato():
    assert P.frazionato(serie(split=True), 300) and not P.frazionato(serie(), 300)


def test_simbolo_riusato_scartato_dopo_il_25NSE():
    d = lambda i: CAL[i].date().isoformat()
    s = serie()
    assert P.validita(s, 300, None, CAL) == ""
    assert P.validita(s, 300, d(400), CAL).startswith("(d)")             # barre fino alla fine, molto oltre 30 giorni dopo il 25-NSE
    s2 = serie(fine=420)
    assert P.validita(s2, 300, d(400), CAL) == ""                        # l'ultima barra e' 28 giorni di calendario dopo
    assert P.validita(s2, 300, d(380), CAL).startswith("(d)")            # 56 giorni dopo
    assert P.validita(serie(primo_volume_0=True), 300, None, CAL).startswith("(c)")
    assert P.validita(serie(D=30), 30, None, CAL).startswith("(b)")
    assert P.validita(serie(prezzo=2.0), 300, None, CAL).startswith("(e)")
    s3 = serie()
    for k in ("C", "Cr", "H", "L", "V", "O"):
        s3[k][200:240] = np.nan
    s3["pos"] = np.flatnonzero(~np.isnan(s3["C"]))
    assert P.validita(s3, 300, None, CAL).startswith("(a)")


def test_evento_dopo_l_ultimo_prezzo():
    s = serie(fine=305)
    ten, info, _ = P.piano(6, [evento(s, 300)], N)
    assert not ten and info["senza_barra_D6"] == 1
    s2 = serie(); ten2, info2, _ = P.piano(6, [evento(s2, N - 20)], N)
    assert not ten2 and info2["fine_dati"] + info2["senza_barra_D6"] == 1


# ------------------------------------------------------------------ uscite e costi
def test_incasso_senza_costo_e_con_costo():
    s = serie(fine=400)
    ten, _, _ = P.piano(1, [evento(s, 300)], N)
    assert ten[0]["motivo"] == "uscito dalla borsa" and ten[0]["X"] == 400
    cont = np.zeros(N); prest = np.zeros(N)
    a = P.simula(ten, CAL, I0, cont, prest, 1.0, 0.10)
    b = P.simula(ten, CAL, I0, cont, prest, 1.0, 0.10, costo_incasso=True)
    assert a.loc[CAL[400], "costo"] == 0.0 and b.loc[CAL[400], "costo"] > 0.0
    assert a.loc[CAL[306], "costo"] > 0.0                                # l'ingresso costa


def test_tenuta_180_giorni_con_costo_di_vendita():
    s = serie()
    ten, _, _ = P.piano(1, [evento(s, 300)], N)
    assert (ten[0]["X"], ten[0]["motivo"]) == (306 + 180, "tenuta")
    sim = P.simula(ten, CAL, I0, np.zeros(N), np.zeros(N), 1.0, 0.10)
    assert sim.loc[CAL[486], "costo"] > 0


def test_stop_esce_all_apertura_dopo():
    s = serie(); s["C"][330] = s["O"][306] * 0.80
    X, modo, motivo = P.uscita(s, 306, True, N)
    assert (X, modo, motivo) == (331, "apertura", "stop")
    assert P.uscita(s, 306, False, N)[2] == "tenuta"


def test_posizione_aperta_al_31_dicembre_2024_valutata_non_venduta():
    s = serie(D=N - 60)                                                  # E = N-54, tenuta oltre la fine
    ten, _, _ = P.piano(1, [evento(s, N - 60)], N)
    assert ten[0]["motivo"] == "fine del periodo di sviluppo" and ten[0]["X"] == N - 1
    sim = P.simula(ten, CAL, I0, np.zeros(N), np.zeros(N), 1.0, 0.10)
    assert sim["costo"].iloc[-1] == 0.0 and sim["posizioni"].iloc[-1] == 1


def test_uscita_riporta_il_rebalance_al_giorno_dopo():
    evs = [evento(serie(nome="A", fine=400), 300, nome="A", cik=1), evento(serie(nome="B"), 300, nome="B", cik=2)]
    ten, _, _ = P.piano(1, evs, N)
    sim = P.simula(ten, CAL, I0, np.zeros(N), np.zeros(N), 1.0, 0.10)
    assert sim.loc[CAL[401], "costo"] > 0                                # B torna al tetto dopo l'uscita di A (costo sul movimentato)
