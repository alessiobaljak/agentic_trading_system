"""Famiglia 35: la stessa ricerca della famiglia 22 con i segnali mescolati fra i giorni dello stesso anno (le coppie restano insieme). Uso: f35 seme | f35 fix N"""
import sys
from forex.ricerca.prova_080.f34_abitudini_ottime import *
def mescola(seme):
    r = np.random.default_rng(seme); i = np.arange(len(GG))
    for a in np.unique(GA): q = np.where(GA == a)[0]; i[q] = r.permutation(q)
    return i
def una_m(e, k, h, perm, J=G10P, av=25.):
    u = e + h; x = (lm(e - 1) - lm(e - 1 - k)) / VG; x = x[perm] * VG; y = lm(u) - lm(e); b = {a: pendenza(x, y, J if J is G10P else G10P, a) for a in range(2016, 2021)}; return tratto(x * np.array([b.get(a, 0) for a in GA])[:, None], e, u, J, av=av)
if __name__ == "__main__":
    if sys.argv[1] == "fix":
        r = [giudica(*una_m(962, 31, 1018, mescola(1000 + s), TUTTE_BU, 10.))["sh_netto"] for s in range(int(sys.argv[2]))]; print("solo cambio di Londra, mescolato:", len(r), "media", np.mean(r).round(2), "quantili 5 50 95 99 max", np.quantile(r, [.05, .5, .95, .99, 1]).round(2)); np.save(DOVE / "f35_fix.npy", r); sys.exit()
    s = int(sys.argv[1]); perm = mescola(s); righe = []
    for e in sorted(list(range(15, 1245, 15)) + [589, 796, 962, 811]):
        for k in (5, 15, 30, 60, 240):
            for h in (60, 180, 480, 960):
                if 1245 < e + h < 1450: continue
                righe.append(dict(e=e, k=k, h=h, **giudica(*una_m(e, k, h, perm))))
    t = pd.DataFrame(righe); t.to_csv(DOVE / f"f35_{s}.csv", index=False); print(s, len(t), t.sort_values("sh_netto", ascending=False).head(3)[["e", "k", "h", "sh_lordo", "sh_netto", "anno", "leva"]].to_string(index=False)); q = t[t.leva > .1]; print("con leva media oltre 0,1:", len(q), q.sh_netto.max())
