"""Prova 257: 10 casi col segnale presi a caso (seme 257), con le righe del bilancio originale (documento depositato su EDGAR) da confrontare a occhio.
Al massimo 1 richiesta ogni 2,5 secondi. Scrive controllo_mano_righe.txt e controllo_mano_casi.csv; la lettura e' in CONTROLLO_MANO.md."""
import html
import re
import time
from pathlib import Path

import pandas as pd
import requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_257")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
CERCA = re.compile(r"cash and cash equivalents|marketable|short[- ]term investments|available[- ]for[- ]sale|held[- ]to[- ]maturity|operating activities|in thousands|in millions|^investments", re.I)


def scarica(url):
    time.sleep(2.5)
    r = requests.get(url, headers=UA, timeout=120)
    r.raise_for_status()
    return r


def righe(testo):
    testo = re.sub(r"(?is)<ix:header>.*?</ix:header>", " ", testo)
    testo = re.sub(r"(?i)</tr>", "\n@@", testo)
    out = []
    for r in testo.split("@@"):
        x = html.unescape(re.sub(r"<[^>]+>", " ", r))
        x = re.sub(r"\s+", " ", x).strip().replace("$ ", "")
        if 5 < len(x) < 220 and CERCA.search(x) and re.search(r"\d", x):
            out.append(x)
    return out


def main():
    U = pd.read_parquet(QUI / "universo.parquet")
    S = U[U.mesi < 12].sort_values(["g", "mesi", "cik"]).groupby("g").head(25)
    casi = S.drop_duplicates("adsh").sample(10, random_state=257).sort_values("g")
    casi.to_csv(QUI / "controllo_mano_casi.csv", index=False)
    with open(QUI / "controllo_mano_righe.txt", "w") as h:
        for n, r in enumerate(casi.itertuples(index=False), 1):
            base = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.adsh.replace('-', '')}"
            nomi = scarica(base + "/index.json").json()["directory"]["item"]
            doc = [(int(x["size"] or 0), x["name"]) for x in nomi if x["name"].lower().endswith((".htm", ".html")) and not re.match(r"(?i)R\d+\.htm|.*ex-?\d|.*index", x["name"])]
            d = max(doc)[1]
            L = righe(scarica(base + "/" + d).text)
            h.write(f"=== CASO {n}: {r.sim} {r.name} | T {r.g.date()} | {r.form} periodo {r.period.date()} depositato {r.filed.date()} | {base}/{d}\n")
            h.write(f"calcolato: cassa {r.cassa:,.0f} invest {r.inv:,.0f} flusso12 {r.flusso:,.0f} mesi {r.mesi:.2f} azioni {r.azioni:,.0f} prezzo {r.prezzo:.2f} valore {r.valore / 1e6:,.0f} M\n")
            visti = []
            for x in L:
                if x not in visti:
                    visti.append(x)
            h.write("\n".join(visti[:60]) + "\n")
            print(n, r.sim, len(visti), flush=True)


if __name__ == "__main__":
    main()
