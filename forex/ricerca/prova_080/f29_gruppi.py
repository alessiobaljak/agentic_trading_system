"""Famiglia 29: la scansione della famiglia 22 su gruppi piu piccoli, ognuno con la sua pendenza: yen, Oceania e Singapore, scandinave, Europa dell'est, emergenti lontane. Uso: f29 parte di"""
import sys
from forex.ricerca.prova_080 import f22_scansione as f22
from forex.ricerca.prova_080.f22_scansione import *
GRU = {"yen": ["USDJPY", "EURJPY", "GBPJPY", "AUDJPY", "NZDJPY", "CADJPY", "CHFJPY", "SGDJPY"], "oceania": ["AUDUSD", "NZDUSD", "AUDNZD", "AUDCAD", "NZDCAD", "USDSGD", "AUDJPY", "EURAUD", "GBPAUD"],
       "scand": ["EURNOK", "EURSEK", "USDNOK", "USDSEK", "EURUSD"], "est": ["EURPLN", "EURHUF", "USDPLN", "USDHUF", "USDCZK", "EURCZK", "EURUSD"], "lontane": ["USDMXN", "USDZAR", "ZARJPY", "USDTRY", "EURTRY", "USDJPY", "EURUSD"], "europa": ["EURUSD", "GBPUSD", "USDCHF", "EURGBP", "EURCHF", "GBPCHF"]}
def una_g(e, k, h, J, av=25.):
    u = e + h; x = lm(e - 1) - lm(e - 1 - k); y = lm(u) - lm(e); bet = {a: pendenza(x, y, J, a) for a in range(2016, 2021)}; alfa = x * np.array([bet.get(a, 0) for a in GA])[:, None]
    if u >= 1440: return (*corsa([alfa], [e], u - 1440, J, av=av), bet)
    pr = [p(e), p(u)]; d = [spesa_a(e), spesa_a(u)]; ff = pr[1] / pr[0] - 1; ff = np.where(np.abs(ff) < .15, ff, np.nan); C = covarianze(ff, sposta=1); z = np.zeros((len(GG), len(J)))
    lo, co, nt, lev, W = stadi(np.stack([alfa[:, J]]), np.stack([x_[:, J] for x_ in pr]), np.stack([x_[0][:, J] for x_ in d]), np.stack([x_[1][:, J] for x_ in d]), z, z, C[:, J][:, :, J], av, 5.0, GA >= 2016); return lo, lo - co, lev, bet
if __name__ == "__main__":
    parte, di = int(sys.argv[1]), int(sys.argv[2]); righe = []; E = sorted(list(range(15, 1245, 15)) + [56, 116, 76, 136, 797, 962])
    for e in E[parte::di]:
        for k in (5, 30, 120):
            for h in (60, 180, 480, 960):
                u = e + h
                if 1245 < u < 1450: continue
                for nome, cc in GRU.items():
                    lo, ne, lev, bet = una_g(e, k, h, [ix[c] for c in cc]); righe.append(dict(gr=nome, e=e, k=k, h=h, b20=round(bet[2020], 3), **giudica(lo, ne, lev)))
        pd.DataFrame(righe).to_csv(DOVE / f"f29_{parte}.csv", index=False)
    print("fatto")
