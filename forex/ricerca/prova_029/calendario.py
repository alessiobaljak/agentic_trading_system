"""Prova 029: riunioni programmate 2000-2012 dalle pagine storiche della banca centrale americana (già salvate in dati/p029/pagine)."""
import html, re
import pandas as pd

P = "forex/ricerca/dati/p029/pagine"
BASE = "https://www.federalreserve.gov/monetarypolicy/fomchistorical{}.htm"
MESI = "January February March April May June July August September October November December".split()
# giorni con conferenza stampa: annuncio alle 12:30 (comunicato della banca del 24 marzo 2011 e pagine fomcpresconf*); gli altri alle 14:15
STAMPA = {"2011-04-27", "2011-06-22", "2011-11-02", "2012-01-25", "2012-04-25", "2012-06-20", "2012-09-13", "2012-12-12"}
FUORI = {"2003-09-15"}          # riunione aggiunta di un giorno sulla comunicazione; la decisione programmata è il 16

righe = []
for a in range(2000, 2013):
    t = open(f"{P}/h{a}.htm", encoding="utf-8", errors="replace").read()
    pezzi = re.split(r"<h5[^>]*>(.*?)</h5>", t, flags=re.S)
    for testa, corpo in zip(pezzi[1::2], pezzi[2::2]):
        h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(testa))).strip()
        if "Meeting" not in h:
            continue
        s = h.split("Meeting")[0].strip()
        mesi = [m for m in MESI if m in s]
        d = pd.Timestamp(a, MESI.index(mesi[-1]) + 1, int(re.findall(r"\d+", s)[-1]))
        if str(d.date()) in FUORI:
            continue
        m = re.search(r'href="([^"]*)"[^>]*>\s*Statement', corpo)
        link = m[1] if m else ""
        x = re.search(r"(20\d{6})", link)
        righe.append(dict(data=str(d.date()), ora_ny="12:30" if str(d.date()) in STAMPA else "14:15", indirizzo=BASE.format(a),
                          comunicato=("https://www.federalreserve.gov" + link) if link else "", data_comunicato=str(pd.Timestamp(x[1]).date()) if x else "", titolo=h))
d = pd.DataFrame(righe)
d.to_csv("forex/ricerca/prova_029/calendario.csv", index=False)
print(len(d), d.data.str[:4].value_counts().sort_index().to_dict())
print("senza comunicato", d[d.comunicato == ""].data.tolist())
print("comunicato in altra data", d[(d.data_comunicato != "") & (d.data_comunicato != d.data)][["data", "data_comunicato"]].values.tolist())
print("conferenze fuori elenco", STAMPA - set(d.data))
