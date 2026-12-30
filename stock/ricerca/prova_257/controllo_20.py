"""Prova 257, secondo controllo a mano (dato corretto): 20 bilanci col segnale presi a caso (seme 2570), esclusi i 10 gia' visti.
Per ognuno salva dal documento depositato su EDGAR l'attivo dello stato patrimoniale e le righe del flusso operativo (per i 10-Q anche del 10-K usato).
Al massimo 1 richiesta ogni 2,5 secondi. Scrive controllo20_righe.txt e controllo20_casi.csv; la lettura e' in CONTROLLO_MANO_20.md."""
import html
import re
import time
from pathlib import Path

import pandas as pd
import requests

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_257")
P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p257")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FLUSSO = re.compile(r"(cash|flows?).{0,60}(used in|used for|provided by|from|by).{0,40}operating activities|^operating activities", re.I)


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
        x = re.sub(r"\s+", " ", x).strip().replace("$ ", "").replace(" )", ")").replace("( ", "(")
        if x:
            out.append(x)
    return out


def documento(cik, adsh):
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}"
    nomi = scarica(base + "/index.json").json()["directory"]["item"]
    doc = [(int(x["size"] or 0), x["name"]) for x in nomi if x["name"].lower().endswith((".htm", ".html")) and not re.match(r"(?i)R\d+\.htm|.*ex-?\d|.*index", x["name"])]
    u = base + "/" + max(doc)[1]
    return u, righe(scarica(u).text)


def attivo(L):
    """Le righe fra la cassa e il totale dell'attivo (il primo stato patrimoniale che si trova)."""
    for i, x in enumerate(L):
        if re.match(r"(?i)total assets\b.*\d", x):
            for j in range(i - 1, max(i - 60, -1), -1):
                if re.match(r"(?i)(current assets:? )?cash\b.*\d", L[j]):
                    testa = [y for y in L[max(j - 12, 0):j] if len(y) < 250][-5:]
                    return testa + [y[:200] for y in L[j:i + 1]]
    return ["(stato patrimoniale non riconosciuto)"]


def flussi(L):
    out = []
    for x in L:
        if len(x) < 250 and FLUSSO.search(x) and re.search(r"\d{2}", x) and x not in out:
            out.append(x)
    return out[:6]


def main():
    U = pd.read_parquet(QUI / "universo.parquet")
    S = U[U.mesi < 12].sort_values(["g", "mesi", "cik"]).groupby("g").head(25)
    visti = set(pd.read_csv(QUI / "controllo_mano_casi.csv").adsh)
    casi = S[~S.adsh.isin(visti)].drop_duplicates("adsh").sample(20, random_state=2570).sort_values("g")
    casi.to_csv(QUI / "controllo20_casi.csv", index=False)
    D = pd.read_parquet(P / "depositi.parquet")
    anni = D[(D.form == "10-K") & (D.k == 4)]
    with open(QUI / "controllo20_righe.txt", "w") as h:
        for n, r in enumerate(casi.itertuples(index=False), 1):
            try:
                url, L = documento(r.cik, r.adsh)
                h.write(f"=== CASO {n}: {r.sim} {r.name} | T {r.g.date()} | {r.form} periodo {r.period.date()} depositato {r.filed.date()} | {url}\n")
                h.write(f"calcolato: cassa {r.cassa / 1e3:,.0f} invest {r.inv / 1e3:,.0f} flusso12 {r.flusso / 1e3:,.0f} (migliaia) mesi {r.mesi:.2f}\n")
                h.write("\n".join(attivo(L)) + "\n-- flusso\n" + "\n".join(flussi(L)) + "\n")
                if r.form == "10-Q":
                    k = int(D.k[D.adsh == r.adsh].iloc[0])
                    atteso = r.period - pd.DateOffset(months=3 * k)
                    a = anni[(anni.cik == r.cik) & (anni.filed <= r.filed) & ((anni.period - atteso).abs() <= pd.Timedelta(days=40))].sort_values("filed").iloc[-1]
                    u2, L2 = documento(r.cik, a.adsh)
                    h.write(f"-- 10-K periodo {a.period.date()} {u2}\n" + "\n".join(flussi(L2)) + "\n")
                print(n, r.sim, "ok", flush=True)
            except Exception as e:  # il caso resta da leggere a mano
                h.write(f"=== CASO {n}: {r.sim} {r.adsh} ERRORE {type(e).__name__}\n")
                print(n, r.sim, "errore", type(e).__name__, flush=True)


if __name__ == "__main__":
    main()
