"""Prova 180 (REGOLE.md): SPY intero piu' la notte fra azioni (176 V2) per una quota q del conto. Uso: python3 -m stock.ricerca.prova_180.prova"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
from stock.ricerca.prova_176.conto_vero import conto, riga
RIS = Path(__file__).with_name("risultati"); K, N, DEBITO = 1e4, 25, .0675


def notte(Z, q, e):
    """Solo la notte, senza interessi sui contanti (conto() li aggiunge per la quota ferma)."""
    x, _ = conto(Z, K, q, N, e); c = pd.Series(np.asarray(contanti_giornalieri(x.index)), index=x.index).ffill().fillna(0); return x - c * max(0.0, 1 - q / 2), x


def a_caso(Z, q, e, giri=200, seme=180):
    """Rendimento della notte con 25 comprati e 25 venduti presi a caso fra i titoli che la V2 poteva prendere (stessi filtri)."""
    fetta = K * q / 2 / N; z = Z[Z.P1 * 1.01 <= fetta].sort_values("g"); qta = np.floor(fetta / (z.P1 * 1.01)); base = (qta * z.ch / K).to_numpy(); y = z.y.fillna(0).to_numpy(); lu = base * (y - Q.SEC - 2 * e); co = base * (-y - Q.SEC - Q.PRESTITO / 360 * z.giorni.to_numpy() - 2 * e)
    ok = ~(z.giu.to_numpy() < Q.SSR); g = z.g.to_numpy(); tagli = np.flatnonzero(np.r_[True, g[1:] != g[:-1]]); fin = np.r_[tagli[1:], len(g)]; rng = np.random.default_rng(seme); R = np.zeros((giri, len(tagli)))
    for j, (a, b) in enumerate(zip(tagli, fin)):
        if b - a < 2 * N + 20: continue
        vend = np.flatnonzero(ok[a:b]) + a
        for s in range(giri): l = rng.choice(b - a, N, replace=False) + a; c = rng.choice(vend, N, replace=False); R[s, j] = lu[l].sum() + co[c].sum()
    return pd.DataFrame(R.T, index=pd.DatetimeIndex(g[tagli]))


def main():
    pd.set_option("display.width", 240, "display.max_columns", 30); R, S, C, D = {}, {}, {}, {}
    spy = pd.concat([pd.read_parquet(Q.DATI / f"p172_{e}.parquet", columns=["g", "spy_cc"]) for e in TAV]).drop_duplicates("g").set_index("g").spy_cc
    for et, f in TAV.items():
        Z = prudente(pd.read_parquet(f)); Z = Z[Z.g.isin(spy.dropna().index)]; gg = Z.groupby("g").giorni.first(); w = spy.reindex(gg.index); deb = lambda q: q / 2 * DEBITO / 360 * gg
        V = {"SPY da solo": w}
        for q in (.5, 1):
            for e in (1e-4, 2e-4): V[f"SPY + notte q={q:g}, {1e4*e:g} pb"] = w + notte(Z, q, e)[0] - deb(q)
        for L in (1, 1.5): V[f"notte da sola, leva {L:g}, 1 pb"] = notte(Z, L, 1e-4)[1]
        V["meta' SPY e meta' notte, 1 pb"] = .5 * w + notte(Z, .5, 1e-4)[0]
        peg = w.nsmallest(20).index
        for k, x in V.items():
            x = x.fillna(0); a = {str(y): 100 * ((1 + v).prod() - 1) for y, v in x.groupby(x.index.year)}; m = (1 + x).groupby(x.index.to_period("M")).prod() - 1
            R[(et, k)] = {**{c: v for c, v in riga(x).items() if c in ("annuo", "sharpe", "giorni", "mesi", "peggiore", "discesa")}, "mese_peggiore": 100 * m.min(), "20 giorni peggiori SPY": 100 * x[peg].sum(), **a}; S[(et, k)] = x
        r0 = V["SPY + notte q=1, 1 pb"]; caso = a_caso(Z, 1, 1e-4).reindex(w.index).fillna(0).add(w - deb(1), axis=0).fillna(0); dis = lambda x: ((1 + x).cumprod() / (1 + x).cumprod().cummax().clip(lower=1) - 1).min(); an = lambda x: (1 + x).prod()
        C[et] = (an(caso) > an(w)) & (dis(caso) >= dis(w)); D[et] = bool(an(r0) > an(w) and dis(r0) >= dis(w)); print(et, "riferimento passa:", D[et], "| a caso passa", int(C[et].sum()), "su 200", "| correlazione notte-SPY", round(notte(Z, 1, 1e-4)[0].corr(w), 2), flush=True)
    print("LETTURA:", all(D.values()), "| a caso, tutti e due i periodi:", int((C["sviluppo"] & C["chiuso"]).sum()), "su 200")
    R = pd.DataFrame(R).T; R.to_csv(RIS / "tabella.csv"); pd.concat(S).to_frame("rendimento").to_csv(RIS / "serie.csv.gz"); print(R.round(1).to_string())


if __name__ == "__main__": main()
