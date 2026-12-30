"""Prova 237, verifiche dopo il calcolo (nessuna versione nuova): V1 rifatta a parte, un titolo alla volta, con un ciclo semplice; 100 entrate e 100 uscite a caso (seme 237) controllate sulle barre al minuto."""
import numpy as np
import pandas as pd
from stock.ricerca.prova_237.prova import Dati, RIS
from stock.ricerca.prova_237.minuti import seduta

if __name__ == "__main__":
    D = Dati(); o = pd.read_csv(RIS / "operazioni_V1.csv", parse_dates=["entrata", "uscita"]); diverse = 0; R = []
    for i, n in enumerate(D.nomi):
        b = pd.DataFrame({k: getattr(D, k)[:, i] for k in "OHLC"}, index=D.cal).dropna(); dentro, mie = None, []
        ok = pd.Series(D.elig[:, i], index=D.cal)
        for j in range(20, len(b)):
            g = b.index[j]
            if g < D.cal[D.T0]: continue
            if dentro is None:
                if ok[g] and b.H.iloc[j] > b.H.iloc[j - 20:j].max(): dentro = (g, max(b.O.iloc[j], b.H.iloc[j - 20:j].max()))
            elif b.L.iloc[j] < b.L.iloc[j - 10:j].min():
                mie.append((dentro[0], g, min(b.O.iloc[j], b.L.iloc[j - 10:j].min()) / dentro[1] - 1)); dentro = None
        if dentro is not None: mie.append((dentro[0], b.index[-1], b.C.iloc[-1] / dentro[1] - 1))
        loro = o[o.titolo == n]; a = [(x.entrata, x.uscita) for x in loro.itertuples()]
        diverse += len(set(a) ^ {(m[0], m[1]) for m in mie})
    print("V1 rifatta a parte: entrate/uscite diverse", diverse)
    rng = np.random.default_rng(237)
    for tipo in ("entrata", "uscita"):
        k = o[~o.aperta] if tipo == "uscita" else o
        for x in k.iloc[rng.choice(len(k), 100, replace=False)].itertuples():
            i = D.nomi.index(x.titolo); g = getattr(x, tipo); t = D.cal.get_loc(g); s = sorted(D.S[x.titolo]["simboli"])[-1]
            hm, lm = seduta(x.titolo, str(g.date()))
            prima = D.H[:t, i] if tipo == "entrata" else D.L[:t, i]; prima = prima[~np.isnan(prima)]
            liv = prima[-20:].max() if tipo == "entrata" else prima[-10:].min()
            if hm is None: R.append((tipo, x.titolo, g.date(), "senza minuti", "")); continue
            # confronto in proporzione al massimo/minimo del giorno: le barre al minuto hanno un'altra base di correzione
            est = hm if tipo == "entrata" else lm; giorno = D.H[t, i] if tipo == "entrata" else D.L[t, i]
            base = D.S[x.titolo]["all"].loc[g, "h" if tipo == "entrata" else "l"] / giorno
            est = est / base; passa = est > liv * 1.00001 if tipo == "entrata" else est < liv * .99999
            R.append((tipo, x.titolo, g.date(), "ok" if passa else "livello non superato in seduta", round(float(est / liv - 1), 4)))
    v = pd.DataFrame(R, columns=["tipo", "titolo", "giorno", "esito", "scarto_dal_livello"]); v.to_csv(RIS / "verifica_minuti.csv", index=False)
    print(v.groupby(["tipo", "esito"]).size().to_dict())
    print(v[v.esito != "ok"].head(8).to_string(index=False))
