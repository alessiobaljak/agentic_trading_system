"""Costruisce calendario.csv (banca, data, ora locale, indirizzo) dalle pagine delle banche salvate in dati/p021/pagine/. Solo 2016-2024."""
import re, csv, datetime as dt
from pathlib import Path
import openpyxl

QUI = Path(__file__).parent; P = QUI.parent / "dati" / "p021" / "pagine"
MESI = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}
ANNI = range(2016, 2025)
testo = lambda f: (P / f).read_text(encoding="utf-8", errors="ignore")
righe = []
def metti(banca, d, ora, url):
    if d.year in ANNI: righe.append((banca, d.isoformat(), ora, url))

# Riserva federale
for y in range(2016, 2021):
    url = f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm"
    for pezzo in re.split(r"\n(?=[A-Z][^\n]*(?:Meeting|Conference Call) - \d{4}\n)", testo(f"fed{y}.txt"))[1:]:
        testa = pezzo.split("\n")[0]
        if "Conference Call" in testa or "unscheduled" in testa or "notation" in testa: continue
        if "cancelled" in testa: metti("FED", dt.date(2020, 3, 18), "14:00", url); continue
        m = re.search(r"\[/newsevents/pressreleases/monetary(\d{8})a\.htm\] Statement", pezzo)
        metti("FED", dt.datetime.strptime(m.group(1), "%Y%m%d").date(), "14:00", url)
url = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
for blocco in re.split(r"\n(?=\d{4} FOMC Meetings\n)", testo("fedcal.txt"))[1:]:
    if not 2021 <= int(blocco[:4]) <= 2024: continue
    for d in re.findall(r"monetary(\d{8})a\.htm\] HTML", blocco): metti("FED", dt.datetime.strptime(d, "%Y%m%d").date(), "14:00", url)

# Banca centrale europea
for y in ANNI:
    url = f"https://www.ecb.europa.eu/press/govcdec/mopo/{y}/html/index_include.en.html"
    trovati = re.findall(r"^\[/press/pr/date/\d{4}/html/(?:ecb\.mp|pr)(\d{6})[^\]]*\.en\.html\] Monetary [Pp]olicy [Dd]ecisions\s*$", testo(f"ecb{y}.txt"), re.M)
    for s in sorted(set(trovati)):
        d = dt.datetime.strptime(s, "%y%m%d").date()
        metti("BCE", d, "14:15" if d >= dt.date(2022, 7, 1) else "13:45", url)

# Banca d'Inghilterra: foglio dei voti; fuori le riunioni d'emergenza; la riunione spostata del 2022 com'era decisa prima
url = "https://www.bankofengland.co.uk/-/media/boe/files/monetary-policy-summary-and-minutes/mpcvoting.xlsx"
for x in openpyxl.load_workbook(P / "boe.xlsx", read_only=True, data_only=True)["Bank Rate Decisions"].iter_rows(values_only=True):
    c = next((c for c in x if hasattr(c, "year")), None)
    if c is None: continue
    d = c.date()
    if d in (dt.date(2020, 3, 11), dt.date(2020, 3, 19)): continue
    if d == dt.date(2022, 9, 22): d = dt.date(2022, 9, 15)
    metti("BOE", d, "07:00" if d in (dt.date(2020, 5, 7), dt.date(2020, 8, 6), dt.date(2020, 11, 5)) else "12:00", url)

# Banca del Giappone: secondo giorno della riunione; finestra 11:00-14:00 (ora = inizio)
url = "https://www.boj.or.jp/en/mopo/mpmsche_minu/past.htm"
for l in testo("boj_past.txt").split("\n"):
    m = re.match(r"\[/en/mopo/mpmdeci/[^\]]*?k(\d{6})\w?\.pdf\] .*?\)\s*\[PDF", l)
    if not m: continue
    d = dt.datetime.strptime(m.group(1), "%y%m%d").date()
    if d == dt.date(2020, 5, 22): continue                     # riunione fuori calendario
    d = {dt.date(2020, 3, 16): dt.date(2020, 3, 19), dt.date(2020, 4, 27): dt.date(2020, 4, 28)}.get(d, d)      # com'erano decise prima
    metti("BOJ", d, "11:00", url)

# Banca d'Australia
for y in ANNI:
    url = f"https://www.rba.gov.au/monetary-policy/int-rate-decisions/{y}/"
    for g, m, a in re.findall(r"^\[/media-releases/\d{4}/mr-[\d-]+\.html\] (\d{1,2}) (\w+) (\d{4})\s*$", testo(f"rba{y}.txt"), re.M):
        d = dt.date(int(a), MESI[m], int(g))
        if d != dt.date(2020, 3, 19): metti("RBA", d, "14:30", url)

# Banca nazionale svizzera
url = "https://www.snb.ch/en/the-snb/mandates-goals/monetary-policy/decisions"
for g, m, a in sorted(set(re.findall(r"Monetary policy assessment of (\d{1,2}) (\w+) (20\d\d)", testo("ed2f06.txt")))):
    metti("SNB", dt.date(int(a), MESI[m], int(g)), "09:30", url)

# Riksbank
for y in range(2017, 2025):
    url = f"https://www.riksbank.se/en-gb/monetary-policy/monetary-policy-report/?year={y}"
    for g, m, a in sorted(set(re.findall(rf"^(\d\d)/(\d\d)/({y})$", testo(f"rik{y}.txt"), re.M))): metti("RIKSBANK", dt.date(y, int(m), int(g)), "09:30", url)
url = "https://archive.riksbank.se/en/Web-archive/Published/Published-from-the-Riksbank/Monetary-policy/Monetary-Policy-Report/index.html"
for g, m in sorted(set(re.findall(r"^(\d\d)/(\d\d)/2016$", testo("rikarch.txt"), re.M))): metti("RIKSBANK", dt.date(2016, int(m), int(g)), "09:30", url)

# Norges Bank: fuori le due riunioni d'emergenza di marzo 2020, dentro quella programmata del 19 marzo
url = "https://www.norges-bank.no/en/topics/monetary-policy/policy-rate/Key-policy-rate-Monetary-policy-meetings-and-changes-in-the-policy-rate/"
for s in sorted(set(re.findall(r"^(20\d\d-\d\d-\d\d)\b", testo("nb_k.txt"), re.M))):
    d = dt.date.fromisoformat(s)
    if d in (dt.date(2020, 3, 13), dt.date(2020, 3, 20)): continue
    metti("NORGES", d, "10:00", url)
metti("NORGES", dt.date(2020, 3, 19), "10:00", url)

righe = sorted(set(righe))
with open(QUI / "calendario.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["banca", "data", "ora_locale", "indirizzo"]); w.writerows(righe)
