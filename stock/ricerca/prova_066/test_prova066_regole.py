"""Test della prova 66 su serie inventate (nessun dato vero)."""
import numpy as np
import pandas as pd

from stock.ricerca.prova_066 import prova as P

N = 400


def serie(salto=0.20, volume_salto=10, inchiodato=True, split=False, prezzo=20.0, fine=None, D=100):
    C = np.full(N, np.nan); V = np.full(N, np.nan); H = np.full(N, np.nan); L = np.full(N, np.nan)
    c = prezzo
    ultimo = N - 1 if fine is None else fine
    for t in range(0, ultimo + 1):
        if t == D:
            c = c * (1 + salto)
        elif t > D and t <= D + 5 and inchiodato:
            c = c * (1 + 0.002)
        elif t > D + 5:
            c = c * (1.003 if t % 2 else 0.997)
        C[t] = c; H[t] = c * 1.005; L[t] = c * 0.995
        V[t] = 1_000_000 * (volume_salto if t == D else 1)
    if not inchiodato:
        C[D + 2] = C[D + 1] * 1.05; H[D + 2] = C[D + 2] * 1.005; L[D + 2] = C[D + 2] * 0.995
        C[D + 3:ultimo + 1] = C[D + 2]
    Cr = C.copy()
    if split:
        Cr[D:] = Cr[D:] * 2
    pos = np.flatnonzero(~np.isnan(C))
    O = C.copy(); O[1:] = C[:-1]
    return {"s": "TST", "pos": pos, "Cr": Cr, "H": H, "L": L, "V": V, "O": O, "C": C, "primo_volume_0": False, "righe_tolte": 0}


def test_riconosce_inchiodato():
    r = P.riconosci(serie(), 100, 0.15)
    assert r["motivo"] == "" and r["inchiodato"]["base"] and r["inchiodato"]["largo"]


def test_decisione_a_D5_nessuna_informazione_dopo():
    s = serie()
    a = P.riconosci(s, 100, 0.15)
    t = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in s.items()}
    for k in ("C", "Cr", "H", "L", "V", "O"):
        t[k][106:] = np.nan                      # tutto dopo D+5 sparisce
    t["pos"] = np.flatnonzero(~np.isnan(t["C"]))
    b = P.riconosci(t, 100, 0.15)
    assert a["inchiodato"] == b["inchiodato"] and a["motivo"] == b["motivo"]
    # e se i giorni dopo D+5 diventano pazzi, nulla cambia
    u = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in s.items()}
    u["C"][106:] *= 0.3; u["Cr"][106:] *= 0.3
    assert P.riconosci(u, 100, 0.15)["inchiodato"] == a["inchiodato"]


def test_non_inchiodato_e_soglie():
    assert not P.riconosci(serie(inchiodato=False), 100, 0.15)["inchiodato"]["base"]
    assert P.riconosci(serie(salto=0.10), 100, 0.15)["motivo"] == "salto sotto soglia"
    assert P.riconosci(serie(volume_salto=2), 100, 0.15)["motivo"].startswith("volume")
    assert P.riconosci(serie(prezzo=2.0), 100, 0.15)["motivo"].startswith("prezzo")


def test_scarto_frazionamento():
    assert P.riconosci(serie(split=True), 100, 0.15)["motivo"].startswith("frazionamento")


def test_simbolo_riusato():
    s = serie()
    s["primo_volume_0"] = True
    assert P.riconosci(s, 100, 0.15)["motivo"].startswith("simbolo riusato")
    s = serie()
    for k in ("C", "Cr", "H", "L", "V", "O"):
        s[k][50:80] = np.nan
    s["pos"] = np.flatnonzero(~np.isnan(s["C"]))
    assert "vuoto" in P.riconosci(s, 100, 0.15)["motivo"]
    assert P.riconosci(serie(D=30), 30, 0.15)["motivo"].startswith("meno di 60")


def test_ordine_all_apertura_D6_e_massimo_20_posizioni():
    ev = []
    for k in range(25):
        s = serie(D=100 + (k % 2)); s["s"] = f"S{k:02d}"
        r = P.riconosci(s, s["pos"][100 + (k % 2)], 0.15)
        ev.append({"sym": s, "simbolo": s["s"], "D": 100 + (k % 2), "salto": r["ret"], "inchiodato": r["inchiodato"], "finestra_completa": True})
    ten, info = P.piano(1, ev, N)
    assert len(ten) == 20 and info["posti_pieni"] == 5 and P.max_contemporanee(ten, N) == 20
    assert all(q["E"] == q["D"] + 6 for q in ten)


def test_stesso_simbolo_mai_due_volte():
    s = serie(); s["s"] = "AAA"
    r = P.riconosci(s, 100, 0.15)
    e = {"sym": s, "simbolo": "AAA", "D": 100, "salto": r["ret"], "inchiodato": r["inchiodato"], "finestra_completa": True}
    e2 = dict(e, D=102)
    ten, info = P.piano(1, [e, e2], N)
    assert len(ten) == 1 and info["simbolo_aperto"] == 1


def test_uscita_all_ultimo_giorno_e_righe_volume_zero():
    s = serie(fine=200)
    X, modo, motivo = P.uscita(s, 106, 126, False, N)
    assert (X, modo, motivo) == (200, "chiusura", "uscito dalla borsa")
    s = serie()
    assert P.uscita(s, 106, 126, False, N) == (232, "chiusura", "tenuta")
    # il caricatore toglie le righe con volume 0 (riga finale come ATVI)
    d = pd.DataFrame({"Volume": [5, 7, 0], "Close": [1.0, 1.0, 1.0]})
    assert len(d[(d["Volume"] > 0) & (d["Close"] > 0)]) == 2


def test_stop_esce_all_apertura_del_giorno_dopo():
    s = serie()
    s["C"][120] = s["O"][106] * 0.80
    X, modo, motivo = P.uscita(s, 106, 126, True, N)
    assert (X, modo, motivo) == (121, "apertura", "stop")
    assert P.uscita(s, 106, 126, False, N)[2] == "tenuta"


def test_fine_dati_e_nessun_prestito():
    cal = pd.bdate_range("2016-01-04", periods=N)
    s = serie(); r = P.riconosci(s, 100, 0.15)
    e = {"sym": s, "simbolo": "TST", "D": 100, "salto": r["ret"], "inchiodato": r["inchiodato"], "finestra_completa": True}
    ten, info = P.piano(1, [e], N)
    sim = P.simula(ten, cal, np.full(N, 0.02))
    assert sim["esposizione"].max() <= 1.0 + 1e-9 and sim.index[0] == cal[0]
    # con meno di 20 giorni di dati dopo D+6 l'evento e' saltato per fine dati
    ten2, info2 = P.piano(1, [dict(e, D=N - 20)], N)
    assert not ten2 and info2["fine_dati"] == 1
