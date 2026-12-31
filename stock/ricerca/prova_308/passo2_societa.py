"""Passo 2: dagli 8-K alle società con prezzi (un filtro largo di universo), poi l'elenco depositi della SEC per l'ora di accettazione e il motivo della sparizione. Nessun rendimento."""
import gzip, json, re
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.prova_308.comune import D, RIC, FINE, chiedi

FONDI_NOME = re.compile(r"\b(ETF|ETN|ETFs|Fund|ProShares|Direxion|iShares|SPDR|Invesco DB|Index)\b", re.I)
NON_ORDINARIE = re.compile(r"(Warrant|\bUnits?\b|Preferred|Preference|\bRights?\b|Notes due|Debenture|American Depositary|Depositary Shares|\bADS\b|\bADR\b)", re.I)
SUFFISSO = re.compile(r"\.(WS|WT|U|UN|R|RT|PR[A-Z]?|WD|CL)$|\.PR|\.WS")


def leggi_eventi():
    R, conta = {}, dict(depositi=0, rettifiche=0, v201=0, veicoli=0)
    for f in sorted((D / "mesi").glob("*.json.gz")):
        for ciks, data, adsh, form, items, sics, nomi in json.loads(gzip.decompress(f.read_bytes()))["hit"]:
            if adsh in R:
                continue
            R[adsh] = None
            conta["depositi"] += 1
            if form != "8-K":
                conta["rettifiche"] += 1
            elif "2.01" in items:
                conta["v201"] += 1
            elif "6770" in (sics or []):
                conta["veicoli"] += 1
            else:
                R[adsh] = dict(cik=int(ciks[0]), data=data, adsh=adsh)
    e = pd.DataFrame([x for x in R.values() if x])
    e["data"] = pd.to_datetime(e.data)
    return e[e.data <= FINE].sort_values(["data", "cik"]).reset_index(drop=True), conta


def tavole():
    """Barre di tutte le serie legate, con la mediana del controvalore di 60 sedute (almeno 20 barre) e il segno di ordinaria."""
    L = pd.read_parquet(RIC / "legame_tutte.parquet")
    p = pd.read_parquet(RIC / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_r", "dollari"])
    s = pd.read_csv(RIC / "SPY.csv", parse_dates=["Date"])
    K = pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-01") & (s.Date <= FINE)])
    p = p[p.data.isin(K)].sort_values(["col", "data"]).reset_index(drop=True)
    p["i"] = K.get_indexer(p.data)
    # mediana sulle barre presenti nelle ultime 60 sedute
    p["med"] = np.nan
    med = p.set_index("data").groupby("col", sort=False).dollari.rolling(60, min_periods=20).median()
    p["med"] = med.to_numpy()
    buchi = p.i - p.groupby("col").i.shift(59) > 59          # se ci sono buchi la finestra di 60 barre va oltre 60 sedute: si rifà a mano
    for k in np.flatnonzero(buchi.to_numpy()):
        x = p.iloc[k - 59:k + 1]
        v = x.dollari[x.i > p.i.iat[k] - 60]
        p.iat[k, p.columns.get_loc("med")] = v.median() if len(v) >= 20 else np.nan
    nomi = pd.read_csv(RIC / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    fondi = set(pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_272/fondi_esclusi.csv", keep_default_na=False).simbolo)
    sim = p[["col", "simbolo"]].drop_duplicates("col")
    buone = set()
    for col, z in sim.itertuples(index=False):
        z = z.split("~")[0]
        n = str(nomi.get(z, ""))
        if z not in fondi and not FONDI_NOME.search(n) and not NON_ORDINARIE.search(n) and not SUFFISSO.search(z):
            buone.add(col)
    p["ordinaria"] = p.col.isin(buone)
    return K, L, p


def societa(cik):
    """Depositi fino al 31/12/2024: [numero, modulo, data, accettato, voci]."""
    f = D / "sec" / f"{cik}.json.gz"
    if f.exists():
        return json.loads(gzip.decompress(f.read_bytes()))
    r = chiedi(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    j = r.json() if r is not None else {}
    fr = j.get("filings", {})
    blocchi = [fr.get("recent", {})]
    for extra in fr.get("files", []):
        if extra.get("filingTo", "9999") >= "2016-01-01" and extra.get("filingFrom", "") <= "2024-12-31":
            x = chiedi("https://data.sec.gov/submissions/" + extra["name"])
            blocchi.append(x.json() if x is not None else {})
    R = []
    utili = re.compile(r"^(8-K|DEFM14|PREM14|SC TO|SC 14D9|SC 13E3|25|15-|425)")
    for b in blocchi:
        for i in range(len(b.get("accessionNumber", []))):
            if "2016-01-01" <= b["filingDate"][i] <= "2024-12-31" and utili.match(b["form"][i]):
                R.append([b["accessionNumber"][i], b["form"][i], b["filingDate"][i], b["acceptanceDateTime"][i], b["items"][i]])
    out = dict(nome=j.get("name"), sic=j.get("sic"), depositi=R)
    f.parent.mkdir(exist_ok=True)
    f.write_bytes(gzip.compress(json.dumps(out).encode()))
    return out


def main():
    e, conta = leggi_eventi()
    K, L, p = tavole()
    p.to_parquet(D / "tavola.parquet", index=False, compression="zstd")
    e["g"] = e.data.dt.strftime("%Y-%m-%d")
    # tutte le serie della società valide al giorno del deposito
    x = e.merge(L[["col", "cik", "da", "a"]], on="cik")
    x = x[(x.data >= x.da - pd.Timedelta(10, "D")) & (x.data <= x.a)].copy()
    con_serie = x.adsh.nunique()
    largo = set()
    gruppi = {c: (g.i.to_numpy(), ((g.c_r >= 5) & (g.med >= 1e6) & g.ordinaria).to_numpy()) for c, g in p.groupby("col")}
    for r in x.itertuples():
        i, ok = gruppi[r.col]
        s0 = K.searchsorted(r.data)
        if ok[(i >= s0) & (i <= s0 + 2)].any():
            largo.add(r.adsh)
    scelti = e[e.adsh.isin(largo)]
    scelti[["cik", "g", "adsh"]].to_csv(D / "candidati.csv", index=False)
    json.dump(dict(conta, eventi=len(e), con_serie=con_serie, candidati=len(scelti), societa=int(scelti.cik.nunique())), open(D / "conteggio.json", "w"))
    print(json.load(open(D / "conteggio.json")), flush=True)
    for n, cik in enumerate(sorted(scelti.cik.unique())):
        societa(int(cik))
        if n % 100 == 0:
            print("società", n, flush=True)
    print("fatto")


if __name__ == "__main__":
    main()
