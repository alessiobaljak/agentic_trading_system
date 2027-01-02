"""Prova 369, primo passo: dati, mattoni (in un processo a parte, prepara.py) e scelta delle regole. Scrive regole.json. Nessun rendimento a schermo."""
import json, os, pickle, resource, subprocess, sys, time
import mattoni as MT
import scelta

QUI = os.path.dirname(os.path.abspath(__file__))
TMP = MT.D + "p369/tmp/"

if __name__ == "__main__":
    t0 = time.time()
    subprocess.run([sys.executable, "-W", "ignore", QUI + "/prepara.py"], check=True)
    F = pickle.load(open(TMP + "blocco_F.pkl", "rb"))
    S = pickle.load(open(TMP + "blocco_S.pkl", "rb"))
    for k in ("O", "C", "R"):
        del S[k]
    print("dati pronti", round(time.time() - t0), "s; righe universo", len(S["g"]), "fondi", len(F["g"]), flush=True)
    PF = scelta.per_giorno(F); PS = scelta.per_giorno(S)
    print("somme fatte", round(time.time() - t0), "s", flush=True)
    regole, ammesse = {}, {}
    for a in range(2016, 2025):
        regole[a], ammesse[a] = scelta.scegli(a, PF, PS, F["giorni"], S["giorni"])
    regole["C"], ammesse["C"] = scelta.scegli(None, PF, PS, F["giorni"], S["giorni"])
    json.dump(dict(regole=regole, ammesse=ammesse, nomi=S["nomi"]), open(QUI + "/regole.json", "w"), indent=1)
    print("regole per anno", {str(k): len(v) for k, v in regole.items()}, round(time.time() - t0), "s; memoria massima", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20, 2), "GB")
