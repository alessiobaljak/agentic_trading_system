"""Prova 261: dagli eventi letti nel testo (dati/p261/letti.csv) agli eventi validi: ora di accettazione, società da legame(), prezzi, filtri, valore di borsa. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_261.eventi  ->  eventi.csv (e il conteggio per anno)"""
import gc, json, re, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.legame import legame, attacca
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.dati_comuni import NEW_YORK, FONDI

Q = Path(__file__).parent; DATI = Q.parent / "dati"; D = DATI / "p261"; (D / "barre").mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
SIMB = r"[A-Z]{1,5}(\.[A-Z]{1,2})?"
FONDO = re.compile(r"\bETF|\bETN|\bFunds?\b|iShares|ProShares|Direxion|SPDR|Vanguard|Invesco|WisdomTree|VanEck|Global X|First Trust|Grayscale|Bitwise|T-Rex|GraniteShares|Defiance|YieldMax|Roundhill|Tradr|Leverage Shares|\b[23]X\b|Bitcoin Trust|Preferred|Depositary|\bADRs?\b|\bADS\b|Notes due|\bNotes\b|Debentures|Warrant|\bRights?\b|\bUnits?\b|When.?Issued|Closed.?End|Municipal|Income Trust", re.I)


def calendario():
    d = pd.read_csv(DATI / "SPY.csv", index_col=0, parse_dates=True)
    return d.index[(d.index >= "2016-01-04") & (d.index <= "2024-12-31")]


def titoli():
    """Elenco completo di Alpaca (tutte le borse), solo lettura, per riconoscere fondi e non ordinarie."""
    f = D / "titoli.csv"
    if not f.exists():
        R = []
        for stato in ("active", "inactive"):
            r = requests.get("https://paper-api.alpaca.markets/v2/assets", params=dict(status=stato, asset_class="us_equity"), timeout=90); r.raise_for_status(); time.sleep(1.3)
            R += [dict(simbolo=a["symbol"], borsa=a.get("exchange", ""), stato=stato, nome=a.get("name", "")) for a in r.json()]
        pd.DataFrame(R).to_csv(f, index=False)
    return pd.read_csv(f, dtype=str, keep_default_na=False)


def vietati():
    t = titoli()
    t = t.sort_values("stato").drop_duplicates("simbolo")          # prima la voce attiva
    v = t[t.nome.str.contains(FONDO) | (t.borsa.isin(["ARCA", "BATS"]) & (t.simbolo != "CBOE"))].simbolo
    return set(v) | set(FONDI)


def tavola():
    """Le barre giornaliere già in casa (prova 176), senza volume zero, corrette con correggi(), con lo scambiato mediano di 60 sedute."""
    t = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "dollari"])
    t = t[(t.dollari > 0) & (t.data <= "2024-12-31")]
    t = t.sort_values(["col", "data"]).reset_index(drop=True)
    sbagliati = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
    for col, g in t[t.simbolo.isin(sbagliati)].groupby("col"):
        s = g.simbolo.iloc[0]
        C, O = correggi(g.set_index("data")[["c_a"]].rename(columns={"c_a": s}), g.set_index("data")[["o_a"]].rename(columns={"o_a": s}))
        t.loc[g.index, "c_a"] = C[s].to_numpy(); t.loc[g.index, "o_a"] = O[s].to_numpy()
    t["m60"] = t.groupby("col", sort=False).dollari.transform(lambda x: x.rolling(60, min_periods=60).median())
    return t


def da_alpaca(sim, asof=None):
    """Barre corrette e grezze di un simbolo che non è nella tavola grande. Meno di 50 richieste al minuto."""
    f = D / "barre" / f"{sim}{'_' + asof if asof else ''}.parquet"
    if not f.exists():
        parti = {}
        for agg in ("all", "raw"):
            R, tok = [], None
            while True:
                par = dict(symbols=sim, timeframe="1Day", start="2016-01-01", end="2024-12-31", limit=10000, adjustment=agg, feed="sip", **({"page_token": tok} if tok else {}), **({"asof": asof} if asof else {}))
                time.sleep(1.3)
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
                if r.status_code == 429:
                    time.sleep(10); continue
                if r.status_code == 400:
                    break
                r.raise_for_status(); j = r.json()
                for L in (j.get("bars") or {}).values():
                    R += L
                tok = j.get("next_page_token")
                if not tok:
                    break
            parti[agg] = pd.DataFrame(R, columns=["t", "o", "c", "v", "vw"])
        d = parti["all"].merge(parti["raw"][["t", "c", "v", "vw"]], on="t", suffixes=("", "_r"))
        d = pd.DataFrame(dict(data=pd.to_datetime(d.t, utc=True).dt.tz_convert(NEW_YORK).dt.tz_localize(None).dt.normalize(), o_a=d.o.astype(float), c_a=d.c.astype(float), c_r=d.c_r.astype(float), dollari=(d.v_r * d.vw_r).astype(float)))
        d = d[(d.dollari > 0) & (d.data <= "2024-12-31")].sort_values("data").reset_index(drop=True)
        if len(d):
            C, O = correggi(d.set_index("data")[["c_a"]].rename(columns={"c_a": sim}), d.set_index("data")[["o_a"]].rename(columns={"o_a": sim}))
            d["c_a"], d["o_a"] = C[sim].to_numpy(), O[sim].to_numpy()
        d["m60"] = d.dollari.rolling(60, min_periods=60).median()
        d.to_parquet(f)
    return pd.read_parquet(f)


def ore(v):
    """Ora di accettazione (New York) di ogni deposito, dagli elenchi dei depositi della SEC (acceptanceDateTime, in UTC)."""
    f = D / "ore.csv"
    ho = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=["acc", "utc"])
    a = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["acc", "utc"]); a = a[a.acc.isin(set(v.acc))]
    T = dict(zip(a.acc, a.utc.astype(str))); T.update(dict(zip(ho.acc, ho.utc)))
    mancano = v[~v.acc.isin(set(T))]

    def chiedi(url):
        for k in range(6):
            time.sleep(0.6)
            r = requests.get(url, headers=UA, timeout=90)
            if r.status_code == 200:
                return r.json()
            if r.status_code == 404:
                return None
            time.sleep(5 + 5 * k)
        raise RuntimeError("SEC: " + url)

    for cik, g in mancano.groupby("cik"):
        cerco = set(g.acc) - set(T)
        j = chiedi(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
        if j is None:
            continue
        blocchi = [j["filings"]["recent"]]
        altri = j["filings"].get("files", [])
        while True:
            for b in blocchi:
                for acc, t in zip(b["accessionNumber"], b["acceptanceDateTime"]):
                    if acc in cerco:
                        T[acc] = t[:19].replace("T", " "); cerco.discard(acc)
            if not cerco or not altri:
                break
            blocchi = [chiedi("https://data.sec.gov/submissions/" + altri.pop()["name"])]
    pd.DataFrame(sorted(T.items()), columns=["acc", "utc"]).to_csv(f, index=False)
    u = pd.to_datetime(v.acc.map(T))
    return u.dt.tz_localize("UTC").dt.tz_convert(NEW_YORK).dt.tz_localize(None)


def controlla_ore(v):
    """10 depositi a caso: l'ora contro il campo «Accepted» della pagina del deposito."""
    uguali = []
    for x in v.dropna(subset=["accettato"]).sample(10, random_state=261).itertuples():
        time.sleep(0.6)
        r = requests.get(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{x.acc.replace('-', '')}/{x.acc}-index.htm", headers=UA, timeout=60); r.raise_for_status()
        p = re.search(r'Accepted</div>\s*<div class="info">([\d\- :]+)<', r.text).group(1).strip()
        uguali.append(abs((pd.Timestamp(p) - x.accettato).total_seconds()) <= 1)
    return sum(uguali), len(uguali)


def azioni_dei(ciks):
    F = pd.read_parquet(DATI / "azioni_frontespizio.parquet"); F = F[F.cik.isin(ciks) & (F.azioni > 0)].copy()
    F["data"] = pd.to_datetime(F.data)
    F["noto"] = pd.to_datetime(F.depositato).fillna(F.data + pd.Timedelta(days=75))
    voci = ["CommonStockSharesOutstanding", "WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]
    C = []
    for f in sorted((DATI / "conti").glob("20*.parquet")):
        if not "2015q1" <= f.stem <= "2024q4":
            continue
        c = pd.read_parquet(f, columns=["cik", "tag", "ddate", "uom", "value", "accettato"])
        C.append(c[c.cik.isin(ciks) & c.tag.isin(voci) & (c.uom == "shares") & (c.value > 1e5)])
    C = pd.concat(C, ignore_index=True)
    C["data"] = pd.to_datetime(C.ddate.astype(str), format="%Y%m%d", errors="coerce"); C["noto"] = pd.to_datetime(C.accettato)
    C["ordine"] = C.tag.map({v: i for i, v in enumerate(voci)})
    return F, C


def azioni(F, C, cik, quando):
    """(numero, data a cui si riferisce, fonte): il frontespizio depositato prima, al massimo 400 giorni; altrimenti conti/."""
    x = F[(F.cik == cik) & (F.noto < quando) & (F.data >= quando - pd.Timedelta(days=400))]
    if len(x):
        x = x[x.data == x.data.max()].sort_values("noto")
        u = x[x.adsh == x.adsh.iloc[-1]]
        return float(u.azioni.sum()), u.data.iloc[0], "frontespizio"
    x = C[(C.cik == cik) & (C.noto < quando) & (C.data >= quando - pd.Timedelta(days=400))]
    if len(x):
        x = x[x.data == x.data.max()].sort_values(["ordine", "noto"])
        x = x[x.ordine == x.ordine.iloc[0]]
        x = x[x.noto == x.noto.max()]
        return float(x.value.max()), x.data.iloc[0], "conti"
    return np.nan, None, ""


def main():
    cal = calendario()
    L = pd.read_csv(D / "letti.csv", parse_dates=["data"], keep_default_na=False, na_values={"importo": [""]})
    v = L[L.primo & (L.data >= "2016-01-01") & (L.data <= "2024-12-31")].copy()
    v["accettato"] = ore(v).to_numpy()
    print("ora controllata sulla pagina: uguali %d su %d; senza ora %d" % (*controlla_ore(v), int(v.accettato.isna().sum())))
    Lg = legame(); Lg = Lg[Lg.sim.astype(str).str.fullmatch(SIMB)]
    T = tavola(); gruppi = dict(tuple(T.groupby("simbolo", sort=False)))
    V = vietati(); F, C = azioni_dei(set(v.cik))
    R = []
    for x in v.sort_values("accettato").itertuples():
        e = dict(acc=x.acc, cik=x.cik, societa=x.societa, modulo=x.modulo, documento=x.documento, accettato=x.accettato, voci=x.voci, importo=x.importo,
                 simbolo="", col="", serie="", segnale="", entrata="", chiusura=np.nan, m60=np.nan, azioni=np.nan, fonte_azioni="", valore=np.nan, intensita=np.nan, scarto="")
        R.append(e)
        if pd.isna(x.accettato):
            e["scarto"] = "senza ora di accettazione"; continue
        prima = cal[cal + pd.Timedelta(hours=16) < x.accettato]
        dopo = cal[cal + pd.Timedelta(hours=9) >= x.accettato]
        if not len(prima):
            e["scarto"] = "prima del 2016"; continue
        if not len(dopo):
            e["scarto"] = "entrata dopo il 2024"; continue
        g = prima[-1]; e["segnale"], e["entrata"] = str(g.date()), str(dopo[0].date())
        sim = Lg[(Lg.cik == x.cik) & (Lg.da <= g) & (Lg.a >= g)].sim.unique()
        if not len(sim):
            e["scarto"] = "società senza serie (legame)"; continue
        buoni = []
        for s in sim:
            trovato = None
            if s in gruppi:
                for col, y in gruppi[s].groupby("col"):
                    if y.data.iloc[0] <= g and y.data.iloc[-1] >= g:
                        trovato = (y, "tavola", col)
            if trovato is None:
                for asof in (None, str(g.date())):
                    y = da_alpaca(s, asof)
                    if len(y) and y.data.iloc[0] <= g <= y.data.iloc[-1]:
                        trovato = (y, "alpaca" + ("_asof" if asof else ""), s + ("@" + asof if asof else "")); break
            if trovato:
                p = trovato[0][trovato[0].data <= g]
                if len(p) and (g - p.data.iloc[-1]).days <= 7:
                    buoni.append((p.dollari.tail(60).median(), s, p, trovato[1], trovato[2]))
        if not buoni:
            e["scarto"] = "senza prezzi il giorno del segnale"; continue
        _, s, p, fonte, col = max(buoni, key=lambda z: z[0])
        u = p.iloc[-1]
        e.update(simbolo=s, col=col, serie=fonte, chiusura=float(u.c_r), m60=float(u.m60) if pd.notna(u.m60) else np.nan)
        if s in V:
            e["scarto"] = "fondo o non ordinaria"
        elif u.c_r < 5:
            e["scarto"] = "chiusura sotto 5 $"
        elif pd.isna(u.m60):
            e["scarto"] = "meno di 60 sedute di storia"
        elif u.m60 < 1e7:
            e["scarto"] = "scambiato mediano sotto 10 milioni"
        n, quando_n, fonte_n = azioni(F, C, x.cik, x.accettato)
        if pd.notna(n):
            q = p[p.data <= quando_n]
            if len(q):
                k = (u.c_a / u.c_r) / (q.c_a.iloc[-1] / q.c_r.iloc[-1])
                if k > 1.4 or k < 0.72:
                    n *= k
            e.update(azioni=n, fonte_azioni=fonte_n, valore=n * u.c_r, intensita=x.importo / (n * u.c_r))
    E = pd.DataFrame(R)
    E["valido"] = E.scarto == ""
    E.to_csv(Q / "eventi.csv", index=False)
    ok = E[E.valido]; anno = pd.to_datetime(ok.entrata).dt.year
    print("eventi", len(E), "validi", len(ok), "senza valore di borsa", int(ok.intensita.isna().sum()), E.scarto.value_counts().to_dict())
    print("validi per anno", anno.value_counts().sort_index().to_dict())
    print("con intensità >= 2% per anno", pd.to_datetime(ok[ok.intensita >= 0.02].entrata).dt.year.value_counts().sort_index().to_dict())
    print("intensità: quantili", ok.intensita.quantile([0, .05, .25, .5, .75, .95, 1]).round(3).to_dict())


if __name__ == "__main__":
    main()
