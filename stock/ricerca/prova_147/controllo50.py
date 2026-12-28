"""Prova 147: stampa (in un file) 50 eventi tenuti a caso, seme 147, con i pezzi di testo da leggere."""
import gzip, json, re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_147.eventi import DATA, SPLIT, D, QUI
E = pd.read_csv(QUI / "eventi.csv"); k = E[E.esito == "tenuto"].sample(50, random_state=1470).sort_values("efficacia")
T = {}
with gzip.open(D / "documenti.jsonl.gz", "rt") as g:
    for l in g: y = json.loads(l); T[y["id"]] = y
L = pd.read_csv(D / "documenti_letti.csv", parse_dates=["data"])
out = []
for i, r in enumerate(k.itertuples(), 1):
    eff = pd.Timestamp(r.efficacia); x = L[(L.cik == r.cik) & (L.data >= eff - pd.Timedelta(days=90)) & (L.data <= eff + pd.Timedelta(days=30))]
    frasi = []
    for j in list(x[x.data < eff].id.iloc[::-1]) + list(x[x.data >= eff].id):
        t = T[j]["testo"]
        for m in DATA.finditer(t):
            a = t[max(m.start() - 130, 0):m.end() + 50]
            if re.search(r"split|effective", a, re.I) and abs((pd.Timestamp(f"{m[1]} {m[2]} {m[3]}") - eff).days) < 45: frasi.append(a); break
        if len(frasi) >= 2: break
    out.append(f"#{i} {r.sim} | {r.nome} | eff {r.efficacia} | N {r.n:g} (testo {r.n_testo}) | {r.fonte} | {r.gruppo} | deposito {r.deposito}\n  CLAUSOLA: {str(r.brano)[-520:]}\n  DATA: " + " || ".join(frasi)[:420])
(D / "controllo50_bis.txt").write_text("\n".join(out))
