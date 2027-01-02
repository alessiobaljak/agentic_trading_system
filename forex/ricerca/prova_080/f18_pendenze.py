"""Famiglia 18: pendenza del seguito/ritorno a ogni quarto d'ora di Londra, per lunghezza del movimento e durata, tutte le coppie insieme (t contato per giorni)."""
from forex.ricerca.prova_080.f16_forma import *
if __name__ == "__main__":
    vg = pd.DataFrame(np.log(p(960))).diff().rolling(60, min_periods=40).std().shift(1).to_numpy()[IN][:, BU]; M2 = np.log(np.asarray(M[IN][:, :, BU], "f4")); A = GA[IN]; righe = []
    def q(m): return M2[:, m] if m < 1440 else np.concatenate([M2[1:, m - 1440], np.full((1, len(BU)), np.nan, "f4")])
    def qi(m): return M2[:, m] if m >= 0 else np.concatenate([np.full((1, len(BU)), np.nan, "f4"), M2[:-1, m + 1440]])
    for e in list(range(15, 1245, 15)) + [962, 800, 812]:
        for k in (5, 15, 30, 60, 120, 240, 480, 960):
            x = np.clip((qi(e - 1) - qi(e - 1 - k)) / vg, -3, 3)
            for h in (120, 240, 480, 960):
                u = e + h; 
                if 1245 < u < 1440 + 30: continue
                y = np.clip((q(u) - q(e)) / vg, -5, 5); ok = np.isfinite(x) & np.isfinite(y); num = np.where(ok, x * y, 0).sum(1); xx = np.where(ok, x * x, 0).sum(1); b = num.sum() / xx.sum(); t = num.sum() / np.sqrt(((num - b * xx) ** 2).sum()); sx = np.sqrt(xx.sum() / ok.sum())
                righe.append((e, k, h, b, t, abs(b) * sx, *[num[A == a].sum() / xx[A == a].sum() for a in range(2016, 2021)]))
    t = pd.DataFrame(righe, columns="e k h b t forza a16 a17 a18 a19 a20".split()); t["ora"] = [f"{x // 60:02d}:{x % 60:02d}" for x in t.e]; t["ug"] = np.abs(np.sign(t[["a16", "a17", "a18", "a19", "a20"]]).sum(axis=1)); t.to_csv(DOVE / "f18.csv", index=False)
    print(len(t), (t.t.abs() > 3).sum(), (t.t.abs() > 4).sum()); q5 = t[t.ug == 5]; print(q5.reindex(q5.t.abs().sort_values(ascending=False).index).head(60)[["ora", "k", "h", "b", "t", "forza", "a16", "a17", "a18", "a19", "a20"]].round(3).to_string(index=False))
