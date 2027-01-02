"""Regole vere (spese, soglie, tre giorni) contro i movimenti fatti quando l'euro-dollaro era poco liquido; confronto con la regola dell'orologio."""
import sys, itertools, numpy as np, pandas as pd
from forex.ricerca.prova_084.serate import *
from forex.ricerca.prova_084.attivita2 import voti

J = JT(H8); DR = np.clip(np.nan_to_num(np.diff(C[:, J].astype(float), axis=0, prepend=np.nan)), -.02, .02)


def mossa(peso, en=19, ore=24, dr=DR):
    i0 = idx(en); ok = np.isfinite(i0) & (i0 > 12 * ore); k = np.where(ok, i0, 12 * ore).astype(int); cs = np.cumsum(dr * np.nan_to_num(np.asarray(peso, float))[:, None], 0); m = cs[k] - cs[k - 12 * ore]; m[~ok] = np.nan
    return np.nan_to_num(m / np.sqrt(pd.DataFrame(m ** 2).rolling(60, min_periods=20).mean().shift(1).to_numpy())), m


if __name__ == "__main__":
    nomi = sys.argv[1].split(","); V = sum(voti(n) for n in nomi) / len(nomi); v = ((V.att + V.prof + V["diff"]) / 3).to_numpy(); sera = np.asarray((loc.hour >= 15) & (loc.hour < 19)); ore = np.asarray(loc.hour)
    print("ore dei passi poco liquidi (<.2):", np.bincount(ore[v < .2], minlength=24).tolist()); out = []
    pesi = {"sera": sera} | {f"liq<{q}": v < q for q in (.1, .15, .2, .25, .3)} | {f"liq<{q} o sera": (v < q) | sera for q in (.15, .25)} | {"liq<.3 e sera": (v < .3) & sera, "liq<.3, sera+notte": (v < .3) & np.asarray((loc.hour >= 15)), "peso .5-liq": np.clip(.5 - v, 0, 1), "peso .35-liq": np.clip(.35 - v, 0, 1)}
    for nome, pe in pesi.items():
        for or_ in (24, 48):
            z, _ = mossa(pe, 19, or_)
            for so, piu in itertools.product((1, 1.5, 2), (1, 2, 4)):
                p = -np.sign(z) * (np.abs(z) > so) / (1 + piu); x, g, c, e = conto(p, idx(19), idx(15, piu), H8, 1 + piu, 5 / (1 + piu)); m = misura(x, g, c, e); out.append((nome, or_, so, piu, *[m[k] for k in ("t", "t-5", "anno%", "disc%", "giorni", "lev", "pb", "sp")], *m["anni"]))
    d = pd.DataFrame(out, columns=["peso", "ore", "soglia", "piu", "t", "t5", "anno", "disc", "giorni", "lev", "pb", "sp", *map(str, range(2016, 2021))]); print(d[d.piu == 2].pivot_table(index="peso", columns=["ore", "soglia"], values="t", sort=False).round(2).to_string()); print(d.sort_values("t", ascending=False).head(12).to_string(index=False))
