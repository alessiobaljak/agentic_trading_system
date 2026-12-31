"""Prova 284: scarichi. Uso: python3 -m stock.ricerca.prova_284.scarica conta | merger | aste
merger: per gli 8-K con la voce 1.01 nei 365 giorni prima di un'entrata del quinto alto legge il documento principale e cerca «merger» (SEC, 1 richiesta ogni 2 secondi).
aste: prezzi d'asta mancanti in casa per tutti i comunicati (Alpaca, al massimo 15 richieste al minuto)."""
import glob, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests
import pyarrow.parquet as pq

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = DATI / "p284"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
FINE = pd.Timestamp("2024-12-31")


def cal():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-04") & (s.Date <= FINE)])


def lista_101():
    """Depositi da leggere: coppie (comunicato del quinto alto, 8-K 1.01 nei 365 giorni prima dell'entrata più tarda, R0+2)."""
    C = pd.read_parquet(D / "comunicati.parquet")
    a = C[C.alto][["cik", "acc", "r0"]].rename(columns={"acc": "acc_com"}).copy()
    g = cal()
    i = g.searchsorted(a.r0.to_numpy())
    for k in (1, 2):
        j = np.minimum(i + k, len(g) - 1)
        a[f"e{k}"] = g[j]
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet")
    d = d[(d.form == "8-K") & d["items"].str.split(",").map(lambda x: "1.01" in x)]
    d["ny"] = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    m = a.merge(d[["cik", "acc", "ny"]], on="cik")
    m = m[(m.ny < m.e2 + pd.Timedelta("09:30:00")) & (m.ny >= m.e1 - pd.Timedelta(365, "D"))]
    return m


def merger():
    m = lista_101()
    da = m[["cik", "acc"]].drop_duplicates().sort_values("acc").values.tolist()
    f = D / "merger.csv"
    fatti = set(pd.read_csv(f).acc) if f.exists() else set()
    if not f.exists():
        f.write_text("cik,acc,merger,byte\n")
    s = requests.Session()
    errori = 0
    t0 = time.time()
    for n, (cik, acc) in enumerate(da):
        if acc in fatti:
            continue
        url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}.txt"
        inizio = time.time()
        while True:
            try:
                r = s.get(url, headers=UA, timeout=60, stream=True)
                if r.status_code in (429, 403):
                    r.close(); print("troppe richieste, aspetto 10 minuti", flush=True); time.sleep(600); continue
                if r.status_code == 404:
                    r.close(); trovato, letti = -1, 0; break
                r.raise_for_status()
                testo = b""
                for c in r.iter_content(65536):
                    testo += c
                    if b"</DOCUMENT>" in testo or len(testo) > 3_000_000:
                        break
                r.close()
                primo = testo.split(b"</DOCUMENT>")[0].lower()
                trovato, letti = int(b"merger" in primo), len(primo)
                break
            except requests.RequestException as e:
                errori += 1
                print("errore", type(e).__name__, flush=True)
                if errori > 50: raise
                time.sleep(20)
        with open(f, "a") as h:
            h.write(f"{cik},{acc},{trovato},{letti}\n")
        if n % 200 == 0:
            print(n, "di", len(da), round(time.time() - t0), "s", flush=True)
        time.sleep(max(0, 2.05 - (time.time() - inizio)))
    print("FINITO", len(da))


def servono():
    """Coppie (simbolo, giorno) di cui serve l'asta: dal giorno R0+1 a R0+5 di ogni comunicato con S valida."""
    C = pd.read_parquet(D / "comunicati.parquet")
    C = C[C.S.notna()]
    g = cal()
    i = g.searchsorted(C.r0.to_numpy())
    R = []
    for k in (1, 2, 4, 5):
        ok = i + k < len(g)
        R.append(pd.DataFrame({"sim": C.simbolo.to_numpy()[ok], "g": g[i[ok] + k]}))
    return pd.concat(R).drop_duplicates()


def in_casa(serve):
    """Aste già scaricate (sim, g, ap, ch), solo fino al 2024 e solo le coppie che servono."""
    simboli = set(serve.sim)
    R = []
    for f in sorted(glob.glob(str(DATI / "**" / "*.parquet"), recursive=True)):
        if not any(x in f for x in ("aste", "/p198/", "/p227/prezzi/", "/p234/", "/p284/")):
            continue
        nomi = pq.ParquetFile(f).schema.names
        if not {"sim", "g", "ap", "ch"} <= set(nomi):
            continue
        d = pd.read_parquet(f, columns=["sim", "g", "ap", "ch"])
        d["g"] = pd.to_datetime(d.g)
        d = d[(d.g <= FINE) & d.sim.isin(simboli)]
        if len(d):
            R.append(d)
    d = pd.concat(R, ignore_index=True).drop_duplicates(["sim", "g"])
    return d.merge(serve, on=["sim", "g"])


def aste():
    from stock.ricerca.scarica_aste import scegli
    serve = servono()
    casa = in_casa(serve)
    m = serve.merge(casa[["sim", "g"]], on=["sim", "g"], how="left", indicator=True)
    m = m[m._merge == "left_only"].copy()
    print("servono", len(serve), "in casa", len(casa), "da chiedere", len(m), flush=True)
    m["blocco"] = m.g.dt.strftime("%G-%V").map({w: k // 2 for k, w in enumerate(sorted(m.g.dt.strftime("%G-%V").unique()))})
    (D / "aste").mkdir(exist_ok=True)
    richieste, ultimo, t0 = 0, 0.0, time.time()
    s = requests.Session()
    B = list(m.groupby("blocco"))
    for n, (b, x) in enumerate(B):
        S = sorted(x.sim.unique())
        for k in range(0, len(S), 100):
            sim = S[k:k + 100]
            dest = D / "aste" / f"{b:04d}_{k // 100}.parquet"
            if dest.exists():
                continue
            R, tok = [], None
            while True:
                p = dict(symbols=",".join(sim), start=str(x.g.min().date()), end=str(x.g.max().date()) + "T23:59:00Z", limit=10000, feed="sip")
                if tok: p["page_token"] = tok
                time.sleep(max(0, 4.2 - (time.time() - ultimo)))
                ultimo = time.time()
                try:
                    r = s.get("https://data.alpaca.markets/v2/stocks/auctions", params=p, timeout=60)
                except requests.RequestException:
                    time.sleep(10); continue
                richieste += 1
                if r.status_code == 429 or r.status_code >= 500:
                    time.sleep(20); continue
                if r.status_code == 400 and "invalid symbol" in r.text:
                    cattivo = r.json()["message"].split(":")[-1].strip()
                    print("simbolo non accettato", cattivo, flush=True)
                    sim = [z for z in sim if z != cattivo]; tok = None; R = []; continue
                if r.status_code != 200:
                    raise RuntimeError(f"{r.status_code} {r.text[:200]}")
                j = r.json()
                for z, L in (j.get("auctions") or {}).items():
                    for u in L:
                        R.append((z, u["d"], scegli(u.get("o"))[0], scegli([v for v in (u.get("c") or []) if v["t"][:10] == u["d"]])[0]))
                tok = j.get("next_page_token")
                if not tok: break
            d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"])
            d["g"] = pd.to_datetime(d.g)
            d[d.g <= FINE].astype({"ap": "float64", "ch": "float64"}).to_parquet(dest)
        if n % 10 == 0:
            print(n + 1, len(B), "richieste", richieste, round(time.time() - t0), "s", flush=True)
    print("FINITO richieste", richieste)


def conta():
    m = lista_101()
    s = servono()
    casa = in_casa(s)
    print("8-K 1.01 da leggere", m.acc.nunique(), "| aste che servono", len(s), "in casa", len(casa))


if __name__ == "__main__":
    {"conta": conta, "merger": merger, "aste": aste}[sys.argv[1]]()
