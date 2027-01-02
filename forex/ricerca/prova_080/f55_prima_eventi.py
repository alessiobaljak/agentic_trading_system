"""Famiglia 55: il dollaro e ogni valuta nel giorno prima di un evento programmato (decisioni delle banche centrali, occupati e prezzi americani), dal cambio di Londra del giorno prima."""
from forex.ricerca.prova_080.f38_fine_mese import *
def riga(n, y, q):
    i = q & IN & np.isfinite(y); x = y[i]; print(f"{n:58s} n {i.sum():4d} bp {x.mean():6.1f} t {x.mean() / x.std() * i.sum() ** .5:5.1f}", [round(float(x[GA[i] == a].mean()), 1) for a in range(2016, 2021)])
if __name__ == "__main__":
    R_ = ar.riunioni(); c = ar.calendario_economico(); BAS = lambda y: V9(y)[:, :7].mean(1) * 1e4
    ev = {b: pd.DatetimeIndex(pd.to_datetime(R_[R_.banca == b].data)) for b in sorted(R_.banca.unique())}
    for n, e in (("occupati USA", "Non-Farm Employment Change"), ("prezzi USA", "Core CPI m/m"), ("vendite USA", "Core Retail Sales m/m"), ("PIL USA", "Advance GDP q/q"), ("ISM", "ISM Manufacturing PMI")): ev[n] = pd.DatetimeIndex(c[(c.Currency == "USD") & (c.Event == e)].giorno)
    domani = lambda d: np.r_[GG.isin(d)[1:], False]
    for n, d in ev.items():
        q = domani(d)
        for u, t in ((540, "9:00"), (795, "13:15"), (961, "16:01"), (1125, "18:45")): riga(f"{n}: dollaro giu, 16:02 del giorno prima -> {t}", BAS(dopo(lg(u)) - lg(962)), q)
        riga(f"{n}: dollaro giu, 9:00 del giorno prima -> 16:01", BAS(lg(961) - lg(540)), q); riga(f"{n}: dollaro giu, dopo: 20:30 -> 16:01 del giorno dopo", BAS(dopo(lg(961)) - lg(1230)), GG.isin(d))
    for b, v in {"BCE": "EUR", "BOE": "GBP", "BOJ": "JPY", "NORGES": "NOK", "RBA": "AUD", "RIKSBANK": "SEK", "SNB": "CHF"}.items():
        i = VAL.index(v); y = lambda u: (V9(dopo(lg(u)) - lg(962))[:, i] * 1e4 - BAS(dopo(lg(u)) - lg(962))); u = {"BCE": 720, "BOE": 700, "BOJ": 120, "NORGES": 530, "RBA": 200, "RIKSBANK": 500, "SNB": 500}[b]; riga(f"{b}: {v} contro le altre, 16:02 -> poco prima", y(u), domani(ev[b]))
