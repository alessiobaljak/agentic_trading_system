"""Revisione della prova 383: rifa' dati, segnali e previsioni con il programma congelato, SENZA scrivere in research/ (mai il `main` della prova).

    python3 audits/repro/prova383_rifai_2027-01-02.py <cartella temporanea>

Salva in <cartella>/rif: contesto.pkl (d, U, righe, out, scatti) e le previsioni; poi confronta le settimane con i file consegnati."""
import os, sys, pickle, time
D = sys.argv[1]
os.environ["NUMBA_CACHE_DIR"] = os.path.join(D, "nb"); os.environ["OMP_NUM_THREADS"] = "2"
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd
from research.programma7 import trecentottantatreesima as m
RIS = os.path.join(os.path.dirname(m.__file__), "risultati_trecentottantatreesima")
t = time.time()
d, U, righe, out, P = m.prepara("tutto", [m.RICETTE["A"], m.RICETTE["B"]], os.path.join(D, "rif"), dire=lambda s: print(s, flush=True))
TK = m.scatti(d)
pickle.dump(dict(d=d, U=U, righe=righe, out=out, TK=TK), open(os.path.join(D, "rif", "contesto.pkl"), "wb"), protocol=4)
print("contesto salvato", round(time.time() - t), flush=True)
vol = out["vol168"].astype(np.float64)
for k in ("A", "B", "C"):
    r = m.RICETTE[k]; A = m.guadagno_atteso(r, P, vol) if r["tipo"] == "modelli" else m.formula(r, out, vol)
    z = m.esegui(d, U, righe, A, out, r, scatto=TK); w = m.settimane(z)
    c = pd.read_csv(os.path.join(RIS, f"settimane_{k}.csv"), index_col=0)["netto"]
    print(k, "settimane", len(w), len(c), "scarto massimo", float(np.abs(w.to_numpy() - c.to_numpy()).max()), {y: round(v["somma"], 4) for y, v in m.misure(z).items()}, flush=True)
