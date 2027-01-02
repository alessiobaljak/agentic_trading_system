"""Famiglia 53: se la differenza fra i prezzi attorno al cambio di Londra fosse il triplo di quella media dell'ora (ogni giorno, solo agli ordini delle 16:01), con quote che lo sanno e con quote che non lo sanno."""
from forex.ricerca.prova_080.prove import *
if __name__ == "__main__":
    d = dati(); vera = R.forti; prima = {N: calcola(RICETTE[N], d) for N in (1, 2, 3)}; R.forti = lambda t: vera(t) | (np.asarray(t.tz_localize("UTC").tz_convert("Europe/London").hour * 60 + t.tz_localize("UTC").tz_convert("Europe/London").minute) == DECISIONE)
    g = giorni_di_scambio(); t = istanti(g, DECISIONE); f0 = vera(t)
    for N in (1, 2, 3):
        prova(f"ricetta {N}, spesa per 3 alle 16:01", RICETTE[N], d)
        o = pd.DataFrame(prima[N][1], columns="g ora c dv pos costo sl".split()); o = o[o.ora == "16:01"]; o["g"] = pd.to_datetime(o.g); piu = np.zeros(len(g))
        for c, x in o.groupby("c"):
            i = g.get_indexer(x.g); k = spese.differenza(c, t[i], np.ones(len(i), bool)) - spese.differenza(c, t[i], f0[i]); dv = x.dv.to_numpy(); np.add.at(piu, i, np.maximum(dv, 0) * k + np.abs(dv) * spese.scarto(c) * np.where(f0[i], 0, 2))
        s = prima[N][0].copy(); s["netto"] = s.netto - piu[g.get_indexer(s.index)]; print("   spesa in piu, punti l'anno", round(piu.sum() * 20, 1)); print(f"ricetta {N}, quote che non lo sanno         ", voto(s))
