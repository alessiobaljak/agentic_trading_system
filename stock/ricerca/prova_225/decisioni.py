"""Prova 225: la decisione uscita prima del previsto (8-K fra l'entrata e l'uscita prevista). Nessun rendimento.
Scarica ogni 8-K della società nelle 75 sedute prima della data (testo del deposito fino ai grafici, 1 richiesta ogni 2 secondi) e segna quelli che parlano di approvazione o rifiuto:
i segnati si leggono a mano (decisioni_vere.csv). Uso: python3 -m stock.ricerca.prova_225.decisioni"""
import gzip, json, re, time
from pathlib import Path
import pandas as pd, requests

from stock.ricerca.prova_225.scarica import UA, pulisci
from stock.ricerca.prova_225.eventi import D, QUI, NY, calendario, candidati, eventi

FDA = r"(?:U\.? ?S\.? )?(?:FDA|Food and Drug Administration)(?: \(\W?FDA\W?\))?"
SEGNI = re.compile(
    FDA + r" (?:has )?(?:approve[sd]\b|grant(?:s|ed) (?:\w+ )?approval)"
    r"|(?:announce[sd]?|received?|receives|reports?) (?:\w+ ){0,3}?" + FDA + r" (?:\w+ )?approval"
    r"|(?:has been|was|is now) (?:\w+ )?approved by the " + FDA +
    r"|" + FDA + r" approval (?:of|for)\b"
    r"|complete response letter|\bCRL\b", re.I)


_ultimo = [0.0]


def testo_di(url):
    """Il deposito fino al primo grafico o allegato contabile (il testo del comunicato viene prima), al più 3 MB. Una richiesta ogni 2 secondi."""
    for k in range(5):
        attesa = _ultimo[0] + 2.05 - time.time()
        if attesa > 0: time.sleep(attesa)
        _ultimo[0] = time.time()
        try:
            with requests.get(url, headers=UA, timeout=(15, 60), stream=True) as r:
                if r.status_code == 404: return None
                if r.status_code != 200:
                    time.sleep(90 if r.status_code in (403, 429) else 5 * (k + 1)); continue
                corpo = bytearray()
                for pezzo in r.iter_content(65536):
                    corpo += pezzo
                    if len(corpo) > 3_000_000 or re.search(rb"<TYPE>(GRAPHIC|EX-101|ZIP|XML)", corpo[-70_000:]): break
                return corpo.decode("utf-8", "replace")
        except (requests.RequestException, OSError): time.sleep(5 * (k + 1))
    return None


def depositi(E):
    """(cik, acc, ora di New York) degli 8-K di ogni evento nella finestra: dall'ora del primo annuncio (al più D-75) alla chiusura di D-2."""
    p = pd.read_parquet(QUI.parent / "dati" / "p184" / "depositi.parquet", columns=["cik", "form", "items", "acc", "utc"])
    p = p[p.cik.isin({e["cik"] for e in E}) & (p.form == "8-K") & p["items"].str.contains(r"2\.02|7\.01|8\.01") & (p.utc >= "2016-01-01")]
    p["ora"] = p.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    cal = calendario(); per = {c: x for c, x in p.groupby("cik")}; fuori = {}; senza = set()
    for e in E:
        if e["senza"]: continue
        x = per.get(e["cik"])
        if x is None: senza.add(e["cik"]); continue
        t0 = e["storia"][0][0]
        for _, data in e["storia"]:
            i = cal.searchsorted(data); a = max(t0, cal[max(i - 75, 0)]); b = min(cal[max(i - 2, 0)] + pd.Timedelta(hours=16), pd.Timestamp("2024-12-31 16:00"))
            y = x[(x.ora > a) & (x.ora <= b)]
            for r in y.itertuples(): fuori[r.acc] = (int(r.cik), r.ora)
    print("8-K da leggere", len(fuori), "società senza elenco dei depositi", len(senza))
    return fuori


def main():
    E = candidati(eventi()); d = depositi(E); f = D / "otto_k.jsonl.gz"; fatti = set()
    if f.exists():
        with gzip.open(f, "rt") as g: fatti = {json.loads(x)["acc"] for x in g}
    da_fare = [a for a in d if a not in fatti]; print("da scaricare", len(da_fare), flush=True)
    for i, acc in enumerate(da_fare):
        cik, ora = d[acc]
        testo = testo_di(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}.txt")
        if testo is None: continue
        pezzi = []
        for doc in testo.split("<DOCUMENT>")[1:]:
            tipo = re.search(r"<TYPE>([^\s<]+)", doc)
            if not tipo or not re.match(r"8-K|EX-99", tipo[1]): continue
            t = pulisci(doc[:600_000].split("<TEXT>", 1)[-1])
            testa = t[:5000]; m = SEGNI.search(testa)
            if m: pezzi.append((tipo[1], testa[max(m.start() - 250, 0):m.end() + 250]))
        with gzip.open(f, "at") as g: g.write(json.dumps(dict(acc=acc, cik=cik, ora=str(ora), pezzi=pezzi)) + "\n")
        if i % 200 == 199: print(i + 1, flush=True)
    print("finito")


if __name__ == "__main__": main()
