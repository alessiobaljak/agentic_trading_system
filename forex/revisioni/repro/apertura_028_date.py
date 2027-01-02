"""Apertura della 028: le 15 date sono quelle della pagina della banca centrale americana, tutte tenute, e ognuna era gia' scritta nel verbale della riunione prima? Solo date, nessun prezzo.
python3 -m forex.revisioni.repro.apertura_028_date"""
import html, re, time, urllib.request
from pathlib import Path
import pandas as pd
P = Path(__file__).resolve().parents[2] / "ricerca/dati/revisione_028b/verbali"; P.mkdir(parents=True, exist_ok=True)
MESI = "January February March April May June July August September October November December".split()
def prendi(u, nome):
    f = P / nome
    if not f.exists(): f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()); time.sleep(.4)
    return f.read_text("utf-8", "replace")
t = prendi("https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm", "calendario.htm"); pagina, comunicati = [], set(re.findall(r"monetary(\d{8})a1?\.htm", t))
for y in (2025, 2026):
    b = re.search(rf"{y} FOMC Meetings(.*?)(?=\d{{4}} FOMC Meetings|$)", t, re.S)[1]
    for m, g in re.findall(r'fomc-meeting__month[^>]*>(.*?)</div>.*?fomc-meeting__date[^>]*>(.*?)</div>', b, re.S):
        m, g = (re.sub(r"<[^>]+>", "", x).strip() for x in (m, g))
        if "notation" in g: print("fuori, voto per iscritto:", y, m, g); continue
        pagina.append(pd.Timestamp(f"{y} {m.split('/')[-1]} {re.findall(r'[0-9]+', g)[-1]}"))
nostre = [pd.Timestamp(x) for x in pd.read_csv(Path(__file__).resolve().parents[2] / "ricerca/prova_028/calendario_2025_2026.csv").data]
entro = [x for x in pagina if x <= pd.Timestamp("2026-10-30")]
print("nel file", len(nostre), "| pagina fino al 30 ottobre 2026", len(entro), "| uguali", nostre == entro, "| con comunicato della decisione", sum(f"{x:%Y%m%d}" in comunicati for x in nostre), "| giorni della settimana", sorted({x.day_name() for x in nostre}), "| dopo:", [str(x.date()) for x in pagina if x not in entro])
ok = 0
for a, b in zip([pd.Timestamp("2024-12-18")] + nostre, nostre):
    s = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", prendi(f"https://www.federalreserve.gov/monetarypolicy/fomcminutes{a:%Y%m%d}.htm", f"{a:%Y%m%d}.htm"))))
    k = [s[m.start():m.start() + 200] for m in re.finditer(r"next meeting of the Committee", s, re.I)]
    si = any(MESI[b.month - 1] in x and re.search(rf"\b{b.day}\b", x) for x in k); ok += si
    if not si: print("DA GUARDARE", a.date(), b.date(), k[:1])
print("gia' scritte nel verbale della riunione prima:", ok, "su", len(nostre))
