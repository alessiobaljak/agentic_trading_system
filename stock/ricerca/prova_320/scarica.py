"""Prova 320: 8-K con voce 1.03 (e, per le stesse società, 8-K e moduli 25/15) fino al 31/12/2024 da submissions.zip della SEC. Una richiesta sola; lo zip si cancella.
Uso: python3 -m stock.ricerca.prova_320.scarica  ->  dati/p320/depositi.parquet e societa.parquet"""
import json, re, zipfile
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_depositi import URL, UA, limite

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p320"); ZIP = D / "tmp" / "submissions.zip"
PRODUZIONE_FINTA = range(1068125, 1068129)          # comunicati di prova della SEC, 2018-2019 (stock/README.md)
MODULI = {"8-K", "8-K/A", "25", "25-NSE", "15-12B", "15-12G"}


def scarica():
    (D / "tmp").mkdir(parents=True, exist_ok=True)
    if ZIP.exists(): return
    with requests.get(URL, headers=UA, stream=True, timeout=900) as r:
        r.raise_for_status()
        with open(D / "tmp" / "parziale", "wb") as f:
            for c in r.iter_content(1 << 20): f.write(c)
    (D / "tmp" / "parziale").rename(ZIP); print("scaricato", ZIP.stat().st_size, flush=True)


def leggi():
    R, S, fine = [], {}, limite()
    with zipfile.ZipFile(ZIP) as z:
        nomi = z.namelist(); pezzi = {}
        for n in nomi:
            m = re.match(r"CIK(\d{10})(-submissions-\d+)?\.json$", n)
            if m: pezzi.setdefault(int(m.group(1)), []).append((n, bool(m.group(2))))
        for cik, L in pezzi.items():
            if cik in PRODUZIONE_FINTA: continue
            testi = {n: z.read(n) for n, _ in L}
            if not any(b"1.03" in t for t in testi.values()): continue
            mie = []
            for n, vecchio in L:
                j = json.loads(testi[n])
                if not vecchio:
                    S[cik] = (j.get("name") or "", str(j.get("sic") or ""), ",".join(x for x in (j.get("tickers") or []) if x)); j = j["filings"]["recent"]
                vuote = [""] * len(j["form"])
                for acc, form, voci, t, doc in zip(j["accessionNumber"], j["form"], j.get("items") or vuote, j["acceptanceDateTime"], j.get("primaryDocument") or vuote):
                    if form in MODULI and t and t[:4] >= "2014" and t[:19] < fine: mie.append((cik, form, voci or "", acc, t[:19], doc or ""))
            if any("1.03" in x[2].split(",") for x in mie): R += mie
    d = pd.DataFrame(R, columns=["cik", "form", "voci", "acc", "utc", "documento"]).drop_duplicates(["cik", "acc", "form"]); d["utc"] = pd.to_datetime(d.utc)
    d.sort_values(["cik", "utc"]).to_parquet(D / "depositi.parquet", index=False)
    pd.DataFrame([(c, *v) for c, v in S.items() if c in set(d.cik)], columns=["cik", "nome", "settore", "simboli_oggi"]).to_parquet(D / "societa.parquet", index=False)
    k = d[d.form.isin(["8-K", "8-K/A"]) & d.voci.str.split(",").map(lambda v: "1.03" in v)]
    print("società", d.cik.nunique(), "comunicati 1.03", len(k)); print("per anno", k.utc.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    scarica(); leggi(); ZIP.unlink(); print("finito")
