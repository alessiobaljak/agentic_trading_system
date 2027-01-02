"""Famiglia 4: il ritorno dopo il cambio di riferimento di Londra (16:00). Inizio e fine della finestra del segnale, ora d'entrata, ora d'uscita, gruppo, soglia."""
from forex.ricerca.prova_080.motore import *
G7 = [ix[c] for c in PRINCIPALI]; SC = [ix[c] for c in ("USDSEK", "USDNOK", "EURSEK", "EURNOK")]
righe = []
for a in (900, 915, 930, 945):
    for b in (955, 960, 965, 970, 975):
        for e in (960, 965, 970, 975, 990):
            if e < b: continue
            zz = zeta(segnale("LO", a, b))
            for u, dg in ((1020, 0), (1080, 0), (1200, 0), (1260, 0), (60, 1), (240, 1), (420, 1), (540, 1), (720, 1), (900, 1)):
                f, cl, cv = esito("LO", e, u, dg)
                for nome, J in (("g7", G7), ("v28", i28), ("v28+s", i28 + SC)):
                    M = np.zeros(48); M[J] = 1
                    for so in (0.5, 1, 1.5, 2):
                        w = -np.sign(zz) * (np.abs(zz) >= so) * M / len(J); righe.append(dict(a=a, b=b, e=e, u=u, dg=dg, gr=nome, so=so, **voto(*conto(w, f, cl, cv))))
t = pd.DataFrame(righe); t.to_csv(DOVE / "f4.csv", index=False); print(len(t)); print(t.sort_values("sh_netto", ascending=False).head(40).to_string(index=False))
for c in "a b e u gr so".split(): print(t.groupby(c)[["sh_lordo", "sh_netto", "lordo_bp", "netto_bp"]].mean().round(2).to_string())
