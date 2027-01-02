"""Prova 357: l'ultimo bilancio annuale prima del modulo 8-A dice che le azioni erano quotate fuori borsa? Legge solo il documento principale. 1 richiesta ogni 2 secondi."""
import gzip, re, time
from pathlib import Path
import pandas as pd
import requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
SEGNO = re.compile(rb"OTCQ[XB]|OTC(\s|&nbsp;|&#160;)*Pink|OTC(\s|&nbsp;|&#160;)*Bulletin|pink(\s|&nbsp;|&#160;)*sheets|(quoted|traded|trades)(\s|&nbsp;|&#160;)+(on|in)(\s|&nbsp;|&#160;)+the(\s|&nbsp;|&#160;)+(OTC|over)", re.I)

e = pd.read_parquet(QUI / "universo.parquet")
servono = set(e.cik)
K = []
for f in sorted(QUI.glob("master_*.gz")):
    for l in gzip.open(f, "rt", encoding="latin-1"):
        z = l.rstrip("\n").split("|")
        if len(z) == 5 and z[2] in ("10-K", "10-KT") and int(z[0]) in servono:
            K.append((int(z[0]), z[3], z[4]))
K = pd.DataFrame(K, columns=["cik", "g", "file"])
K["g"] = pd.to_datetime(K.g)

fatto = QUI / "otc.csv"
gia = set()
if fatto.exists():
    gia = set(pd.read_csv(fatto).chiave)
else:
    fatto.write_text("chiave,cik,otto,otc,stato\n")
for r in e.itertuples():
    chiave = f"{r.cik}_{r.otto:%Y%m%d}"
    if chiave in gia:
        continue
    x = K[(K.cik == r.cik) & (K.g < r.otto)].sort_values("g")
    otc, stato = -1, "senza 10-K"
    if len(x):
        time.sleep(2.0)
        q = requests.get("https://www.sec.gov/Archives/" + x.file.iloc[-1], headers=UA, timeout=90, stream=True)
        if q.status_code in (403, 429):
            print("fermato dalla SEC", q.status_code)
            break
        stato = str(q.status_code)
        if q.status_code == 200:
            buf = b""
            for pezzo in q.iter_content(262144):
                buf += pezzo
                if b"</DOCUMENT>" in buf or len(buf) > 5_000_000:
                    break
            q.close()
            buf = buf.split(b"</DOCUMENT>")[0]
            buf = re.sub(rb"<[^>]+>", b" ", buf)
            otc = int(bool(SEGNO.search(buf)))
    with fatto.open("a") as f:
        f.write(f"{chiave},{r.cik},{r.otto:%Y-%m-%d},{otc},{stato}\n")
o = pd.read_csv(fatto)
print(o.otc.value_counts().to_dict(), "su", len(e))
