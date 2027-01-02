"""Famiglia 12: emergenti e scandinave dentro il giorno: ora fissa per direzione, da sola e solo quando va nel verso della tendenza degli ultimi n giorni."""
from forex.ricerca.prova_080.motore import *
COP = ["USDTRY", "EURTRY", "USDZAR", "USDMXN", "USDPLN", "USDHUF", "USDCZK", "EURPLN", "EURHUF", "USDNOK", "USDSEK", "EURNOK", "EURSEK", "ZARJPY", "USDSGD"]
if __name__ == "__main__":
    righe = []
    for e in range(0, 1260, 60):
        for d in (120, 240, 360, 480, 600, 720, 1440):
            u = e + d; dg, um = u // 1440, u % 1440
            if 1230 <= um < 1440 or 1200 <= e: continue
            f, cl, cv = esito("LO", e, um, dg); ps = prendi(S, posto("LO", e))
            for c in COP:
                j = ix[c]
                for cond in ("sempre", "t5", "t20", "t60", "g1"):
                    pj = pd.Series(ps[:, j])
                    dirz = np.ones(len(GG)) if cond == "sempre" else np.sign(pj / pj.shift({"t5": 5, "t20": 20, "t60": 60, "g1": 1}[cond]) - 1).to_numpy()
                    for lato in (1, -1):
                        s = dirz * lato; c_ = np.where(s > 0, cl[:, j], cv[:, j]); x = s * f[:, j]; ok = IN & np.isfinite(x) & np.isfinite(c_); x, c_ = x[ok], c_[ok]; y = x - c_
                        if len(y) < 500: continue
                        righe.append((c, e // 60, um // 60, d // 60, cond, lato, len(y), x.mean() * 1e4, c_.mean() * 1e4, y.mean() * 1e4, x.mean() / x.std() * len(x) ** .5, y.mean() / y.std() * 260 ** .5, *[round(y[GA[ok] == a].sum() * 100, 1) for a in range(2016, 2021)]))
    t = pd.DataFrame(righe, columns="coppia e u d cond lato n lordo costo netto t_lordo sh_netto a16 a17 a18 a19 a20".split()); t.to_csv(DOVE / "f12.csv", index=False); print(len(t)); print(t.sort_values("sh_netto", ascending=False).head(45).round(2).to_string(index=False))
