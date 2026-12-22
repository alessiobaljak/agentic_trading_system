"""Prova 143: 50 offerte a caso (seme 143) fra le quotate lette, con i brani del testo per il controllo a mano.
Scrive dati/controllo_50.txt. Uso: python3 controllo_mano.py"""
import gzip, json, random, re
from pathlib import Path
import pandas as pd

D = Path(__file__).resolve().parent / "dati"
u = pd.read_csv(D / "offerte_lette.csv", keep_default_na=False)
# terzo campione: la popolazione della prova (con la precedenza e con un segno di quotazione)
q = u[(u.tipo == "contanti") & (u.precedenza == "si") & (u.simbolo != "") & (u.non_quotata == 0) & (u.otc == 0)]
scelte = q.loc[sorted(random.Random(145).sample(list(q.index), 50))]
with open(D / "controllo_50_terzo.txt", "w") as h:
    for n, r in enumerate(scelte.itertuples(), 1):
        j = json.load(gzip.open(D / "testi" / f"{r.id}.json.gz", "rt"))
        t = re.sub(r"\s+", " ", " ".join(x[1] for x in j["documenti"]))
        h.write(f"#{n} {r.nome[:30]} | sim={r.simbolo} borsa={r.borsa[:8]} prec={r.precedenza} min={r.prezzo_min} max={r.prezzo_max} scad={r.scadenza}\n")
        usati = []
        def brano(pat, prima, dopo, quale=0):
            ms = list(re.finditer(pat, t))
            if ms:
                m = ms[min(quale, len(ms) - 1)]
                h.write("   . " + t[max(0, m.start() - prima):m.end() + dopo] + "\n")
        brano(r"(?i)(not (greater|more|higher|less) than \$|(at|for|price of) \$[\d,.]+[^.]{0,30}per (share|unit|ADS))", 50, 110)
        brano(r"(?i)(will )?expires? at [^$]{0,30}", 10, 100)
        brano(r"(?i)odd[\s-]+lots?", 110, 110, 1)
        brano(r"(?i)under the (ticker |trading )?symbol", 70, 30)
print(len(q), "quotate lette; scritte 50")
