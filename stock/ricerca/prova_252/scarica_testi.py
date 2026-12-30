"""Prova 252: scarica i documenti trovati da cerca.py e li salva come testo compresso. Al massimo 1 richiesta al secondo verso la SEC.
Uso: python3 -m stock.ricerca.prova_252.scarica_testi  ->  dati/p252/testi/<acc>__<documento>.txt.gz"""
import gzip, html, re, time
from pathlib import Path
import pandas as pd, requests

D = Path(__file__).parents[1] / "dati" / "p252"; T = D / "testi"; T.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_ultima = [0.0]


def pulisci(s):
    s = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", s)
    s = re.sub(r"(?i)</(p|div|tr|h\d|table|li)>|<br\s*/?>", "\n", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\n\s*\n+", "\n", re.sub(r"[ \t\r]+", " ", s)).strip()


def scarica(url):
    for k in range(8):
        time.sleep(max(0.0, 1.15 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try:
            r = requests.get(url, headers=UA, timeout=90)
            if r.status_code == 200:
                return r.text
            if r.status_code == 404:
                return ""
        except requests.RequestException:
            pass
        time.sleep(5 + 5 * k)
    raise RuntimeError("scaricamento fallito " + url)


def cartella(cik, acc):
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/"


def main():
    d = pd.read_csv(D / "trovati.csv")
    for n, x in enumerate(d.itertuples()):
        f = T / f"{x.acc}__{x.documento}.txt.gz"
        if f.exists():
            continue
        with gzip.open(f, "wt", encoding="utf-8") as h:
            h.write(pulisci(scarica(cartella(x.cik, x.acc) + x.documento)))
        if n % 100 == 0:
            print(n, len(d), flush=True)
    print("fatto", len(d), flush=True)


if __name__ == "__main__":
    main()
