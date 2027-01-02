"""Scarica i prospetti: prima il secondo di ogni coppia, poi il primo solo se il secondo può essere un'offerta di azioni.
Si saltano le coppie con un solo giorno di calendario fra i due (non possono avere una seduta intera prima del prezzo)."""
import sys, re, gzip, json, html, time
from pathlib import Path
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp")
sys.path.insert(0, str(QUI))
import sec

D = QUI / "doc"
D.mkdir(exist_ok=True)
S = pd.read_parquet(QUI / "scelte.parquet")
S = S[(S.d1 - S.d0).dt.days >= 1]


def nome(f):
    return D / (f.split("/")[-1].replace(".txt", "") + ".json.gz")


def scarica(f):
    if not nome(f).exists():
        time.sleep(1.5)                      # in tutto circa una richiesta ogni 4 secondi: la SEC è usata anche da altri
        try:
            t = sec.prendi("https://www.sec.gov/Archives/" + f).text
        except Exception as e:
            print("errore", f, str(e)[:80], flush=True)
            return None
        ora = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", t)
        corpo = t.split("</DOCUMENT>")[0]
        corpo = re.sub(r"(?s)<[^>]+>", " ", corpo[:1500000])
        corpo = " ".join(html.unescape(corpo).replace("\xa0", " ").split())
        nome(f).write_bytes(gzip.compress(json.dumps(dict(ora=ora.group(1) if ora else "", testo=corpo[:40000], lungo=len(corpo))).encode()))
    return json.loads(gzip.decompress(nome(f).read_bytes()))


secondi = sorted(set(S.f1))
print("secondi da leggere", len(secondi), flush=True)
primi = []
for i, f in enumerate(secondi):
    b = scarica(f)
    if b and re.search(r"(?i)common stock|common shares|ordinary shares", b["testo"][800:6000]) and "underwrit" in b["testo"].lower() and "subject to completion" not in b["testo"][:9000].lower():
        primi += list(S.f0[S.f1 == f])
    if i % 50 == 0:
        print("secondi", i, flush=True)
primi = sorted(set(primi))
print("primi da leggere", len(primi), flush=True)
for i, f in enumerate(primi):
    scarica(f)
    if i % 50 == 0:
        print("primi", i, flush=True)
print("fine")
