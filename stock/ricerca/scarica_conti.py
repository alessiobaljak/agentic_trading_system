"""I numeri dei bilanci al loro giorno: «Financial Statement Data Sets» della SEC, un trimestre alla volta, solo le voci utili (prove 195 e 196).
Uno zip per volta, poi cancellato. Uso: python3 -m stock.ricerca.scarica_conti [2009q2 2024q4]. Scrive ricerca/dati/conti/AAAAqN.parquet."""
import io, sys, time, zipfile
from pathlib import Path
import pandas as pd, requests
D = Path(__file__).with_name("dati") / "conti"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
URL = "https://www.sec.gov/files/dera/data/financial-statement-data-sets/{}.zip"
VOCI = {"NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "Assets", "StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", "GrossProfit", "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet", "CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold",
        "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations", "WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
        "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "CommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding", "EarningsPerShareDiluted", "EarningsPerShareBasic"}


def trimestri(da, a):
    x = [f"{y}q{q}" for y in range(2009, 2025) for q in (1, 2, 3, 4)]; return [t for t in x if da <= t <= a]


def uno(t):
    f = D / f"{t}.parquet"
    if f.exists(): return None
    for k in range(4):
        r = requests.get(URL.format(t), headers=UA, timeout=300)
        if r.ok: break
        time.sleep(5 * (k + 1))
    r.raise_for_status(); P = []; z = zipfile.ZipFile(io.BytesIO(r.content))
    s = pd.read_csv(z.open("sub.txt"), sep="\t", dtype=str, keep_default_na=False, usecols=["adsh", "cik", "name", "sic", "form", "period", "fy", "fp", "fye", "filed", "accepted"], quoting=3, encoding="utf-8", encoding_errors="replace")
    with z.open("num.txt") as h:                                # riga per riga: le note in fondo possono contenere tabulazioni
        nomi = h.readline().decode().rstrip("\r\n").split("\t"); assert nomi[-1] == "footnote", nomi
        k = [nomi.index(c) for c in ("adsh", "tag", "ddate", "qtrs", "uom", "value")]; vuote = [nomi.index(c) for c in ("coreg", "segments") if c in nomi]      # solo il consolidato: niente segmenti ne' co-registranti
        for riga in h:
            x = riga.decode("utf-8", "replace").split("\t", len(nomi) - 1)
            if x[1] in VOCI and not any(x[v] for v in vuote): P.append([x[c] for c in k])
    assert nomi[1] == "tag"
    n = pd.DataFrame(P, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value"]); n["value"] = pd.to_numeric(n.value, errors="coerce"); n["qtrs"] = pd.to_numeric(n.qtrs, errors="coerce").astype("Int16"); n = n[n.value.notna()].merge(s, on="adsh", how="inner")
    n["accettato"] = pd.to_datetime(n.pop("accepted"), errors="coerce"); n["cik"] = n.cik.astype("int64"); assert n.accettato.notna().mean() > .99, t
    n = n[n.accettato < pd.Timestamp("2025-01-01")]             # niente dopo il 31/12/2024 (ora di New York)
    n.to_parquet(D / f"{t}.parziale", index=False); (D / f"{t}.parziale").rename(f); return len(n), n.cik.nunique(), round(len(r.content) / 1e6)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True); da, a = (sys.argv[1:3] + ["2009q2", "2024q4"])[:2] if len(sys.argv) > 2 else ("2009q2", "2024q4")
    for t in trimestri(da, a):
        e = uno(t)
        if e: print(t, "righe", e[0], "societa'", e[1], "MB", e[2], flush=True); time.sleep(1)
    print("FINITO", len(list(D.glob("*.parquet"))), "trimestri", flush=True)
