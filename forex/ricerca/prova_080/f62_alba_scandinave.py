"""Famiglia 62: le corone svedese e norvegese (e i cambi dell'est) all'alba: il movimento delle ore morte torna indietro quando apre l'Europa? Vicini di ora, lunghezza e durata; chi compra contro chi vende."""
from forex.ricerca.prova_080.f29_gruppi import *
if __name__ == "__main__":
    for nome in ("scand", "est"):
        J = [ix[c] for c in GRU[nome]]; r = []
        for e in range(180, 421, 30):
            for k in (60, 120, 180):
                for u in (420, 480, 510, 540, 600):
                    if u - e < 60: continue
                    lo, ne, lev, b = una_g(e, k, u - e, J, av=10.); g_ = giudica(lo, ne, lev); r.append(dict(e=f"{e // 60}:{e % 60:02d}", k=k, u=f"{u // 60}:{u % 60:02d}", b20=round(b[2020], 2), **g_))
        t = pd.DataFrame(r); print(nome, len(t), "positive", round(float((t.sh_netto > 0).mean()), 2), "media", round(float(t.sh_netto.mean()), 2)); print(t.sort_values("sh_netto", ascending=False).head(8).to_string(index=False).replace("np.float64", ""))
        for e, k, u in ((270, 120, 480), (330, 120, 480), (300, 180, 540)):
            x = (lm(e - 1) - lm(e - 1 - k)) / VG; y = (lm(u) - lm(e)) * 1e4; JJ = [j for j in J if TUTTE[j] != "EURUSD"]; z = x[:, JJ] / np.nanstd(x[:, JJ]); ris = []
            for lato in (1, -1): q = IN[:, None] & (z * -lato > 1) & np.isfinite(y[:, JJ]); ris.append((int(q.sum()), round(float((lato * y[:, JJ])[q].mean()), 2)))
            print("   ", e // 60, e % 60, k, u // 60, "compra", ris[0], "vende", ris[1], "media di tutti", round(float(np.nanmean(y[IN][:, JJ])), 2), "spesa media", round(float(np.nanmean((spesa_a(e)[0] + 2 * spesa_a(e)[1])[IN][:, JJ]) * 1e4), 2))
