"""Prova 282: perché le pause dell'elenco non si ritrovano, e il censimento con la lettura stretta (solo informazione). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_282.diagnosi"""
import io, os, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_282.comune import *
from stock.ricerca.prova_282.scarica import candidati
from stock.ricerca.prova_282.pause import serie_giorno, buchi_spy, prima_pausa, valida, minuto


def main():
    u, c = candidati()
    K = sedute()
    K = K[(K >= "2020-01-01") & (K <= FINE)]
    U = {g: x.set_index("simbolo").ref.to_dict() for g, x in u[u.data.isin(K)].groupby("data")}
    casi = pd.read_csv(QUI / "controllo_censimento_casi.csv", parse_dates=["giorno"])
    persi = casi[casi.caso == "in elenco non ritrovata"]
    motivi = []
    stretta = [0, 0, 0, 0]
    for g in K:
        f = D / "minuti" / f"{g:%Y%m%d}.parquet"
        if not f.exists():
            continue
        S = serie_giorno(pd.read_parquet(f))
        merc = buchi_spy(S)
        ref = U.get(g, {})
        for r in persi[persi.giorno == g].itertuples():
            m, o, l, cc = S[r.simbolo]
            h = int(r.nostro_o_elenco)
            i = int(np.flatnonzero(m <= h)[-1])
            t = int(m[i])
            if i + 1 >= len(m) or m[i + 1] - t < 5:
                motivi.append("nessun buco di 5 minuti fra le barre")
            elif any(t < b and m[i + 1] > a for a, b in merc):
                motivi.append("si sovrappone a una pausa dello SPY")
            else:
                prima = cc[(m >= t - 5) & (m <= t - 1)]
                k = np.flatnonzero(m <= t - 5)
                cade = (len(prima) and cc[i] <= 0.95 * prima.mean()) or (len(k) and cc[i] <= 0.95 * o[k[-1]])
                if not cade:
                    motivi.append("discesa sotto il 5% sulle barre")
                else:
                    motivi.append("prima pausa riconosciuta è un'altra (prima nel giorno o non valida)")
        # lettura stretta: 5 minuti vuoti
        merc6 = buchi_spy(S, 6)
        L = pd.read_csv(io.StringIO((D / "nyse" / f"{g:%Y%m%d}.csv").read_text()), dtype=str)
        L = L[(L.Reason == "LULD pause") & (L["Halt Date"] == f"{g:%Y-%m-%d}")]
        L = pd.DataFrame(dict(sim=L.Symbol, h=L["Halt Time"].map(minuto), giorno=L["Resume Date"], ripresa=L["NYSE Resume Time"]))
        mie = {}
        for s, x in S.items():
            if s != "SPY" and s in ref:
                tu = prima_pausa(x, merc6, 6)
                if tu and valida(x, tu, ref[s]):
                    mie[s] = tu[0]
        for s, t in mie.items():
            stretta[0] += bool((abs(L[L.sim == s].h - t) <= 3).any())
            stretta[1] += 1
        for s, y in L[L.sim.isin(set(ref))].sort_values("h").groupby("sim"):
            if s not in S:
                continue
            m, o, l, cc = S[s]
            for r in y.itertuples():
                prima = np.flatnonzero(m <= r.h)
                if not len(prima):
                    continue
                k = np.flatnonzero(m <= m[prima[-1]] - 5)
                if not (len(k) and cc[prima[-1]] < o[k[-1]]):
                    continue
                if r.giorno == f"{g:%Y-%m-%d}" and isinstance(r.ripresa, str):
                    v = minuto(r.ripresa)
                    if 585 <= v <= 930 and (m < v).any() and l[m < v].min() <= 0.92 * ref[s]:
                        stretta[2] += s in mie and abs(mie[s] - r.h) <= 3
                        stretta[3] += 1
                break
    M = pd.Series(motivi).value_counts()
    M.to_csv(QUI / "controllo_motivi_persi.csv")
    print(M.to_string())
    print("lettura stretta: riconosciute in elenco %d/%d, elenco ritrovate %d/%d" % tuple(stretta))
    print("non in elenco (riconosciute):", int((casi.caso != "in elenco non ritrovata").sum()))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
