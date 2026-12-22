"""Prova 144: verifiche sui conti e sui dati. Uso dalla radice: python3 -W ignore -m stock.ricerca.prova_144.verifiche_prova144"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_144 import prova as P

QUI = Path(__file__).resolve().parent
CAL = pd.bdate_range("2019-12-30", periods=60)
N = len(CAL)


def sym(prezzi, fino=None):
    p = np.full(N, np.nan)
    u = N if fino is None else fino
    p[:u] = prezzi
    return {"s": "Z", "pos": np.arange(u), "O": p.copy(), "C": p.copy(), "Cr": p.copy(), "H": p.copy(), "L": p.copy()}


def mercato(px=100.0):
    a = np.full(N, px)
    return {"SPY": (a, a), "SSO": (a, a)}


def accordo(s, E, X, motivo="tenuta", nome="Z"):
    return {"sym": s, "simbolo": nome, "E": E, "X": X, "motivo": motivo}


ZERO = np.zeros(N)


def conto_vuoto_rende_i_contanti():
    c = np.full(N, 0.0001)
    s = P.simula([], mercato(), CAL, 1, c, {}, 0.0, 0.0, None)
    assert np.allclose(s["netto"], 0.0001)


def peso_tetto_e_divisione():
    t = [accordo(sym(10.0), 5, 30, nome=f"Z{i}") for i in range(4)]
    s = P.simula(t, mercato(), CAL, 1, ZERO, {}, 0.5, 0.05, None)
    assert abs(s["esposizione_accordi"].iloc[5] - 0.20) < 1e-3
    t = [accordo(sym(10.0), 5, 30, nome=f"Z{i}") for i in range(20)]
    s = P.simula(t, mercato(), CAL, 1, ZERO, {}, 0.5, 0.05, None)
    assert abs(s["esposizione_accordi"].iloc[5] - 0.50) < 1e-3 and s["accordi_aperti"].iloc[5] == 20


def nessun_ordine_prima_di_D6():
    s = P.simula([accordo(sym(10.0), 7, 30)], mercato(), CAL, 1, ZERO, {}, 0.5, 0.05, None)
    assert (s["esposizione_accordi"].iloc[:6] == 0).all() and s["esposizione_accordi"].iloc[6] > 0


def incasso_senza_costo_e_tenuta_con_costo():
    for motivo, atteso in (("uscito dalla borsa", 0.0), ("tenuta", 0.05 * (0.0007 + P.TASSA_SEC))):
        s = P.simula([accordo(sym(10.0), 5, 30, motivo)], mercato(), CAL, 1, ZERO, {}, 0.5, 0.05, None)
        assert abs(s["costo"].loc[CAL[30]] - atteso) < 1e-6 and s["accordi_aperti"].iloc[-1] == 0


def guadagno_di_un_accordo():
    p = np.r_[np.full(20, 10.0), np.full(N - 20, 11.0)]
    s = P.simula([accordo(sym(p), 5, 30, "uscito dalla borsa")], mercato(), CAL, 1, ZERO, {}, 0.5, 0.05, None)
    eq = (1 + s["netto"]).prod()
    assert abs(eq - (1 + 0.05 * 0.1 - 0.05 * 0.0007)) < 1e-4


def debito_al_675():
    s = P.simula([], mercato(), CAL, 1, ZERO, {"SPY": 1.5}, 0.0, 0.0, None)
    g = (CAL[2] - CAL[1]).days
    assert abs(s["netto"].iloc[1] + 0.5 * 0.0675 * g / 360) < 1e-4


def resto_in_spy():
    s = P.simula([accordo(sym(10.0), 25, 45)], mercato(), CAL, 1, ZERO, {"SSO": 0.5}, 0.5, 0.05, "SPY")
    assert abs(s["lunghi"].iloc[10] - 1.0) < 2e-3 and abs(s["lunghi"].iloc[25] - 1.0) < 2e-3
    assert abs(s["esposizione_accordi"].iloc[25] - 0.05) < 1e-3


def mai_oltre_due_volte_al_ribilancio():
    a = np.r_[np.full(10, 100.0), np.full(N - 10, 80.0)]
    mk = {"SPY": (a, a), "SSO": (a, a)}
    t = [accordo(sym(10.0), 3, 50, nome=f"Z{i}") for i in range(10)]
    s = P.simula(t, mk, CAL, 1, ZERO, {"SPY": 1.0}, 1.0, 0.10, None)
    assert s["lunghi"].loc[CAL[10]] > 2 and s["lunghi"].loc[CAL[11]] <= 2.002


def un_solo_accordo_per_simbolo_e_filtro():
    s = sym(10.0)
    ev = [{"sym": s, "simbolo": "Z", "nome": "z", "forma": "DEFM14A", "cik": i, "D": D, "ftd": "Z", "inchiodato": i < 2} for i, D in enumerate((2, 4, 6))]
    t, c = P.piano(ev, False, False, N)
    assert len(t) == 1 and c["simbolo_aperto"] == 2 and t[0]["E"] == 8
    assert P.piano(ev[2:], True, False, N)[1]["non_inchiodati"] == 1


def serie_entro_il_2024_e_spy_di_tutti_i_giorni():
    d = pd.read_csv(QUI / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    vault.controlla_serie(d)
    assert d.index[0] == P.INIZIO and d.notna().all().all() and len(d) == 2264


def controllo_c1_rifatto_a_parte():
    """SSO 50% e contanti, ribilancio mensile, rifatto senza il motore e senza costi: deve differire solo di pochi punti base l'anno."""
    d = pd.read_csv(QUI / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    cal = P.P70.calendario()
    mk, _ = P.mercato(cal)
    c = P.contanti.contanti_giornalieri(cal)
    o, ch = pd.Series(mk["SSO"][0], cal), pd.Series(mk["SSO"][1], cal)
    eq, cassa, q, mese, out = 1.0, 1.0, 0.0, None, []
    for g in d.index:
        cassa *= 1 + c[g]
        if g.month != mese:
            mese = g.month
            v = cassa + q * o[g]
            q, cassa = 0.5 * v / o[g], 0.5 * v
        eq = cassa + q * ch[g]
        out.append(eq)
    a = out[-1] ** (252 / len(out)) - 1
    b = float((1 + d["C1_accordi_in_contanti"]).prod() ** (252 / len(d)) - 1)
    assert abs(a - b) < 0.0005, (a, b)


def operazioni_coerenti_con_le_regole():
    cal = P.P70.calendario()
    o = pd.read_csv(QUI / "risultati" / "operazioni_V1.csv", parse_dates=["D", "ingresso", "uscita"])
    d6 = cal.get_indexer(o.ingresso) - cal.get_indexer(o.D)
    assert (d6 == 6).all() and (o.giorni <= 180).all() and o.D.max() <= pd.Timestamp("2023-12-31")
    assert not o.duplicated(["cik", "D"]).any()


def versione_fissata_ripetibile():
    ris = json.loads((QUI / "risultati" / "risultati.json").read_text())
    cal = P.P70.calendario()
    i0 = int(cal.searchsorted(P.INIZIO))
    ev = P.EV.prepara(cal)
    mk, _ = P.mercato(cal)
    p = P.VARIANTI["V1"]
    ten, _ = P.piano(ev, p["filtro"], p["solo_fails"], len(cal))
    s = P.simula(ten, mk, cal, i0, P.contanti.contanti_giornalieri(cal).to_numpy(float), p["fondi"], p["quota"], p["tetto"], p["resto"])
    m = P.es.misure(s["netto"])
    assert abs(m["annuo_composto"] - ris["V1"]["annuo_conto"]) < 1e-9


if __name__ == "__main__":
    male = 0
    prove = [f for n, f in list(globals().items()) if callable(f) and getattr(f, "__module__", "") == "__main__" and n not in ("sym", "mercato", "accordo")]
    for f in prove:
        try:
            f()
        except Exception as e:
            male += 1
            print("FALLITA", f.__name__, repr(e)[:150])
    print(f"verifiche: {len(prove) - male} passate, {male} fallite")
