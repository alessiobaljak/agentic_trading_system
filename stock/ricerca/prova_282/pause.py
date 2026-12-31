"""Prova 282: riconoscimento delle pause sulle barre al minuto e controllo con l'elenco di NYSE (punto 4 del segnale). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_282.pause controllo"""
import io, os, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_282.comune import *
from stock.ricerca.prova_282.scarica import candidati, giorni_controllo


def buchi(m, passo=5):
    """Indici i con almeno `passo` minuti fra la barra i e la successiva."""
    return np.flatnonzero(np.diff(m) >= passo)


def prima_pausa(x, mercato, passo=5):
    """x: (m, o, l, c) della seduta, ordinati. mercato: buchi dello SPY [(a, b)]. Rende (t, u) della prima pausa al ribasso del titolo, o None."""
    m, o, l, c = x
    for i in buchi(m, passo):
        t, u = int(m[i]), int(m[i + 1])
        if any(t < b and u > a for a, b in mercato):
            continue
        prima = c[(m >= t - 5) & (m <= t - 1)]
        k = np.flatnonzero(m <= t - 5)
        if (len(prima) and c[i] <= 0.95 * prima.mean()) or (len(k) and c[i] <= 0.95 * o[k[-1]]):
            return t, u
    return None


def valida(x, tu, ref):
    """Riapertura fra 09:45 e 15:30 e minimo prima della riapertura almeno -8%."""
    m, o, l, c = x
    t, u = tu
    return 585 <= u <= 930 and l[m < u].min() <= 0.92 * ref


def serie_giorno(d):
    """{simbolo: (m, o, l, c)} dalle barre di un giorno."""
    d = d[(d.m >= 570) & (d.m < 960)].sort_values(["sim", "m"]).drop_duplicates(["sim", "m"])
    s = d.sim.to_numpy()
    if not len(s):
        return {}
    tagli = np.r_[0, np.flatnonzero(s[1:] != s[:-1]) + 1, len(s)]
    m, o, l, c = d.m.to_numpy(int), d.o.to_numpy(float), d.l.to_numpy(float), d.c.to_numpy(float)
    return {s[a]: (m[a:b], o[a:b], l[a:b], c[a:b]) for a, b in zip(tagli[:-1], tagli[1:])}


def buchi_spy(S, passo=5):
    if "SPY" not in S:
        return []
    m = S["SPY"][0]
    return [(int(m[i]), int(m[i + 1])) for i in buchi(m, passo)]


def minuto(s):
    h, m = str(s).split(":")[:2]
    return int(h) * 60 + int(m)


def controllo():
    u, c = candidati()
    out = {}
    esempi = []
    for passo, nome in ((5, "lettura scelta (4 minuti vuoti)"), (6, "lettura stretta (5 minuti vuoti)")):
        ric = ric_si = el = el_si = 0
        for g in giorni_controllo():
            uni = u[u.data == g].set_index("simbolo")
            ref = uni.ref.to_dict()
            d = pd.read_parquet(D / "minuti" / f"{g:%Y%m%d}.parquet") if (D / "minuti" / f"{g:%Y%m%d}.parquet").exists() else None
            if d is None:
                continue
            S = serie_giorno(d)
            merc = buchi_spy(S, passo)
            L = pd.read_csv(io.StringIO((D / "nyse" / f"{g:%Y%m%d}.csv").read_text()))
            L = L[(L.Reason == "LULD pause") & (L["Halt Date"] == f"{g:%Y-%m-%d}")].copy()
            L["h"] = L["Halt Time"].map(minuto)
            nostre = {}
            for s, x in S.items():
                if s == "SPY" or s not in ref:
                    continue
                tu = prima_pausa(x, merc, passo)
                if tu and valida(x, tu, ref[s]):
                    nostre[s] = tu
            for s, tu in nostre.items():
                ric += 1
                ok = bool((abs(L[L.Symbol == s].h - tu[0]) <= 3).any())
                ric_si += ok
                if not ok and passo == 5:
                    esempi.append((f"{g:%Y-%m-%d}", "riconosciuta non in elenco", s, tu, L[L.Symbol == s].h.tolist()[:3]))
            for s, y in L.sort_values("h").groupby("Symbol"):
                if s not in ref or s not in S:
                    continue
                m, o, l, cc = S[s]
                for r in y.itertuples():
                    prima = np.flatnonzero(m <= r.h)
                    if not len(prima):
                        continue
                    t = m[prima[-1]]
                    k = np.flatnonzero(m <= t - 5)
                    if not (len(k) and cc[prima[-1]] < o[k[-1]]):
                        continue
                    # prima pausa al ribasso del giorno
                    if str(r._7) != f"{g:%Y-%m-%d}":
                        break
                    ripresa = minuto(r._8)
                    if 585 <= ripresa <= 930 and (m < ripresa).any() and l[m < ripresa].min() <= 0.92 * ref[s]:
                        el += 1
                        ok = s in nostre and abs(nostre[s][0] - r.h) <= 3
                        el_si += ok
                        if not ok and passo == 5:
                            esempi.append((f"{g:%Y-%m-%d}", "in elenco non ritrovata", s, int(r.h), nostre.get(s)))
                    break
        out[nome] = (ric_si, ric, el_si, el)
        print(f"{nome}: riconosciute presenti nell'elenco {ric_si}/{ric} = {ric_si / max(ric, 1):.1%} | pause dell'elenco ritrovate {el_si}/{el} = {el_si / max(el, 1):.1%}")
    pd.DataFrame([(k, *v) for k, v in out.items()], columns=["lettura", "riconosciute_in_elenco", "riconosciute", "elenco_ritrovate", "elenco"]).to_csv(QUI / "controllo_pause.csv", index=False)
    pd.DataFrame(esempi, columns=["giorno", "caso", "simbolo", "nostro", "altro"]).to_csv(QUI / "controllo_pause_casi.csv", index=False)


if __name__ == "__main__":
    controllo()
    sys.stdout.flush()
    os._exit(0)
