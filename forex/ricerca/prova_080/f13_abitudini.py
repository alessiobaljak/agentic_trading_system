"""Famiglia 13: un pezzo della giornata continua a fare quello che ha fatto negli ultimi n giorni? (stesso pezzo, tutta la giornata, gli altri pezzi), su tutte le coppie non legate."""
from forex.ricerca.prova_080.motore import *
TUT = [ix[c] for c in TUTTE if c not in LEGATE]; GR = {"g7": [ix[c] for c in PRINCIPALI], "v28": i28, "altre": [j for j in TUT if j not in i28]}
if __name__ == "__main__":
    righe = []; ore = [30, 120, 240, 420, 480, 570, 660, 780, 870, 962 - 2, 1080, 1200]
    for a in ore:
        for d in (60, 120, 240, 360, 480, 720, 960, 1440):
            u = a + d; dg, um = u // 1440, u % 1440
            if 1230 <= um < 1440: continue
            f, cl, cv = esito("LO", a, um, dg); F = pd.DataFrame(f); tot = pd.DataFrame(np.log(prendi(S, posto("LO", a))))
            vol = F.rolling(60, min_periods=40).std().shift(1 + dg).to_numpy()
            for n in (5, 20, 60, 250):
                stesso = (F.rolling(n, min_periods=n // 2).mean().shift(1 + dg)).to_numpy(); giorno_ = ((tot - tot.shift(n)) / n).to_numpy(); altro = giorno_ - stesso
                for nome, s in (("stesso", stesso), ("giorno", giorno_), ("altri", altro)):
                    z = s / vol * n ** .5
                    for gr, J in GR.items():
                        M = np.zeros(48); M[J] = 1
                        for so in (0.0, 1.0, 2.0):
                            w = np.sign(z) * (np.abs(z) > so) * M / len(J); lo, ne, nn, gg_ = conto(w, f, cl, cv); v = voto(lo, ne, nn, gg_); lo2, ne2, _, _ = conto(-w, f, cl, cv); v2 = voto(lo2, ne2, nn, gg_)
                            for segno, x in ((1, v), (-1, v2)): righe.append(dict(a=a, d=d, n=n, seg=nome, gr=gr, so=so, verso=segno, **x))
    t = pd.DataFrame(righe); t.to_csv(DOVE / "f13.csv", index=False); print(len(t)); print(t.sort_values("sh_netto", ascending=False).head(30).to_string(index=False)); print(t.sort_values("sh_lordo", ascending=False).head(25).to_string(index=False))
