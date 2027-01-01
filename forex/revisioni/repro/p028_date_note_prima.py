"""Revisione 028/029: la data di ogni riunione era già nota alla riunione prima? Legge i verbali («the next meeting ... would be held on ...»)."""
import html, re, time, urllib.request
from pathlib import Path
import pandas as pd
P = Path("/home/user/agentic_trading_system/forex/ricerca/dati/revisione_028"); V = P / "verbali"; V.mkdir(exist_ok=True)
MESI = "January February March April May June July August September October November December".split()
mio = [pd.Timestamp(x) for x in pd.read_csv(P / "calendario_mio.csv").iloc[:, 0]]
def leggi(d):
    g = d.strftime("%Y%m%d"); f = V / f"{g}.htm"
    if f.exists(): return f.read_text("utf-8", "replace")
    for u in (f"https://www.federalreserve.gov/monetarypolicy/fomcminutes{g}.htm", f"https://www.federalreserve.gov/fomc/minutes/{g}.htm"):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read(); f.write_bytes(b); time.sleep(.4); return b.decode("utf-8", "replace")
        except Exception as e: err = e
    return None
esiti = []
for a, b in zip(mio, mio[1:]):
    t = leggi(a)
    if t is None: esiti.append((a, b, "verbale non trovato", "")); continue
    s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", t)))
    k = [s[max(0, m.start() - 20):m.start() + 260] for m in re.finditer(r"next (?:regularly scheduled )?meeting|next meeting of the Committee", s, re.I)]
    k = [x for x in k if re.search(r"\d", x) and any(m in x for m in MESI)]
    ok = any(re.search(rf"(?:{MESI[b.month-1]})[^.;]*?\b{b.day}\b", x) or re.search(rf"\b{b.day}\b", x) and MESI[b.month-1] in x for x in k)
    esiti.append((a, b, "scritta" if ok else "DIVERSA o assente", k[0][:200] if k else ""))
d = pd.DataFrame(esiti, columns=["riunione", "dopo", "esito", "testo"]); d.to_csv(P / "date_note_prima.csv", index=False)
print(d.esito.value_counts().to_dict())
for r in d[d.esito != "scritta"].itertuples(): print(r.riunione.date(), "->", r.dopo.date(), r.esito, "|", r.testo[:190])
