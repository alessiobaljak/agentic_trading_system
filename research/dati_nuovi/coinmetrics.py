"""CoinMetrics gratuito (community, senza chiave), un valore al giorno: il valore di mercato diviso il valore al costo di ogni moneta (CapMVRVCur) e, solo per Bitcoin ed Ether, le monete
che entrano ed escono dalle borse e quelle ferme lì (FlowInExNtv, FlowOutExNtv, SplyExNtv). Uso: python3 coinmetrics.py  (riprendibile, un file per moneta)."""
import csv, io
try:
    from research.dati_nuovi import comune as c
except ImportError:                          # lanciato dalla sua cartella
    import comune as c

B = "https://community-api.coinmetrics.io/v4/"
OUT = c.GREZZI / "coinmetrics"
passo = c.Passo(0.7)
DAL = "2018-01-01"


def serie(moneta, misure):
    righe, pagina = [], None
    while True:
        u = f"{B}timeseries/asset-metrics?assets={moneta}&metrics={','.join(misure)}&frequency=1d&start_time={DAL}&page_size=10000&paging_from=start" + (f"&next_page_token={pagina}" if pagina else "")
        d = c.js(u, passo)
        righe += d["data"]
        pagina = d.get("next_page_token")
        if not pagina:
            return righe


def main():
    cat = c.js(B + "catalog-v2/asset-metrics?metrics=CapMVRVCur&page_size=10000", passo)["data"]
    lavori = [("valore_al_costo", x["asset"], ["CapMVRVCur"]) for x in cat] + [("borse", m, ["FlowInExNtv", "FlowOutExNtv", "SplyExNtv"]) for m in ("btc", "eth")]
    print("serie", len(lavori), flush=True)
    for n, (tipo, m, mis) in enumerate(lavori, 1):
        segno = OUT / tipo / f"{m}.fatto"
        if segno.exists():
            continue
        r = serie(m, mis)
        for p in ("fino_2024", "chiuso"):
            s = io.StringIO()
            w = csv.writer(s)
            w.writerow(["giorno"] + mis + [f"{x}_stato" for x in mis])
            k = [x for x in r if c.parte(x["time"][:10]) == p]
            for x in k:
                w.writerow([x["time"][:10]] + [x.get(y, "") for y in mis] + [x.get(f"{y}-status", "") for y in mis])
            if k:
                c.scrivi_gz(OUT / tipo / p / f"{m}.csv.gz", s.getvalue())
        segno.parent.mkdir(parents=True, exist_ok=True)
        segno.write_text(str(len(r)))
        if n % 25 == 0:
            print(n, flush=True)
    print("fine", flush=True)


if __name__ == "__main__":
    main()
