"""Barre mensili grezze 2016-2024 di tutti i simboli conosciuti: servono solo a scegliere i candidati."""
import glob, re
import pandas as pd
from stock.ricerca.prova_215.comune import *
from stock.ricerca.prova_184.scarica import moduli

S = set(pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).simbolo)
S |= {re.search(r"alpaca_(.+)_1Day_2015", f).group(1) for f in glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz"))}
S |= set(pd.read_csv(DATI / "mensili_tutti.csv.gz", usecols=["simbolo"], keep_default_na=False).simbolo)
S |= set(moduli().sim.astype(str)) | set(pd.read_parquet(DATI / "legame.parquet").sim.str.split("#").str[0])
S = sorted(s for s in S if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", s))
print("simboli da vagliare", len(S), flush=True)
D.mkdir(parents=True, exist_ok=True); R_ = []
from concurrent.futures import ThreadPoolExecutor
G = [S[i:i + 100] for i in range(0, len(S), 100)]
with ThreadPoolExecutor(4) as ex:
    for k, x in enumerate(ex.map(lambda g: barre(g, "1Month", "2016-01-01", "raw"), G)):
        R_ += x
        if k % 20 == 0: print(k, len(G), len(R_), flush=True)
m = pd.DataFrame(R_, columns=["sim", "g", "o", "c", "v", "vw"]); m.to_parquet(D / "mensili.parquet")
print("righe", len(m), "simboli con dati", m.sim.nunique(), m.g.min(), m.g.max())
F = fondi(); m = m[~m.sim.isin(F) & (m.g <= "2024-12-31")].assign(dv=lambda x: x.v * x.vw)
top = set(m.sort_values("dv", ascending=False).groupby(m.g.str[:7]).head(900).sim)
man = sorted(s for s in top if not (cache_file(s, "raw") and cache_file(s, "all")))
(D / "candidati.txt").write_text("\n".join(sorted(top))); (D / "mancanti.txt").write_text("\n".join(man))
print("candidati", len(top), "senza barre giornaliere in casa", len(man))
