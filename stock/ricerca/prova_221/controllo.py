"""Prova 221: 50 depositi a caso (seme 221) fra gli eventi ammessi, da leggere; e controllo del fuso su 10 pagine «Accepted». Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_221.controllo"""
import re, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_190.scarica import UA, testo

QUI = Path(__file__).resolve().parent
S = requests.Session(); S.headers.update(UA); ultimo = [0.0]


def prendi(url):
    for t in range(6):
        time.sleep(max(0, 1.1 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        r = S.get(url, timeout=90)
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        time.sleep(120 if r.status_code in (403, 429) else 8 * (t + 1))
    return None


if __name__ == "__main__":
    e = pd.read_csv(QUI / "eventi.csv", dtype={"acc": str})
    righe = []
    for n, x in enumerate(e.sample(50, random_state=221).itertuples()):
        base = f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.acc.replace('-', '')}/"
        r = prendi(base + x.file); t = testo(r.content.decode("utf-8", "replace")) if r is not None else ""
        t = re.sub(r"\s+", " ", t); p = r"[\s\-]*".join(map(re.escape, re.split(r"[ \-]", x.frase)))
        m = re.search(p, t, re.I)
        righe.append(dict(n=n, acc=x.acc, sim=x.sim, anno=str(x.entrata)[:4], frase=x.frase, trovata=bool(m), passo=t[max(0, m.start() - 160): m.end() + 200] if m else t[:300], url=base + x.file, giusto="", motivo=""))
    pd.DataFrame(righe).to_csv(QUI / "controllo_depositi.csv", index=False)
    f = []
    for x in e.sample(10, random_state=151).itertuples():
        r = prendi(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.acc.replace('-', '')}/{x.acc}-index.htm")
        pagina = re.findall(r'Accepted</div>\s*<div class="info">([^<]*)', r.text)[0] if r is not None else ""
        f.append(dict(acc=x.acc, arrivo_usato=str(x.arrivo)[:19], pagina_accepted=pagina, uguale=str(x.arrivo)[:19] == pagina))
    f = pd.DataFrame(f); f.to_csv(QUI / "controllo_fuso.csv", index=False)
    print("letti", len(righe), "frase ritrovata nel testo", sum(r["trovata"] for r in righe), "| fuso uguale", int(f.uguale.sum()), "su", len(f))
