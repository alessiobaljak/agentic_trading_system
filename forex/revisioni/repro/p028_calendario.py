"""Revisione 028/029: calendario riletto dalle pagine della banca centrale americana (scaricate dal revisore in dati/revisione_028/pagine), contro i file delle prove."""
import html, re, sys
from pathlib import Path
import pandas as pd
R = Path("/home/user/agentic_trading_system/forex/ricerca"); P = R / "dati/revisione_028/pagine"
MESI = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
CORTI = {k[:3]: v for k, v in MESI.items()}
prog, fuori = [], []
def testo(x): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()
for a in range(2000, 2021):
    t = (P / f"h{a}.htm").read_text("utf-8", "replace")
    for h in re.findall(r"<h5[^>]*>(.*?)</h5>", t, flags=re.S):
        h = testo(h); m = re.findall(r"(%s)|(\d{1,2})(?!\d)" % "|".join(list(MESI) + list(CORTI)), h.split(" - ")[0]); mese = None; ultimo = None
        for x, g in m:
            if x: mese = CORTI[x[:3]]
            elif mese: ultimo = (mese, int(g))
        if not ultimo: print("?", a, h); continue
        d = pd.Timestamp(a, *ultimo)
        buona = "Meeting" in h and not re.search("cancel|unscheduled|conference|notation", h, re.I)
        (prog if buona else fuori).append((d, h))
t = (P / "cal.htm").read_text("utf-8", "replace")
for a, corpo in re.findall(r"(\d{4}) FOMC Meetings(.*?)(?=\d{4} FOMC Meetings|$)", t, flags=re.S):
    a = int(a)
    if not 2021 <= a <= 2024: continue
    for mm, gg in re.findall(r'fomc-meeting__month[^>]*>(.*?)</div>.*?fomc-meeting__date[^>]*>(.*?)</div>', corpo, flags=re.S):
        mm, gg = testo(mm), testo(gg); mese = CORTI[mm.split("/")[-1][:3]]; n = re.findall(r"\d+", gg)
        d = pd.Timestamp(a, mese, int(n[-1])); (fuori if re.search("unscheduled|notation|cancel", gg, re.I) else prog).append((d, f"{mm} {gg} {a}"))
mio = sorted({d for d, _ in prog})
print("programmate per anno:", pd.Series([d.year for d in mio]).value_counts().sort_index().to_dict())
sys.path.insert(0, str(R.parents[1]))
c29 = set(pd.to_datetime(pd.read_csv(R / "prova_029/calendario.csv").data))
b = pd.read_csv(R / "banche_centrali.csv"); fed = set(pd.to_datetime(b[b.banca == "FED"].data))
from forex.ricerca.prova_028 import motore as M
c13, c28 = set(M.decisioni(True)), set(M.decisioni())
for nome, c, da, al in (("029", c29, 2000, 2012), ("028 2013-2015", c13, 2013, 2015), ("028 2016-2024", c28, 2016, 2024), ("tabella comune", fed, 2016, 2024)):
    m = {d for d in mio if da <= d.year <= al}; print(nome, "sue", len(c), "mie", len(m), "solo sue", sorted(str(x.date()) for x in c - m), "solo mie", sorted(str(x.date()) for x in m - c))
print("fuori elenco (non programmate):"); print("; ".join(f"{d.date()} [{h[:60]}]" for d, h in sorted(fuori)))
pd.Series(mio).to_csv(R / "dati/revisione_028/calendario_mio.csv", index=False)
