"""Famiglia 15: il ritorno dopo il cambio di Londra coppia per coppia (segnale 15:30-16:01, entrata 16:02), per soglia e uscita."""
from forex.ricerca.prova_080.motore import *
M = np.load(DOVE / "min1.npy", mmap_mode="r"); p = lambda m: np.asarray(M[:, m], "f8")
def fix(a=930, b=961, e=962, u=540, dg=1):
    z = zeta(np.log(p(b) / p(a))); ff, cl, cv = esito("LO", 960, u, dg); ff = (1 + ff) * prendi(P, posto("LO", 960)) / p(e) - 1; return z, ff, cl, cv
if __name__ == "__main__":
    righe = []
    for u, dg in ((1080, 0), (1200, 0), (420, 1), (540, 1), (720, 1)):
        z, ff, cl, cv = fix(u=u, dg=dg)
        for so in (1, 1.5, 2):
            for c in TUTTE:
                if c in LEGATE: continue
                w = np.zeros((len(GG), 48)); j = ix[c]; w[:, j] = -np.sign(z[:, j]) * (np.abs(z[:, j]) >= so); righe.append(dict(c=c, u=u, so=so, **voto(*conto(w, ff, cl, cv))))
    t = pd.DataFrame(righe); t.to_csv(DOVE / "f15.csv", index=False); q = t[(t.u == 540) & (t.so == 1.5)].sort_values("sh_netto", ascending=False); print(q.drop(columns=["u", "so"]).to_string(index=False))
    print(t.pivot_table(index="c", columns=["so", "u"], values="lordo_bp").round(1).to_string())
