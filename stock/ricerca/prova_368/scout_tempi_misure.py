"""Tempo delle misure a finestra su una matrice finta 2.264 sedute x 2.031 titoli (nessun prezzo letto)."""
import resource, time
import numpy as np, pandas as pd

g = np.random.default_rng(1)
A = pd.DataFrame(g.standard_normal((2264, 2031), dtype=np.float32) * 0.02)
B = pd.DataFrame(g.standard_normal((2264, 2031), dtype=np.float32) * 0.02)
for nome, f in (("somma", lambda w: A.rolling(w).sum()), ("scarto", lambda w: A.rolling(w).std()), ("massimo", lambda w: A.rolling(w).max()),
                ("asimmetria", lambda w: A.rolling(w).skew()), ("correlazione", lambda w: A.rolling(w).corr(B)), ("media esponenziale", lambda w: A.ewm(span=w).mean()),
                ("posto nel giorno", lambda w: A.rank(axis=1, pct=True))):
    t = time.time(); x = f(63).to_numpy(np.float32); print(nome, round(time.time() - t, 2), "s")
print("memoria massima GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 1))
