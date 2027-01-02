"""Revisione della prova 1, versione B: gli scambi veri di Dukascopy (copia pubblica su Hugging Face, 2016 - novembre 2022) solo attorno alle 8:00, 9:55 e 11:00 di Tokyo.
Mai file dopo il 2024. File fuori dal repository.  python3 forex/revisioni/repro/p001_scarica_dukascopy.py ELENCO.json CARTELLA LUCCHETTO"""
import fcntl, json, subprocess, sys, time
from pathlib import Path
import numpy as np, pandas as pd
nomi = sorted(x["path"].split("/")[-1] for x in json.load(open(sys.argv[1]))); nomi = [n for n in nomi if n[:4] <= "2024" and n[11:15] <= "2024"]; C = Path(sys.argv[2])
B = "https://huggingface.co/datasets/vessel888/dukascopy-ticks/resolve/main/data/USDJPY/"
for n in nomi:
    f = C / n
    if f.exists(): continue
    with open(sys.argv[3], "w") as l:
        fcntl.flock(l, fcntl.LOCK_EX); q = C / "grezzo.tmp"; t0 = time.time()
        for giro in range(5):
            r = subprocess.run(["curl", "-sL", "--max-time", "120", "-o", str(q), "-w", "%{http_code}", B + n], capture_output=True, text=True).stdout
            if r == "200": break
            print(n, "risposta", r, flush=True); time.sleep(75 if r == "429" else 5)
        if r != "200": continue
        d = pd.read_parquet(q); q.unlink(); m = (d.timestamp.to_numpy() // 60000) % 1440; k = np.zeros(len(d), bool)
        for c in (23 * 60, 55, 120): k |= ((m - c + 6) % 1440) < 18
        d[k].to_parquet(f); print(n, len(d), int(k.sum()), list(d.columns), round(time.time() - t0, 1), flush=True)
    time.sleep(1.5)
