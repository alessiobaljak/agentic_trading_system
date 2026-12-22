"""Prova 48: scarica i 13F della SEC (Form 13F Data Sets) e li riduce; poi mappa CUSIP -> simbolo con OpenFIGI.
Regole: REGOLE.md; letture: VERIFICA.md. Intestazione generica «ricerca-azioni/1.0» (mai un recapito), pausa di 4 secondi fra
due richieste alla SEC, su 403/429 attesa lunga e nuovo tentativo. Niente dati dal 2025 (si salvano solo depositi fino al 31/12/2024).
Lancio: python3 -B stock/ricerca/prova_048/scarica.py indice | 13f | figi | interni | azioni
Uscita in stock/ricerca/prova_048/dati/ (ignorata da git). Riprende da dove era arrivato."""
from __future__ import annotations

import gzip
import io
import json
import sys
import time
import zipfile
from pathlib import Path

import pandas as pd
import requests

RADICE = Path(__file__).resolve().parents[3]
QUI = Path(__file__).resolve().parent
OUT = QUI / "dati" / "13f"
IDX = QUI / "dati" / "indice"
INT = QUI / "dati" / "interni"
AZ = QUI / "dati" / "p31_sec"
FIGI = QUI / "dati" / "figi.csv"
BASE = "https://www.sec.gov/files/structureddata/data/form-13f-data-sets/"
FINE = "2024-12-31"
PAUSA = 0.5
S = requests.Session()
S.headers.update({"User-Agent": "ricerca-azioni contatto@example.com"})
ultimo = [0.0]


def nomi_file() -> list[tuple[str, list[str]]]:
    """(etichetta, nomi candidati). Dal 2013q2 al 2023q4 per trimestre; il 2024 per trimestre o, se il file non c'e', per le finestre nuove
    della SEC (gen-feb, mar-mag, giu-ago, set-nov). Il file dic 2024-feb 2025 NON si scarica (dati del 2025)."""
    out = []
    for a in range(2013, 2024):
        for q in range(1, 5):
            if (a, q) >= (2013, 2):
                out.append((f"{a}q{q}", [f"{a}q{q}_form13f.zip"]))
    out.append(("2024q1", ["2024q1_form13f.zip", "01jan2024-29feb2024_form13f.zip"]))
    out.append(("2024q2", ["2024q2_form13f.zip", "01mar2024-31may2024_form13f.zip"]))
    out.append(("2024q3", ["2024q3_form13f.zip", "01jun2024-31aug2024_form13f.zip"]))
    out.append(("2024q4", ["2024q4_form13f.zip", "01sep2024-30nov2024_form13f.zip"]))
    return out


def prendi(url: str, attesa_403: float = 240.0, tentativi: int = 60) -> bytes | None:
    for t in range(tentativi):
        a = PAUSA - (time.time() - ultimo[0])
        if a > 0:
            time.sleep(a)
        ultimo[0] = time.time()
        try:
            r = S.get(url, timeout=300)
        except requests.RequestException as e:
            print("rete", type(e).__name__, flush=True)
            time.sleep(60)
            continue
        if r.status_code == 200:
            return r.content
        if r.status_code == 404:
            return None
        if r.status_code in (403, 429):
            print(r.status_code, "attendo", attesa_403, "s", time.strftime("%H:%M:%S"), flush=True)
            time.sleep(attesa_403)
            continue
        time.sleep(30)
    raise RuntimeError("troppi rifiuti: " + url)


NON_COMUNI = ("PFD", "PREF", "NOTE", "BOND", "DEBT", "DEBENT", "WARRANT", " WT", "RIGHT", "UNIT", "CONV", "ETF", "FUND", "ETN")
PASSAGGIO_DOLLARI = pd.Timestamp("2023-01-03")     # dai depositi di questa data in poi VALUE e' in dollari, prima in migliaia


def riduci(contenuto: bytes, etichetta: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Restituisce (posizioni, depositi). Posizioni: solo azioni (SH), niente opzioni, titolo di classe senza le parole di NON_COMUNI,
    una riga per (deposito, CUSIP) con valore in dollari secondo la regola della data di deposito; solo i depositi con 5-300 CUSIP
    (l'ammissione vera, 10-150, e il controllo dei valori si fanno in prova.py). Depositi: tutti, per contare i trimestri depositati."""
    z = zipfile.ZipFile(io.BytesIO(contenuto))
    nome = {Path(n).name.upper(): n for n in z.namelist()}
    sub = pd.read_csv(z.open(nome["SUBMISSION.TSV"]), sep="\t", dtype=str)
    cov = pd.read_csv(z.open(nome["COVERPAGE.TSV"]), sep="\t", dtype=str)
    sub = sub.rename(columns={"SUBMISSIONTYPE": "SUBMISSION_TYPE"})[["ACCESSION_NUMBER", "FILING_DATE", "SUBMISSION_TYPE", "CIK", "PERIODOFREPORT"]]
    cov = cov[["ACCESSION_NUMBER", "ISAMENDMENT", "AMENDMENTTYPE", "FILINGMANAGER_NAME"]]
    dep = sub.merge(cov, on="ACCESSION_NUMBER", how="left")
    dep["FILING_DATE"] = pd.to_datetime(dep["FILING_DATE"], format="%d-%b-%Y", errors="coerce")
    dep["PERIODOFREPORT"] = pd.to_datetime(dep["PERIODOFREPORT"], format="%d-%b-%Y", errors="coerce")
    dep = dep[dep["FILING_DATE"] <= pd.Timestamp(FINE)]
    dep["file"] = etichetta
    pezzi = []
    cols = ["ACCESSION_NUMBER", "TITLEOFCLASS", "CUSIP", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL"]
    for ch in pd.read_csv(z.open(nome["INFOTABLE.TSV"]), sep="\t", dtype=str, usecols=cols, chunksize=500000):
        ch = ch[(ch["SSHPRNAMTTYPE"] == "SH") & ch["PUTCALL"].isna()]
        t = " " + ch["TITLEOFCLASS"].fillna("").str.upper()
        escl = pd.Series(False, index=ch.index)
        for w in NON_COMUNI:
            escl |= t.str.contains(w, regex=False)
        ch = ch[~escl]
        ch = ch.assign(VALUE=pd.to_numeric(ch["VALUE"], errors="coerce"), SSHPRNAMT=pd.to_numeric(ch["SSHPRNAMT"], errors="coerce"))
        pezzi.append(ch[["ACCESSION_NUMBER", "CUSIP", "VALUE", "SSHPRNAMT"]])
    inf = pd.concat(pezzi).dropna(subset=["CUSIP", "VALUE"])
    inf["CUSIP"] = inf["CUSIP"].str.strip().str.upper().str.zfill(9)
    inf = inf.groupby(["ACCESSION_NUMBER", "CUSIP"], as_index=False, sort=False).agg(VALUE=("VALUE", "sum"), SSHPRNAMT=("SSHPRNAMT", "sum"))
    n = inf.groupby("ACCESSION_NUMBER")["CUSIP"].transform("size")
    inf = inf[(n >= 5) & (n <= 300)]
    fd = dep.set_index("ACCESSION_NUMBER")["FILING_DATE"]
    inf = inf[inf["ACCESSION_NUMBER"].isin(fd.index)]
    mil = (inf["ACCESSION_NUMBER"].map(fd) < PASSAGGIO_DOLLARI)
    inf["VALORE_USD"] = inf["VALUE"] * mil.map({True: 1000.0, False: 1.0})
    inf = inf.drop(columns="VALUE")
    inf["file"] = etichetta
    return inf, dep


def scarica_13f():
    OUT.mkdir(parents=True, exist_ok=True)
    for et, cand in nomi_file():
        f = OUT / f"red_{et}.csv.gz"
        if f.exists():
            continue
        cont = None
        for n in cand:
            cont = prendi(BASE + n)
            if cont is not None:
                (OUT / f"nome_{et}.txt").write_text(n)
                break
        if cont is None:
            print("NON TROVATO", et, flush=True)
            continue
        inf, dep = riduci(cont, et)
        dep.to_csv(OUT / f"dep_{et}.csv.gz", index=False)
        inf.to_csv(f, index=False)       # per ultimo: l'esistenza di red_* vuol dire file finito
        print(et, len(inf), "righe", len(dep), "depositi", time.strftime("%H:%M:%S"), flush=True)
    print("FINITO 13f", flush=True)


def scarica_figi(cusips: list[str]):
    """OpenFIGI senza chiave: 10 lavori per chiamata (limite senza chiave) e 25 chiamate al minuto; risposta 429: attesa e riprova."""
    h = {"Content-Type": "application/json", "User-Agent": "ricerca-azioni contatto@example.com"}
    fatti = set(pd.read_csv(FIGI, dtype=str)["cusip"]) if FIGI.exists() else set()
    da = [c for c in cusips if c not in fatti]
    nuovo = not FIGI.exists()
    t0 = time.time()
    with open(FIGI, "a", encoding="utf-8") as fh:
        if nuovo:
            fh.write("cusip,ticker,exch,tipo,tipo2,nome\n")
        for i in range(0, len(da), 10):
            lotto = da[i:i + 10]
            while True:
                try:
                    r = requests.post("https://api.openfigi.com/v3/mapping", headers=h,
                                  data=json.dumps([{"idType": "ID_CUSIP", "idValue": c, "marketSecDes": "Equity"} for c in lotto]), timeout=60)
                except requests.RequestException:
                    time.sleep(30)
                    continue
                if r.status_code >= 500 or r.status_code == 404:          # 404 visto una volta: transitorio
                    time.sleep(30)
                    continue
                if r.status_code == 429:
                    time.sleep(float(r.headers.get("ratelimit-reset", 30)) + 1)
                    continue
                r.raise_for_status()
                break
            for c, ris in zip(lotto, r.json()):
                dat = ris.get("data") or []
                # preferenza: il listino americano composito (exchCode US), poi il primo
                us = [x for x in dat if x.get("exchCode") == "US"] or dat
                x = us[0] if us else {}
                nome = str(x.get("name", "")).replace(",", " ")
                fh.write(f"{c},{x.get('ticker', '')},{x.get('exchCode', '')},{x.get('securityType', '')},{x.get('securityType2', '')},{nome}\n")
            fh.flush()
            time.sleep(2.6)          # 25 chiamate al minuto = una ogni 2,4 secondi
            if (i // 10) % 100 == 0:
                print("figi", i, "/", len(da), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO figi", flush=True)


def scarica_indice():
    """master.gz di EDGAR (CIK|societa|modulo|data di deposito|file) per ogni trimestre 2013q2-2024q4: la fonte per controllare le date."""
    IDX.mkdir(parents=True, exist_ok=True)
    for a in range(2013, 2025):
        for q in range(1, 5):
            f = IDX / f"master_{a}q{q}.gz"
            if (a, q) < (2013, 2) or f.exists():
                continue
            c = prendi(f"https://www.sec.gov/Archives/edgar/full-index/{a}/QTR{q}/master.gz")
            if c is None:
                print("NON TROVATO indice", a, q)
                continue
            f.write_bytes(c)
    print("FINITO indice", flush=True)


def scarica_interni():
    """Moduli 3/4/5 (Insider Transactions Data Sets): coppie (simbolo, CIK della societa') alla data del deposito, anche di societa' uscite."""
    INT.mkdir(parents=True, exist_ok=True)
    for a in range(2015, 2025):
        for q in range(1, 5):
            f = INT / f"sub_{a}q{q}.csv.gz"
            if (a, q) < (2015, 4) or f.exists():
                continue
            c = prendi(f"https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{a}q{q}_form345.zip")
            if c is None:
                print("NON TROVATO interni", a, q)
                continue
            z = zipfile.ZipFile(io.BytesIO(c))
            nome = {Path(n).name.upper(): n for n in z.namelist()}
            d = pd.read_csv(z.open(nome["SUBMISSION.TSV"]), sep="\t", dtype=str,
                            usecols=["FILING_DATE", "ISSUERCIK", "ISSUERTRADINGSYMBOL"])
            d["FILING_DATE"] = pd.to_datetime(d["FILING_DATE"], format="%d-%b-%Y", errors="coerce")
            d = d[d["FILING_DATE"] <= pd.Timestamp(FINE)]
            d.to_csv(f, index=False)
            print("interni", a, q, len(d), flush=True)
    print("FINITO interni", flush=True)


CONC = {"dei": ["EntityCommonStockSharesOutstanding"],
        "us-gaap": ["CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]}


def scarica_azioni(ciks: list[int]):
    """Azioni in circolazione dai 10-K/10-Q (stessa riduzione di prova_031/scarica_azioni.py). Riusa i file gia' scaricati dalla 31."""
    AZ.mkdir(parents=True, exist_ok=True)
    vecchi = RADICE / "stock/ricerca/dati/p31_sec"
    for n, c in enumerate(ciks):
        nome = f"azioni_{c:010d}.json.gz"
        f = AZ / nome
        if f.exists():
            continue
        if (vecchi / nome).exists():          # gia' scaricato dalla prova 31 (stessa riduzione): copiato
            f.write_bytes((vecchi / nome).read_bytes())
            continue
        cont = prendi(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json", attesa_403=60.0)
        out = []
        if cont is not None:
            j = json.loads(cont)
            for ns, lista in CONC.items():
                for conc in lista:
                    for voci in j.get("facts", {}).get(ns, {}).get(conc, {}).get("units", {}).values():
                        out += [[conc, v["end"], v["val"], v["filed"], v["form"], v.get("accn", ""), v.get("start", "")]
                                for v in voci if v.get("form") in ("10-K", "10-Q") and v["filed"] <= FINE]
        with gzip.open(f, "wt") as fh:
            json.dump(out, fh)
        if n % 200 == 0:
            print("azioni", n, "/", len(ciks), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO azioni", flush=True)


def scarica_figi2():
    """AMBIGUITA A13: i codici con lettera iniziale sono CINS e vanno chiesti come ID_CINS; dove manca la riga «US» si tengono tutti i
    simboli restituiti (li sceglie il controllo del prezzo in prova.py)."""
    primo = pd.read_csv(FIGI, dtype=str, keep_default_na=False)
    da = [c for c, e in zip(primo["cusip"], primo["exch"]) if c[:1].isalpha() or e not in ("US", "")]
    f2 = QUI / "dati" / "figi2.csv"
    fatti = set(pd.read_csv(f2, dtype=str)["cusip"]) if f2.exists() else set()
    da = [c for c in da if c not in fatti]
    h = {"Content-Type": "application/json", "User-Agent": "ricerca-azioni contatto@example.com"}
    nuovo = not f2.exists()
    with open(f2, "a", encoding="utf-8") as fh:
        if nuovo:
            fh.write("cusip,tickers,us,nome\n")
        for i in range(0, len(da), 10):
            lotto = da[i:i + 10]
            corpo = json.dumps([{"idType": "ID_CINS" if c[:1].isalpha() else "ID_CUSIP", "idValue": c, "marketSecDes": "Equity"} for c in lotto])
            while True:
                try:
                    r = requests.post("https://api.openfigi.com/v3/mapping", headers=h, data=corpo, timeout=60)
                except requests.RequestException:
                    time.sleep(30)
                    continue
                if r.status_code == 429:
                    time.sleep(float(r.headers.get("ratelimit-reset", 30)) + 1)
                    continue
                if r.status_code != 200:
                    time.sleep(30)
                    continue
                break
            for c, ris in zip(lotto, r.json()):
                dat = ris.get("data") or []
                us = [x for x in dat if x.get("exchCode") == "US"]
                tk = [str(x.get("ticker", "")) for x in (us or dat)]
                tk = " ".join(dict.fromkeys(t for t in tk if t and " " not in t and "," not in t))
                nome = str((us or dat or [{}])[0].get("name", "")).replace(",", " ")
                fh.write(f"{c},{tk},{int(bool(us))},{nome}\n")
            fh.flush()
            time.sleep(2.6)
            if (i // 10) % 50 == 0:
                print("figi2", i, "/", len(da), time.strftime("%H:%M:%S"), flush=True)
    print("FINITO figi2", flush=True)


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "indice":
        scarica_indice()
    elif modo == "13f":
        scarica_13f()
    elif modo == "interni":
        scarica_interni()
    elif modo == "figi":
        scarica_figi((QUI / "dati" / "cusip_da_mappare.txt").read_text().split())
    elif modo == "figi2":
        scarica_figi2()
    elif modo == "azioni":
        scarica_azioni([int(x) for x in (QUI / "dati" / "cik_da_scaricare.txt").read_text().split()])
