"""Famiglia 60: il programma regge se mancano prezzi a caso (come negli anni con i buchi)? E quanto pesano le chiusure slittate."""
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    d = dati(); g, E, T, Z, CH = d; rng = np.random.default_rng(0)
    for quota in (.1, .3):
        E2, T2, Z2 = {m: x.copy() for m, x in E.items()}, {m: x.copy() for m, x in T.items()}, {m: x.copy() for m, x in Z.items()}
        for m in Z2: Z2[m][rng.random(Z2[m].shape) < quota] = np.nan
        for m in T2:
            b = rng.random(T2[m].shape) < quota; T2[m][b] = 3600 * 10 ** 9 * 2
            if m == DECISIONE: E2[m][b] = CH[b]                                                   # il primo prezzo arriva ore dopo: vale quello della sera
        for N in (1, 2, 3): prova(f"mancano {quota:.0%} dei prezzi, ricetta {N}", RICETTE[N], (g, E2, T2, Z2, CH))
    s, op, pe, W, pc = calcola(RICETTE[1], d); o = pd.DataFrame(op, columns="g ora c dv pos costo sl".split()); print(o[o.sl == 1][["g", "ora", "c", "dv"]].to_string(index=False)); i = pd.to_datetime(o[o.sl == 1].g); print("netto di quei giorni", (s.netto.reindex(i.unique()) * 100).round(2).to_dict())
