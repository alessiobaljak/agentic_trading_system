"""Prova 018: tre operazioni scelte a caso (seme 18), coppie diverse, più una protezione e una notte quando ci sono, rifatte a mano minuto per minuto e confrontate con motore.simula. I prezzi solo a schermo."""
from __future__ import annotations
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_018 import motore, segnali


def a_mano(c: str, giorno: pd.Timestamp, lato: int) -> dict:
    d = dati.minuti(c, [giorno.year])
    d.index = d.index.tz_localize("UTC").tz_convert("America/New_York")
    alle = lambda hm: pd.Timestamp(f"{giorno.date()} {hm}", tz="America/New_York")
    entrata = d[alle("05:00"):alle("05:30")].iloc[0]; te = entrata.name; pin = entrata["o"]
    g = dati.giorni(c); g = g[g.index < giorno].tail(15)
    tr = [max(g["h"].iat[i] - g["l"].iat[i], abs(g["h"].iat[i] - g["c"].iat[i - 1]), abs(g["l"].iat[i] - g["c"].iat[i - 1])) for i in range(1, 15)]
    dist = sum(tr) / 14

    def notizia(t):
        for fuso, hm in [("America/New_York", "08:30"), ("America/New_York", "10:00"), ("America/New_York", "14:00"), ("Europe/London", "07:00"), ("Europe/London", "12:00"), ("Europe/Berlin", "14:15")]:
            l = t.tz_convert(fuso)
            if abs((l - pd.Timestamp(f"{l.date()} {hm}", tz=fuso)).total_seconds()) <= 300: return 3
        return 1

    dif = lambda t: float(spese.differenza(c, [t.tz_convert("UTC")])[0]) * notizia(t)
    liv = pin * (1 + dif(te)) - dist if lato == 1 else pin + dist
    uscita = None
    for t, r in d[te:alle("16:00") - pd.Timedelta("1min")].iterrows():
        if lato == 1 and r["l"] <= liv: uscita = (t, r["o"] if r["o"] <= liv else liv, "stop"); break
        if lato == -1 and r["h"] * (1 + dif(t)) >= liv: uscita = (t, r["o"] if r["o"] * (1 + dif(t)) >= liv else liv / (1 + dif(t)), "stop"); break
    if uscita is None:
        r = d[alle("16:00"):].iloc[0]; uscita = (r.name, r["o"], "ora")
    tu, pout, perche = uscita
    q = c[3:]; fx = dati.in_dollari(q); cin = cout = fx[fx.index < giorno].iloc[-1]
    val = pout / pin * cout / cin
    lordo = lato * (pout / pin - 1) * cout / cin
    modo_a = (dif(te) + dif(tu) * val) / 2; modo_b = dif(te) if lato == 1 else dif(tu) * val
    scarto = spese.scarto(c) * (notizia(te) + notizia(tu) * val)
    passa_notte = (tu + pd.Timedelta(hours=7)).date() > giorno.date()
    inte = float(spese.notte(c, [giorno], lato)[0]) if passa_notte else 0.0
    print(c, giorno.date(), "lato", lato, "| entrata", te, "prezzo", pin, "| distanza", round(dist, 5), "livello", round(liv, 5), "| uscita", tu, pout, perche,
          "| differenza entrata/uscita", round(dif(te), 6), round(dif(tu), 6), "| cambio", round(cin, 6), round(cout, 6))
    return {"lordo": lordo, "diff_a": modo_a, "diff_b": modo_b, "scarto": scarto, "interessi": inte, "netto": lordo - max(modo_a, modo_b) - scarto + inte, "perche": perche, "te": te, "tu": tu}


if __name__ == "__main__":
    gruppo, _ = segnali.segnali(2)
    rng = np.random.default_rng(18); scelte, viste = [], set()
    for i in rng.permutation(len(gruppo)):
        r = gruppo.iloc[i]
        if r.coppia in viste: continue
        # una per coppia
        viste.add(r.coppia); scelte.append(r)
        if len(scelte) == 3: break
    # più: una protezione scattata su una vendita e, se esiste, un'operazione che paga la notte (fra tutte le operazioni possibili dei segnali)
    for filtro in ("protezione", "notte"):
        for i in rng.permutation(len(gruppo)):
            r = gruppo.iloc[i]
            if r.coppia in viste: continue
            m = pd.read_parquet(motore.LAVORO / f"simula_{r.coppia}.parquet")
            m = m[(m.giorno == r.giorno) & (m.lato == r.lato) & (m.doppia == 1)]
            if len(m) and (bool(m.stop.iat[0]) and r.lato == -1 if filtro == "protezione" else m.interessi.iat[0] != 0):
                viste.add(r.coppia); scelte.append(r); break
        else:
            print("nessuna operazione del gruppo B con", filtro)
    righe = []
    for r in scelte:
        mano = a_mano(r.coppia, r.giorno, int(r.lato))
        m = motore.simula(r.coppia); m = m[(m.giorno == r.giorno) & (m.lato == r.lato) & (m.doppia == 1)].iloc[0]
        scarti = {k: float(m[k] - mano[k]) for k in ("lordo", "diff_a", "diff_b", "scarto", "interessi", "netto")}
        stessa = m.uscita == mano["tu"].tz_convert("UTC").tz_localize(None) and m.entrata == mano["te"].tz_convert("UTC").tz_localize(None)
        righe.append({"coppia": r.coppia, "giorno": r.giorno.date(), "lato": int(r.lato), "entrata_NY": mano["te"].strftime("%H:%M"), "uscita_NY": mano["tu"].strftime("%H:%M"),
                      "uscita": mano["perche"], "lordo": mano["lordo"], "differenza": max(mano["diff_a"], mano["diff_b"]), "scarto": mano["scarto"], "interessi": mano["interessi"],
                      "netto": mano["netto"], "stessi_istanti": bool(stessa), "scarto_max_col_motore": max(abs(v) for v in scarti.values())})
    t = pd.DataFrame(righe); t.to_csv(motore.LAVORO.parent / "p018" / "controllo_tre.csv", index=False)
    print(t.to_string(index=False))
