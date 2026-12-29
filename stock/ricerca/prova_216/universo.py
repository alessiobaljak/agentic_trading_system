"""Prova 216: per il segnale rimescolato, le barre di tutte le azioni NYSE/Nasdaq/NYSE American (anche non più attive) nella finestra di ogni caso.
Solo lettura, niente dopo il 31/12/2024. Uso: python3 -m stock.ricerca.prova_216.universo"""
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from stock.ricerca import vault, dati_comuni as dc
from stock.ricerca.prova_216.prezzi import QUI, D, chiedi


def scarica(sim, da, a, asof, adj):
    R, tok = [], None
    while True:
        par = dict(symbols=",".join(sim), timeframe="1Day", start=da, end=a, limit=10000, adjustment=adj, feed="sip", asof=asof)
        if tok: par["page_token"] = tok
        try: j = chiedi("v2/stocks/bars", par)
        except Exception:
            if len(sim) == 1: return []
            m = len(sim) // 2; return scarica(sim[:m], da, a, asof, adj) + scarica(sim[m:], da, a, asof, adj)
        for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"][:10], x["c"], x["v"]) for x in L if x["v"] > 0]
        tok = j.get("next_page_token")
        if not tok: return R


def main():
    t = dc.elenco_titoli()
    nomi = t.nome.fillna("")
    t = t[~nomi.str.contains(r"\bETF\b|\bETN\b|\bFund\b|Warrant|\bRights?\b|\bUnits?\b|Preferred|Depositary Shares Representing", case=False, regex=True) & t.simbolo.str.match(r"^[A-Z]{1,5}(\.[A-Z])?$")]
    S = sorted(t.simbolo); casi = pd.read_csv(QUI / "casi.csv"); casi = casi[casi.incluso == "si"]
    print("titoli", len(S))
    for r in casi.itertuples():
        d0 = pd.Timestamp(r.accettazione_utc[:10]); a = min(pd.Timestamp(r.efficacia) + pd.Timedelta(days=25), vault.FINE_SVILUPPO)
        f = D / f"universo_{r.simbolo}.parquet"
        if f.exists(): continue
        pezzi = [S[i:i + 150] for i in range(0, len(S), 150)]
        args = (str((d0 - pd.Timedelta(days=40)).date()), str(a.date()), str(d0.date()))
        out = {}
        for adj in ("raw", "all"):
            with ThreadPoolExecutor(4) as p:
                out[adj] = [x for L in p.map(lambda z: scarica(z, *args, adj), pezzi) for x in L]
        raw = pd.DataFrame(out["raw"], columns=["sim", "g", "c", "v"]); adj = pd.DataFrame(out["all"], columns=["sim", "g", "ca", "v2"]).drop(columns="v2")
        d = raw.merge(adj, on=["sim", "g"]); d["g"] = pd.to_datetime(d.g); d[["c", "ca"]] = d[["c", "ca"]].astype("float32")
        vault.controlla_serie(d.set_index("g"), prova=216)
        d.to_parquet(f, compression="zstd")
        print(r.simbolo, len(d), d.sim.nunique(), f.stat().st_size // 1000000, "MB", flush=True)


if __name__ == "__main__": main()
