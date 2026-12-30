"""Prova 219, dati. Uso: python3 -m stock.ricerca.prova_219.scarica eps | barre | calendario. Scrive in ricerca/dati/p219/. Niente dopo il 31/12/2024."""
import re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.simboli import simboli_noti

D = Path(__file__).resolve().parents[1] / "dati" / "p219"
DOLT = "https://www.dolthub.com/api/v1alpha1/post-no-preference/earnings/master"
UA = {"User-Agent": "ricerca-azioni/1.0"}


def dolt(q):
    """Tutte le righe di una query, 1000 alla volta."""
    R, k = [], 0
    while True:
        for t in range(8):
            time.sleep(0.5)
            try:
                j = requests.get(DOLT, params={"q": f"{q} limit 1000 offset {k}"}, headers=UA, timeout=120).json()
                if j.get("query_execution_status") in ("Success", "RowLimit"): break
            except (requests.RequestException, ValueError): pass
            time.sleep(10)
        else: raise RuntimeError("DoltHub non risponde: " + q)
        R += j["rows"]
        if len(j["rows"]) < 1000: return R
        k += 1000


def eps():
    """Solo trimestri chiusi entro il 30/9/2024; quattro richieste in parallelo, un trimestre ciascuna."""
    fine = [str(x.date()) for x in pd.date_range("2016-07-01", "2024-09-30", freq="QE")]
    inizi = ["2016-07-01"] + [str((pd.Timestamp(f) + pd.Timedelta("1D")).date()) for f in fine[:-1]]
    (D / "eps_pezzi").mkdir(exist_ok=True)

    def uno(a):
        prima, f = a; dest = D / "eps_pezzi" / f"{f}.parquet"
        if dest.exists(): return
        pd.DataFrame(dolt(f"select act_symbol,period_end_date,reported,estimate from eps_history where period_end_date>='{prima}' and period_end_date<='{f}' order by act_symbol,period_end_date")).to_parquet(dest); print(f, flush=True)
    with ThreadPoolExecutor(5) as p: list(p.map(uno, zip(inizi, fine)))
    d = pd.concat([pd.read_parquet(D / "eps_pezzi" / f"{f}.parquet") for f in fine], ignore_index=True)
    d.to_parquet(D / "eps.parquet"); print("FINITO", len(d))


def calendario():
    R = []
    for m in pd.date_range("2020-01-01", "2024-12-01", freq="MS"):
        R += dolt(f"select * from earnings_calendar where date>='{m.date()}' and date<='{(m + pd.offsets.MonthEnd(0)).date()}' order by date,act_symbol")
    pd.DataFrame(R).to_parquet(D / "calendario.parquet"); print("calendario", len(R))


def alpaca(par):
    for t in range(10):
        time.sleep(0.9)
        try: r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=120)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code in (429, 500, 502, 503, 504): time.sleep(10); continue
        return r
    raise RuntimeError("Alpaca non risponde")


def barre(S, adj, asof=None):
    righe, pagina = [], None
    while True:
        par = dict(symbols=",".join(S), timeframe="1Day", start="2016-01-01", end="2024-12-31", limit=10000, adjustment=adj, feed="sip")
        if asof: par["asof"] = asof
        if pagina: par["page_token"] = pagina
        r = alpaca(par)
        if r.status_code == 400:
            if len(S) == 1: return []
            m = len(S) // 2; return barre(S[:m], adj, asof) + barre(S[m:], adj, asof)
        r.raise_for_status(); j = r.json()
        for s, L in (j.get("bars") or {}).items(): righe += [(s, b["t"][:10], b["c"], b["v"], b.get("vw", b["c"])) for b in L]
        pagina = j.get("next_page_token")
        if not pagina: return righe


def tavola(R):
    d = pd.DataFrame(R, columns=["sim", "g", "c", "v", "vw"])
    d = d[(d.v > 0) & (d.g <= "2024-12-31")]           # volume zero buttato
    return d.assign(sim=d.sim.astype("category"), g=pd.to_datetime(d.g), c=d.c.astype("float32"), v=d.v.astype("float64"), vw=d.vw.astype("float32"))


def blocco(a):
    k, S, adj = a
    f = D / "barre" / f"{adj}_{k:03d}.parquet"
    if f.exists(): return
    tavola(barre(S, adj)).to_parquet(f, index=False, compression="zstd")


def scarica_barre():
    (D / "barre").mkdir(exist_ok=True)
    f = D / "simboli.txt"
    if not f.exists():
        e = pd.read_parquet(D / "eps.parquet").act_symbol
        s = sorted(set(simboli_noti()) | {x for x in e if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", str(x))})
        f.write_text("\n".join(s))
    S = f.read_text().split()
    lavori = [(i // 100, S[i:i + 100], adj) for adj in ("raw", "all") for i in range(0, len(S), 100)]
    print("simboli", len(S), "blocchi", len(lavori), flush=True)
    t = time.time()
    with ThreadPoolExecutor(3) as p:
        for n, _ in enumerate(p.map(blocco, lavori)):
            if n % 20 == 0: print(n, len(lavori), int(time.time() - t), flush=True)
    print("FINITO", flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    {"eps": eps, "barre": scarica_barre, "calendario": calendario}.get(sys.argv[1], lambda: None)()


def coda():
    """Trimestri chiusi fra ottobre e novembre 2024, solo per i simboli con un 8-K 2.02 accettato entro il 31/12/2024 (lettura 14 di AMBIGUITA.md)."""
    from stock.ricerca.prova_184.scarica import moduli
    dep = pd.read_parquet(D.parent / "p184" / "depositi.parquet")
    dep = dep[(dep.form == "8-K") & (dep.utc >= "2024-11-08") & dep["items"].str.split(",").map(lambda v: "2.02" in v)]
    m = moduli(); m = m[(m.data >= "2023-06-01") & m.cik.isin(set(dep.cik))]
    sim = sorted({x for x in m.sim if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", x)})
    R = []
    for i in range(0, len(sim), 150):
        S = ",".join(f"'{x}'" for x in sim[i:i + 150])
        R += dolt(f"select act_symbol,period_end_date,reported,estimate from eps_history where act_symbol in ({S}) and period_end_date>'2024-09-30' and period_end_date<='2024-11-30' order by act_symbol,period_end_date")
    pd.DataFrame(R).to_parquet(D / "eps_coda.parquet"); print("coda", len(R))


if __name__ == "__main__" and sys.argv[1] == "coda":
    coda()


def pannello(adj):
    d = pd.concat([pd.read_parquet(f) for f in sorted((D / "barre").glob(f"{adj}_*.parquet"))], ignore_index=True)
    d["sim"] = d.sim.astype(str)
    return d


def split():
    """Chiusure corrette per i soli frazionamenti, per i simboli in cui grezzo/corretto salta di oltre il 20% da un giorno all'altro."""
    a, r = pannello("all"), pannello("raw")
    j = r[["sim", "g", "c"]].merge(a[["sim", "g", "c"]], on=["sim", "g"], suffixes=("_r", "_a")).sort_values(["sim", "g"])
    k = j.c_r.astype(float) / j.c_a.astype(float)
    s = sorted(set(j.sim[((k / k.groupby(j.sim).shift()) - 1).abs() > 0.2]))
    R = []
    for i in range(0, len(s), 100):
        R.append(tavola(barre(s[i:i + 100], "split")))
    pd.concat(R, ignore_index=True).assign(sim=lambda x: x.sim.astype(str)).to_parquet(D / "split.parquet", index=False, compression="zstd"); print("simboli con salti", len(s))


if __name__ == "__main__" and sys.argv[1] == "split":
    split()
