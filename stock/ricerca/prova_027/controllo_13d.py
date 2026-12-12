"""Prova 27: controllo che le liste delle societa' riportino gli SC 13D (Apple e 5 societa' a caso con seme fisso, piu' il conto su tutte).
Lancio: python3 -I stock/ricerca/prova_027/controllo_13d.py"""
import gzip
import json
import random
from collections import Counter
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]
SEC = RADICE / "stock/ricerca/dati/p27_sec"
sc = json.loads((RADICE / "stock/ricerca/dati/p22_sec/simboli_cik.json").read_text())
cik_di = {}
for s, c in sc.items():
    cik_di.setdefault(c, []).append(s)
conti = {}
for f in sorted(SEC.glob("sub_*.json.gz")):
    c = int(f.name[4:14])
    r = json.load(gzip.open(f, "rt"))
    conti[c] = Counter(x[0] for x in r)
tot = Counter()
for c in conti.values():
    tot.update(c)
con13d = [c for c, k in conti.items() if k["SC 13D"] > 0]
anni = Counter(x[2][:4] for f in SEC.glob("sub_*.json.gz") for x in json.load(gzip.open(f, "rt")) if x[0] == "SC 13D")
random.seed(27)
campione = random.sample(sorted(conti), 5)
out = ["Apple (CIK 320193): " + str(dict(conti.get(320193, {}))), "5 società a caso (seme 27):"]
for c in campione:
    out.append(f"  {cik_di.get(c)} CIK {c}: SC 13D {conti[c]['SC 13D']}, SC 13D/A {conti[c]['SC 13D/A']}, 8-K {conti[c]['8-K']}, NT 10-K {conti[c]['NT 10-K']}, NT 10-Q {conti[c]['NT 10-Q']}")
out.append(f"Su {len(conti)} società: SC 13D {tot['SC 13D']} (in {len(con13d)} società), SC 13D/A {tot['SC 13D/A']}, NT 10-K {tot['NT 10-K']}, NT 10-Q {tot['NT 10-Q']}, 8-K {tot['8-K']}")
out.append("SC 13D per anno di deposito: " + ", ".join(f"{a}: {n}" for a, n in sorted(anni.items())))
print("\n".join(out))
(Path(__file__).parent / "risultati").mkdir(exist_ok=True)
(Path(__file__).parent / "risultati" / "controllo_13d.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
