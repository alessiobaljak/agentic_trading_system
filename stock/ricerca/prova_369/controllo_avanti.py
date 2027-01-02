"""Controllo 1: guastati i prezzi (titoli, fondi e SPY) da una data in poi, mattoni, universo, candidati, regole scelte e conto di prima non cambiano.
Non stampa rendimenti: solo quante differenze. Un taglio per processo, uno alla volta (memoria). Scrive controllo_avanti.txt."""
import gc, json, os, pickle, resource, subprocess, sys
import mattoni as MT
import numpy as np, pandas as pd
import scelta, conto

QUI = "/home/user/agentic_trading_system/stock/ricerca/prova_369/"
TMP = MT.D + "p369/tmp/"
TAGLI = ["%d-01-01" % a for a in range(2016, 2025)] + ["2022-07-01"]


def righe(B, prima):
    g = B["g"]; m = B["giorni"][g] < prima
    t = pd.DataFrame(B["M"][m])
    t["g"] = g[m]; t["col"] = pd.Categorical(np.asarray(B["colonne"])[B["serie"][m]]); t["rango"] = B["rango"][m]; t["med"] = B["med"][m]
    return t.sort_values(["g", "col"]).reset_index(drop=True)


def uguali(a, b):
    return len(a) == len(b) and all(x["combo"] == y["combo"] and x["uscita"] == y["uscita"] and abs(x["voto"] - y["voto"]) < 1e-9 for x, y in zip(a, b))


def uno(taglio):
    V = json.load(open(QUI + "regole.json"))["regole"]
    a = int(taglio[:4]); T = pd.Timestamp(taglio)
    MT.GUASTO_SPY = taglio
    F = pickle.load(open(TMP + "alterato_F.pkl", "rb")); S = pickle.load(open(TMP + "alterato_S.pkl", "rb"))
    PF = scelta.per_giorno(F); PS = scelta.per_giorno(S)
    N = {y: scelta.scegli(y, PF, PS, F["giorni"], S["giorni"])[0] for y in range(2016, a + 1)}
    Cc = scelta.scegli(None, PF, PS, F["giorni"], S["giorni"])[0]
    del PF, PS, F; gc.collect()
    diverse = [y for y in N if not uguali(N[y], V[str(y)])] + ([] if uguali(Cc, V["C"]) else ["C"])
    cand1 = conto.segnali(S, N)
    r1conti = [conto.simula(S, cand1, coperta_sempre=s)[0] for s in (False, True)]
    r1 = righe(S, T)
    nomi1 = {S["giorni"][g]: [(S["colonne"][s], h, n) for s, h, n in L] for g, L in enumerate(cand1) if S["giorni"][g] < T}
    del S, cand1; gc.collect()
    MT.GUASTO_SPY = None
    B0 = pickle.load(open(TMP + "blocco_S.pkl", "rb"))
    cand0 = conto.segnali(B0, {y: V[str(y)] for y in range(2016, 2025)})
    r0 = righe(B0, T)
    mdiv = -1 if r0.shape != r1.shape else int(((r0.drop(columns=["med", "col"]) != r1.drop(columns=["med", "col"])).any(axis=1) | (r0.col.astype(str) != r1.col.astype(str))).sum())
    nomi0 = {B0["giorni"][g]: [(B0["colonne"][s], h, n) for s, h, n in L] for g, L in enumerate(cand0) if B0["giorni"][g] < T}
    cdiv = sum(nomi0[k] != nomi1.get(k) for k in nomi0)
    diff, cambiati = [], 0
    for r, sempre in zip(r1conti, (False, True)):
        vero = conto.simula(B0, cand0, coperta_sempre=sempre)[0]
        x = (r - vero)[r.index < T].abs()
        diff.append(float(x.max()) if len(x) else 0.0)
        cambiati = int(((r - vero)[r.index >= T].abs() > 1e-9).sum())
    riga = (f"taglio {taglio}: righe dell'universo prima {len(r0)}, diverse {mdiv}; giorni di candidati prima {len(nomi0)}, diversi {cdiv}; "
            f"anni con regole diverse {diverse}; conto A e B prima del taglio, differenza massima {diff[0]:.1e} {diff[1]:.1e}; giorni cambiati dopo {cambiati}")
    with open(QUI + "controllo_avanti.txt", "a") as out:
        out.write(riga + "\n")
    print("memoria massima", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 2), "GB", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        uno(sys.argv[1])
    else:
        open(QUI + "controllo_avanti.txt", "w").close()
        for taglio in TAGLI:
            subprocess.run([sys.executable, "-W", "ignore", QUI + "prepara.py", taglio], check=True)
            subprocess.run([sys.executable, "-W", "ignore", __file__, taglio], check=True)
            os.remove(TMP + "alterato_S.pkl"); os.remove(TMP + "alterato_F.pkl")
