"""Prova 267: barre delle banche quotate (602x, 603x) fuori dall'elenco, per il segnale rimescolato. Al massimo 50 richieste al minuto.
Uso: python3 -m stock.ricerca.prova_267.banche  ->  dati/p267/banche.parquet e banche_legame.csv"""
import glob, re, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_267.elenco import D

RIC = Path(__file__).parents[1]
_u = [0.0]


def molti(sims, agg, asof=None):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(sims), "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": agg, "feed": "sip"}
        if asof:
            par["asof"] = asof
        if pagina:
            par["page_token"] = pagina
        time.sleep(max(0.0, 1.3 - (time.time() - _u[0]))); _u[0] = time.time()
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(10); continue
        if r.status_code == 400 and not pagina:
            if len(sims) == 1:
                return []
            m = len(sims) // 2
            return molti(sims[:m], agg, asof) + molti(sims[m:], agg, asof)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def main():
    codici = {6020, 6021, 6022, 6029, 6035, 6036}
    cik = set()
    for f in sorted(glob.glob(str(RIC / "dati" / "conti" / "20[12]*.parquet"))):
        if not "2016" <= Path(f).name[:4] <= "2024":
            continue
        d = pd.read_parquet(f, columns=["cik", "sic"]).drop_duplicates()
        cik |= set(d.cik[pd.to_numeric(d.sic, errors="coerce").isin(codici)].astype(int))
    fuori = set(pd.read_csv(D / "societa.csv").cik)
    loro = set(pd.read_csv(Path(__file__).parent / "eventi.csv").simbolo.dropna())
    cik -= fuori
    L = pd.read_parquet(RIC / "dati" / "legame.parquet")
    L = L[L.cik.isin(cik) & ~L.sim.isin(loro) & L.sim.map(lambda s: bool(re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", str(s))))]
    L = L[(L.a >= "2016-01-01") & (L.da <= "2024-12-31")][["sim", "cik", "da", "a"]]
    L.to_csv(D / "banche_legame.csv", index=False)
    g = L.groupby("sim").a.max()
    gruppi = {None: sorted(g[g >= "2025-01-01"].index)}
    for s, a in g[g < "2025-01-01"].items():
        giorno = max(a - pd.Timedelta(days=570), pd.Timestamp("2016-02-01"))
        chiave = f"{giorno.year}-{(giorno.month - 1) // 3 * 3 + 2:02d}-01"
        gruppi.setdefault(chiave, []).append(s)
    pezzi = []
    for asof, sims in gruppi.items():
        for i in range(0, len(sims), 60):
            parte = sims[i:i + 60]
            for agg in ("all", "raw"):
                R = molti(parte, agg, asof)
                if asof:
                    manca = sorted(set(parte) - {x[0] for x in R})
                    if manca:
                        R += molti(manca, agg)
                if R:
                    d = pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"])
                    pezzi.append(d[d.v > 0].assign(agg=agg))
    t = pd.concat(pezzi)
    a = t[t["agg"] == "all"].drop(columns="agg")
    r = t[t["agg"] == "raw"][["sim", "g", "c"]].rename(columns={"c": "grezzo"})
    u = a.merge(r, on=["sim", "g"]).drop(columns="v").drop_duplicates(["sim", "g"])
    u.to_parquet(D / "banche.parquet", index=False)
    print("cik banche", len(cik), "simboli", L.sim.nunique(), "con barre", u.sim.nunique(), "righe", len(u), "gruppi asof", len(gruppi))


if __name__ == "__main__":
    main()
