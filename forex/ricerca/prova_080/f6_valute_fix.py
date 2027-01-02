"""Famiglia 6: ritorno dopo il cambio di Londra con le esposizioni sommate per valuta e scambiate solo contro dollaro (le gambe opposte si annullano e non pagano)."""
from forex.ricerca.prova_080.motore import *
VAL = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split(); KV = [(ix[v + "USD"], 1) if v + "USD" in ix else (ix["USD" + v], -1) for v in VAL]
def valute(M): return np.stack([s * M[..., j] for j, s in KV], -1)
def a_coppie(W):
    w = np.zeros((len(W), 48))
    for (j, s), k in zip(KV, range(9)): w[:, j] = s * W[:, k]
    return w
if __name__ == "__main__":
    X = np.load(DOVE / "min_lon.npz")["X"]; L = np.log(X); k = lambda m: m - 900; Lv = valute(L); righe = []
    for a in (930, 940, 945):
        r = Lv[:, k(961)] - Lv[:, k(a)]; rel = r - np.nanmean(r, 1, keepdims=True); base = np.repeat(np.nanmean(r, 1, keepdims=True), 9, 1)
        for tipo, x in (("proprio", r), ("relativo", rel), ("dollaro", base)):
            z = zeta(x)
            for u, dg in ((1080, 0), (1200, 0), (60, 1), (240, 1), (420, 1), (480, 1), (540, 1), (600, 1), (720, 1)):
                ff, cl, cv = esito("LO", 960, u, dg); ff = (1 + ff) * prendi(P, posto("LO", 960)) / X[:, k(962)] - 1
                for so in (0, 1, 1.5, 2):
                    for forma in ("segno", "peso"):
                        W = -(np.sign(z) if forma == "segno" else np.clip(z, -3, 3)) * (np.abs(z) >= so); W = W / 9; w = a_coppie(W); v = voto(*conto(w, ff, cl, cv)); righe.append(dict(a=a, tipo=tipo, u=u, dg=dg, so=so, forma=forma, **v))
    t = pd.DataFrame(righe); t.to_csv(DOVE / "f6.csv", index=False); print(len(t)); print(t.sort_values("sh_netto", ascending=False).head(25).to_string(index=False))
    for c in "a tipo u so forma".split(): print(t.groupby(c)[["sh_lordo", "sh_netto", "lordo_bp", "netto_bp"]].mean().round(2).to_string())
