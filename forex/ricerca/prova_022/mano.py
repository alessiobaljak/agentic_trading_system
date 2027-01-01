"""Controllo a mano di un acquisto, una vendita e una protezione (coppie diverse, scelte a caso col seme), rifatti senza sim.py."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_022.comune import *
from forex.ricerca.prova_022.corri import candidati, GRUPPO
from forex.ricerca.prova_022.sim import Coppia


def a_mano(coppia, slot, lato, passo):
    m = dati.minuti(coppia)
    ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
    giorno_scambio = pd.Timestamp("1970-01-01") + pd.Timedelta(days=int(slot // 6))
    ora = (17 + int(slot % 6) * 4) % 24
    inizio = (giorno_scambio - pd.Timedelta(days=1 if ora >= 17 else 0) + pd.Timedelta(hours=ora)).tz_localize("America/New_York")
    fine = inizio + pd.Timedelta(hours=4) - (pd.Timedelta(minutes=10) if ora == 13 else pd.Timedelta(0))
    e = int(np.argmax(ny >= inizio))
    x = int(np.argmax(ny >= fine))
    s = spese.scarto(coppia)

    def costo(j):
        d = spese.differenza(coppia, m.index[j:j + 1])[0]
        t = ny[j]
        fissi = []
        for zona, ore in (("America/New_York", ("08:30", "10:00", "14:00")), ("Europe/London", ("07:00" if t.year >= 2020 else "09:30", "12:00")),
                          ("Europe/Berlin", ("13:45" if t < pd.Timestamp("2022-07-01", tz="America/New_York") else "14:15",))):
            loc = t.tz_convert(zona)
            fissi += [abs((loc - loc.normalize() - pd.Timedelta(o + ":00")).total_seconds()) <= 300 for o in ore]
        f = 3 if any(fissi) else 1
        return d * f, s * f

    de, se = costo(e)
    o_e = float(m.o.iloc[e])
    paga = o_e * (1 + de) * (1 + se) if lato > 0 else o_e * (1 - se)
    livello = paga - 3 * passo if lato > 0 else paga + 3 * passo
    prot, j, bid = False, x, float(m.o.iloc[x])
    for i in range(e, x):
        di, _ = costo(i)
        if (lato > 0 and m.l.iloc[i] <= livello) or (lato < 0 and m.h.iloc[i] * (1 + di) >= livello):
            prot, j = True, i
            ap = float(m.o.iloc[i])
            bid = (ap if ap <= livello else livello) if lato > 0 else (ap if ap * (1 + di) >= livello else livello / (1 + di))
            break
    dj, sj = costo(j)
    netto = bid * (1 - sj) / paga - 1 if lato > 0 else 1 - bid * (1 + dj) * (1 + sj) / paga
    return {"inizio_ny": str(inizio), "entrata_ny": str(ny[e]), "uscita_ny": str(ny[j]), "prezzo_entrata": o_e, "prezzo_uscita": bid, "differenza": de if lato > 0 else dj,
            "scarto_entrata": se, "scarto_uscita": sj, "passo": passo, "protezione": prot, "netto": netto}


def main():
    cand, _ = candidati(["A"])
    t = cand["A"]
    r = np.random.default_rng(SEME)
    coppie = list(r.permutation(GRUPPO))
    scelte, cerco = [], ["acquisto", "vendita", "protezione"]
    righe = []
    for c in coppie:
        if not cerco:
            break
        q = t[t.coppia == c].reset_index(drop=True)
        if not len(q):
            continue
        u = Coppia(c).simula(q.slot.to_numpy(), 4, q.lato.to_numpy(), q.passo.to_numpy(), percorsi=False)
        tipo = cerco[0]
        buoni = np.flatnonzero(u.protezione.to_numpy() if tipo == "protezione" else (~u.protezione.to_numpy() & (q.lato.to_numpy() == (1 if tipo == "acquisto" else -1))))
        if not len(buoni):
            continue
        i = int(r.choice(buoni))
        a = a_mano(c, int(q.slot[i]), int(q.lato[i]), float(q.passo[i]))
        print(tipo, c, q.lato[i], {k: a[k] for k in a if k != "netto"})
        print("   netto a mano %.8f, netto programma %.8f, uguali %s" % (a["netto"], u.netto[i], np.isclose(a["netto"], u.netto[i], atol=1e-7, rtol=0)))
        righe.append({"tipo": tipo, "coppia": c, "lato": int(q.lato[i]), "entrata_ny": a["entrata_ny"], "uscita_ny": a["uscita_ny"],
                      "netto_a_mano": a["netto"], "netto_programma": u.netto[i], "uscita_in_protezione": a["protezione"]})
        cerco.pop(0)
    pd.DataFrame(righe).to_csv(QUI / "controllo_mano.csv", index=False)


if __name__ == "__main__":
    main()
