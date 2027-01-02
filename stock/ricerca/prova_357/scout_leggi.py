"""Prova 357: per i dieci casi estratti stampa la frase del bilancio che dice dove erano quotate le azioni."""
import gzip, re, time
from pathlib import Path
import pandas as pd
import requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p357/tmp")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
v = pd.read_parquet(QUI / "casi.parquet").sample(10, random_state=357).sort_values("primo")
servono = set(v.cik)
K = []
for f in sorted(QUI.glob("master_*.gz")):
    for l in gzip.open(f, "rt", encoding="latin-1"):
        z = l.rstrip("\n").split("|")
        if len(z) == 5 and z[2] in ("10-K", "10-KT") and int(z[0]) in servono:
            K.append((int(z[0]), z[3], z[4]))
K = pd.DataFrame(K, columns=["cik", "g", "file"])
K["g"] = pd.to_datetime(K.g)
for r in v.itertuples():
    x = K[(K.cik == r.cik) & (K.g < r.otto)].sort_values("g")
    time.sleep(2.0)
    q = requests.get("https://www.sec.gov/Archives/" + x.file.iloc[-1], headers=UA, timeout=90, stream=True)
    buf = b""
    for pezzo in q.iter_content(262144):
        buf += pezzo
        if b"</DOCUMENT>" in buf or len(buf) > 5_000_000:
            break
    q.close()
    t = re.sub(r"<[^>]+>|&nbsp;|&#160;|\s+", " ", buf.split(b"</DOCUMENT>")[0].decode("latin-1"))
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"(common stock|common shares|shares)[^.]{0,80}?(quoted|traded|trades|trading)[^.]{0,80}?(OTC|over.the.counter|pink)", t, re.I) or re.search(r"OTCQ[XB]|OTC Pink|OTC Bulletin|pink sheets", t, re.I)
    print(r.sim, str(x.g.iloc[-1])[:10], (t[max(0, m.start() - 20): m.end() + 30] if m else "NESSUNA FRASE")[:150])
