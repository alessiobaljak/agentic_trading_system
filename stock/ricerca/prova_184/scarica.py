"""Prova 184: depositi della SEC (fino al 31/12/2024) e volume venduto allo scoperto FINRA. Uso: python3 -m stock.ricerca.prova_184.scarica sec | ora | finra"""
import glob, io, json, random, re, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.vault import FINE_SVILUPPO

DATI = Path(__file__).parent.parent / "dati"; D = DATI / "p184"; ZIP = D / "submissions.zip"; RIS = Path(__file__).parent / "risultati"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; NY = "America/New_York"


def simbolo(s): return str(s).strip().upper().replace("/", ".").replace("-", ".")


def moduli():
    """Moduli 3/4/5 già in casa: data di deposito, società, simbolo di allora."""
    d = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(str(DATI.parent / "prova_151" / "dati" / "form345" / "*.csv.gz")))])
    d = pd.DataFrame({"data": pd.to_datetime(d.FILING_DATE, errors="coerce"), "cik": d.ISSUERCIK.astype("int64"), "sim": d.ISSUERTRADINGSYMBOL.map(simbolo)})
    return d[(d.data <= FINE_SVILUPPO) & d.data.notna() & (d.sim != "")]


def sec():
    D.mkdir(parents=True, exist_ok=True)
    if not ZIP.exists():
        with requests.get("https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip", headers=UA, stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(D / "parziale", "wb") as f:
                for c in r.iter_content(1 << 20): f.write(c)
        (D / "parziale").rename(ZIP); print("scaricato", ZIP.stat().st_size, flush=True)
    ciks = set(moduli().cik); R, S = [], {}; limite = (FINE_SVILUPPO + pd.Timedelta(days=1)).tz_localize(NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
    with zipfile.ZipFile(ZIP) as z:
        for n in z.namelist():
            m = re.match(r"CIK(\d{10})(-submissions-\d+)?\.json$", n)
            if not m or int(m.group(1)) not in ciks: continue
            cik = int(m.group(1)); j = json.loads(z.read(n))
            if not m.group(2): S[cik] = j.get("sic") or ""; j = j["filings"]["recent"]
            for acc, form, items, t in zip(j["accessionNumber"], j["form"], j.get("items") or [""] * len(j["form"]), j["acceptanceDateTime"]):
                if (form == "8-K" or form.startswith("424B")) and t and t[:19] < limite: R.append((cik, form, items or "", acc, t[:19]))       # niente dopo il 31/12/2024 (ora di New York)
    d = pd.DataFrame(R, columns=["cik", "form", "items", "acc", "utc"]).drop_duplicates(["cik", "acc"]); d["utc"] = pd.to_datetime(d.utc)
    d.to_parquet(D / "depositi.parquet"); pd.Series(S, name="sic").rename_axis("cik").reset_index().to_csv(D / "settori.csv", index=False)
    print("società", len(ciks), "trovate", len(S), "depositi", len(d), d.utc.min(), d.utc.max(), d.form.value_counts().head(5).to_dict())


def ora():
    """20 depositi a caso: l'ora del file contro il campo «Accepted» della pagina dell'indice."""
    d = pd.read_parquet(D / "depositi.parquet"); random.seed(184); R = []
    for i in random.sample(range(len(d)), 20):
        x = d.iloc[i]; a = x.acc.replace("-", ""); r = requests.get(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{a}/{x.acc}-index.htm", headers=UA, timeout=60); r.raise_for_status(); time.sleep(.3)
        pag = re.search(r'Accepted</div>\s*<div class="info">([\d\- :]+)<', r.text).group(1); ny = x.utc.tz_localize("UTC").tz_convert(NY).strftime("%Y-%m-%d %H:%M:%S"); R.append((x.cik, x.acc, x.form, str(x.utc), ny, pag, ny == pag))
    R = pd.DataFrame(R, columns=["cik", "acc", "modulo", "file_utc", "file_new_york", "pagina_accepted", "uguale"]); RIS.mkdir(exist_ok=True); R.to_csv(RIS / "controllo_ora.csv", index=False); print("uguali", int(R.uguale.sum()), "su", len(R)); print(R[~R.uguale].to_string())


def finra():
    from stock.ricerca import dati_comuni as dc
    cal = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31").index.tz_localize(None).normalize(); giorni = cal[cal >= "2018-08-01"]; (D / "finra").mkdir(parents=True, exist_ok=True)
    S = set()
    for f in ("p176_500_sviluppo", "p176_sviluppo"): S |= set(pd.read_parquet(DATI / f"{f}.parquet", columns=["sim"]).sim.unique())
    S |= set(pd.read_parquet(DATI / "p176d" / "tavola.parquet", columns=["sim"]).sim.str.split("~").str[0].unique())
    def uno(g):
        f = D / "finra" / f"{g:%Y%m%d}.parquet"
        if f.exists(): return 0
        for k in range(5):
            try:
                r = requests.get(f"https://cdn.finra.org/equity/regsho/daily/CNMSshvol{g:%Y%m%d}.txt", headers=UA, timeout=60)
                if r.status_code == 200: break
            except requests.RequestException: pass
            time.sleep(2 * (k + 1))
        else: print("manca", g.date(), flush=True); return 1
        d = pd.read_csv(io.StringIO(r.text), sep="|", dtype={"Symbol": str}, keep_default_na=False); d = d[d.Symbol != ""].copy(); d["sim"] = d.Symbol.str.replace("/", ".")
        d = d[d.sim.isin(S)]; t = pd.to_numeric(d.TotalVolume, errors="coerce"); pd.DataFrame({"sim": d.sim, "q": (pd.to_numeric(d.ShortVolume, errors="coerce") / t).astype("float32")}).to_parquet(f); return 0
    with ThreadPoolExecutor(5) as ex: n = sum(ex.map(uno, giorni))
    print("giorni", len(giorni), "mancanti", n)


if __name__ == "__main__": {"sec": sec, "ora": ora, "finra": finra}[sys.argv[1]]()
