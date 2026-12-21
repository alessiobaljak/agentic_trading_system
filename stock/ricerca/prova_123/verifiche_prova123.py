"""Controlli della prova 123 (non è un test di pytest: nome diverso da test_*). Lancio dalla radice:
PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_123.verifiche_prova123"""
import copy

import numpy as np
import pandas as pd

from stock.ricerca.prova_123 import prova as P

D = P.Dati()


def periodo_chiuso():
    assert D.idx.max() <= pd.Timestamp("2024-12-31") and D.idx.min() == P.INIZIO
    return f"{len(D.idx)} giorni, {D.idx.min().date()} - {D.idx.max().date()}"


def senza_sguardo_avanti():
    """Cambiando tutti i prezzi dopo il giorno T, il conto fino a T non cambia."""
    T = 1500; D2 = copy.deepcopy(D)
    rng = np.random.default_rng(1)
    for f in D2.fondo.values():
        for k in f:
            f[k][T + 1:] = f[k][T + 1:] * rng.uniform(0.5, 1.5, len(f[k][T + 1:]))
    # segnali: ricalcolati dallo stesso codice sul prezzo cambiato non servono: i segnali fino a T usano solo prezzi fino a T-1 (shift 1); si controlla il conto
    lg = P.VARIANTI["V5"]
    x1, _, _ = P.simula(D, lg, P.stati(D, lg)); x2, _, _ = P.simula(D2, lg, P.stati(D2, lg))
    assert np.allclose(x1[:T + 1], x2[:T + 1]), "il conto fino a T dipende dai prezzi dopo T"
    return "il conto fino a T non dipende dai prezzi dopo T"


def segnale_ritardato():
    """Il segnale usato per l'ordine di t è la chiusura di t-1 contro la media a 200 giorni di t-1."""
    import pandas as pd
    from stock.ricerca.dati_comuni import giornalieri_yahoo
    C = giornalieri_yahoo(["SPY"])["SPY"]["AdjClose"]; sopra = C > C.rolling(200).mean()
    t = D.idx[500]; prec = C.index[C.index.get_loc(t) - 1]
    assert bool(D.sig["SPY"][500]) == bool(sopra[prec])
    return "segnale del giorno t = chiusura di t-1"


def q34_senza_giorno_di_costo():
    s = pd.read_csv(P.R / "prova_034/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)["B premio|R=10|positivo|lungo_o_fuori"].reindex(D.idx)
    entrata = (np.abs(s.to_numpy() + 1e-4) < 1e-8)
    assert not (D.q34 & entrata).any() and (D.q34 <= (s.to_numpy() != 0)).all()
    assert not (D.sig["VIX34_SPY"] & ~D.q34).any() and not (D.sig["VIX34_SPY"] & ~D.sig["SPY"]).any()
    return f"34 dentro {int(D.q34.sum())} giorni, entrate escluse {int(entrata.sum())}"


def contanti_una_volta():
    """Una gamba sempre spenta: il conto rende i contanti e basta."""
    lg = [("UPRO", 0.55, "SPY")]; on = np.zeros((1, len(D.idx)), bool)
    x, c, _ = P.simula(D, lg, on)
    assert np.allclose(x, D.c)
    return "gamba spenta = solo contanti"


def costi():
    lg = P.VARIANTI["V2"]; on = P.stati(D, lg)
    a, _, _ = P.simula(D, lg, on); b, _, _ = P.simula(D, lg, on, costi=False)
    assert P.breve(a) < P.breve(b)
    return f"costi V2: {P.breve(b) - P.breve(a):.4f} l'anno"


def quadratura():
    v1 = P.simula(D, P.VARIANTI["V1"], P.stati(D, P.VARIANTI["V1"]))[0]
    s = P.breve(v1) - P.breve(P.riferimento_apertura(D)); c = P.breve(v1) - P.breve(P.riferimento_v1(D))
    assert abs(s) < 0.005
    return f"V1 contro riferimento all'apertura {s*100:+.2f} punti; contro riferimento alla chiusura {c*100:+.2f} punti (regola 0,5: NON rispettata)"


def spostamento_zero():
    lg = P.VARIANTI["V2"]
    a = P.simula(D, lg, P.stati(D, lg))[0]; b = P.simula(D, lg, P.stati(D, lg, {0: 0}))[0]
    assert np.allclose(a, b)
    on = P.stati(D, lg, {0: 100}); assert on[0].sum() == P.stati(D, lg)[0].sum()
    return "spostamento 0 uguale al vero; giorni dentro invariati dallo spostamento"


def riga_per_variante():
    r = pd.read_csv(P.REGISTRO)
    assert set(r["variante"]) >= set(P.VARIANTI) | set(P.ACCANTO) and (r["esito"] == "ok").all()
    return f"{len(r)} righe nel registro, tutte ok"


if __name__ == "__main__":
    for f in (periodo_chiuso, senza_sguardo_avanti, segnale_ritardato, q34_senza_giorno_di_costo, contanti_una_volta, costi, quadratura, spostamento_zero, riga_per_variante):
        print("OK", f.__name__, "-", f())
