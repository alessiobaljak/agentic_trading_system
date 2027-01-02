"""Revisione della prova 383: il programma congelato, uguale, con il premio e il volume a pronti di TUTTE le monete (in casa mancano a chi non entra mai fra le prime 100, cosa che si sa solo dopo).

    python3 audits/repro/prova383_pieno_2027-01-02.py <cartella> [solo_premio]      # dopo prova383_dati_completi; non scrive in research/"""
import os, sys, pickle, time
D = sys.argv[1]; modo = sys.argv[2] if len(sys.argv) > 2 else "pieno"
os.environ["NUMBA_CACHE_DIR"] = os.path.join(D, "nb"); os.environ["OMP_NUM_THREADS"] = "2"
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from research.programma7 import trecentottantatreesima as m
vecchia = m.carica
def carica(anni):
    d = vecchia(anni); d["pr"] = np.load(os.path.join(D, "premio_extra.npy"))          # dalla cartella della sessione principale, uguali ai miei scaricati da solo
    if modo == "pieno":
        d["vs"] = np.load(os.path.join(D, "pronti_extra.npy"))
    return d
m.carica = carica; C = os.path.join(D, "rif_" + modo); os.makedirs(C, exist_ok=True); t = time.time()
d, U, righe, out, P = m.prepara("tutto", [m.RICETTE["A"], m.RICETTE["B"]], C, dire=lambda s: print(s, flush=True)); TK = m.scatti(d)
pickle.dump(dict(pr_vs="pieno", U=U, righe=righe, out=out, TK=TK), open(os.path.join(C, "contesto.pkl"), "wb"), protocol=4)
vol = out["vol168"].astype(np.float64); S = {}
for k in ("A", "B", "C"):
    r = m.RICETTE[k]; A = m.guadagno_atteso(r, P, vol) if r["tipo"] == "modelli" else m.formula(r, out, vol); z = m.esegui(d, U, righe, A, out, r, scatto=TK); S[k] = m.settimane(z); S[k].to_csv(os.path.join(C, f"settimane_{k}.csv"))
    print(k, {y: (round(v["somma"], 4), round(v["composto"], 3), round(v["discesa"], 3), round(v["sharpe"], 2)) for y, v in m.misure(z).items()}, flush=True)
for q, x in m.voto(S).items(): print(q, {k: (round(v["t"], 2), round(v["probabilita"], 4), v["esito"], v["per_anno"]) for k, v in x.items()}, flush=True)
print(round(time.time() - t), "s")
