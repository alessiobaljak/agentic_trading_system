"""Prova 220: dai documenti classificati agli eventi (ora, società col legame, filtri) e prezzi di Alpaca fino al 31/12/2024. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_220.eventi prezzi | eventi"""
import gzip, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.legame import legame

D = dc.DATI / "p220"; QUI = Path(__file__).resolve().parent; NY = "America/New_York"
MIN_PREZZO, MIN_SCAMBI, SEDUTE, RITARDO_MAX, STESSA = 5.0, 10e6, 20, 5, 10
CORTE = pd.to_datetime(["2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24",
                        "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"])
_ultimo = [0.0]


def chiedi(percorso, par):
    for t in range(8):
        a = 0.4 - (time.time() - _ultimo[0])
        if a > 0: time.sleep(a)
        _ultimo[0] = time.time()
        r = requests.get(f"https://data.alpaca.markets/v2/stocks/{percorso}", params=par, timeout=60)
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5); continue
        if r.status_code in (400, 422): return {}
        r.raise_for_status(); return r.json()
    raise RuntimeError("Alpaca non risponde: mi fermo")


def pagine(percorso, par, chiave, s):
    righe = []
    while True:
        j = chiedi(percorso, par); righe += (j.get(chiave) or {}).get(s, [])
        if not j.get("next_page_token"): return righe
        par = dict(par, page_token=j["next_page_token"])


def barre(s, asof, t):
    """Barre giornaliere (data, Open, Close, Volume), senza i giorni a volume zero. Riusa i file in casa (senza asof)."""
    f = dc.DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{t}.csv.gz"
    if not asof and f.exists():
        d = pd.read_csv(f, usecols=["ora", "Open", "Close", "Volume"])
    else:
        par = dict(symbols=s, timeframe="1Day", start="2015-01-01", end="2024-12-31", limit=10000, adjustment=t, feed="sip")
        if asof: par["asof"] = asof
        d = pd.DataFrame(pagine("bars", par, "bars", s), columns=["t", "o", "c", "v"]).rename(columns={"t": "ora", "o": "Open", "c": "Close", "v": "Volume"})
        if len(d): d["ora"] = pd.to_datetime(d.ora, utc=True).dt.tz_convert(NY).astype(str)
    d.index = pd.DatetimeIndex(pd.to_datetime(d.ora.astype(str).str[:10])); d = d[~d.index.duplicated()]
    return vault.taglia(d[d.Volume > 0][["Open", "Close", "Volume"]])


def calendario():
    f = D / "spy.parquet"
    if not f.exists():
        a, r = barre("SPY", "", "all"), barre("SPY", "", "raw")
        a.join(r[["Close", "Volume"]], rsuffix="_raw").to_parquet(f)
    x = pd.read_parquet(f); return x.loc["2016-01-01":]


def seduta_di_entrata(t, cal):
    g = t.normalize(); i = int(cal.searchsorted(g))
    if i < len(cal) and cal[i] == g:
        return i if t <= g + pd.Timedelta(hours=12.75 if g in CORTE else 15.75) else i + 1
    return i


def societa(cik_testo, giorno, L):
    """(cik, simbolo, tipo di riga del legame) valido quel giorno; None se la società non è nel legame."""
    ordine = {"forte": 0, "confermato": 1, "simbolo": 2}
    for c in (int(x) for x in cik_testo.split()):
        x = L.get(c)
        if x is None: continue
        x = x[(x.da <= giorno) & (giorno <= x.a)]
        if len(x):
            r = x.assign(o=x.tipo.map(ordine), l=x.sim.str.len()).sort_values(["o", "n", "l", "sim"], ascending=[True, False, True, True]).iloc[0]
            return c, r.sim, r.tipo
    return None


def candidati():
    """Un evento per emissione, con ora, società e seduta di entrata (senza prezzi)."""
    c = pd.read_csv(D / "classificati.csv", dtype={"ciks": str}, keep_default_na=False); v = c[c.esito == "valido"].merge(pd.read_csv(D / "ore.csv"), on="acc")
    v["accettato"] = pd.to_datetime(v.accettato, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
    cal = calendario().index; v = v[v.accettato <= vault.FINE_SVILUPPO + pd.Timedelta(days=1)].sort_values(["accettato", "acc"]).reset_index(drop=True)
    L = legame(); L = L[L.sim.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")]; L = {int(k): g for k, g in L.groupby("cik")}
    ultimo, R = {}, []
    for r in v.to_dict("records"):
        r["e"] = seduta_di_entrata(r["accettato"], cal); chiave = int(r["ciks"].split()[0])
        if chiave in ultimo and r["e"] - ultimo[chiave] <= STESSA: continue          # stessa emissione
        ultimo[chiave] = r["e"]
        com = pd.Timestamp(r["data_comunicato"]); r["sedute_ritardo"] = int(((cal > com) & (cal <= r["accettato"].normalize())).sum())
        s = societa(r["ciks"], r["accettato"].normalize(), L)
        r["cik"], r["simbolo"], r["legame"] = s if s else (chiave, "", "")
        r["asof"] = str(r["accettato"].date()) if r["legame"] == "simbolo" else ""
        R.append(r)
    return pd.DataFrame(R), cal, len(v)


def serie(chiavi):
    """Scarica (o riprende) le barre grezze e corrette per le coppie (simbolo, asof)."""
    f = D / "barre.parquet"; vecchie = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["chiave", "data", "Open", "Close", "raw", "vraw"])
    fatte = set(vecchie.chiave); nuove = []; vuote = D / "vuote.txt"; fatte |= set(vuote.read_text().split()) if vuote.exists() else set(); senza = []
    for k, (s, asof) in enumerate(chiavi):
        ch = f"{s}@{asof}"
        if ch in fatte: continue
        a, r = barre(s, asof, "all"), barre(s, asof, "raw")
        j = a[["Open", "Close"]].join(r[["Close", "Volume"]].rename(columns={"Close": "raw", "Volume": "vraw"}), how="inner")
        if len(j): nuove.append(j.rename_axis("data").reset_index().assign(chiave=ch))
        else: senza.append(ch)
        if k % 100 == 0: print("serie", k, len(chiavi), flush=True)
    d = pd.concat([vecchie] + nuove, ignore_index=True) if nuove else vecchie
    d.to_parquet(f)
    if senza: vuote.open("a").write("\n".join(senza) + "\n")
    return {k: g.set_index("data")[["Open", "Close", "raw", "vraw"]].astype(float) for k, g in d.groupby("chiave")}


def prezzi():
    v, cal, _ = candidati(); v = v[v.simbolo != ""]
    B = serie(sorted({(s, a) for s, a in zip(v.simbolo, v["asof"])}))
    # dove la serie di oggi non ha barre attorno all'evento si riprova con la data (asof)
    altre = []
    for r in v[v["asof"] == ""].itertuples():
        x = B.get(f"{r.simbolo}@")
        if x is None or not len(x.loc[cal[max(r.e - 20, 0)]:cal[min(r.e, len(cal) - 1)]]): altre.append((r.simbolo, str(r.accettato.date())))
    B = serie(sorted(set(altre))); print("FINITO serie", len(B), "riprovate con asof", len(set(altre)))


def misura(x, i, cal):
    """(chiusura non corretta di i-1, mediana degli scambi in dollari delle 20 sedute prima di i); None se manca una seduta."""
    if i < SEDUTE or i > len(cal): return None
    y = x.reindex(cal[i - SEDUTE:i])
    if y.raw.isna().any(): return None
    return float(y.raw.iloc[-1]), float((y.raw * y.vraw).median())


def altra_borsa(sim, testo, borse):
    s = re.escape(sim)
    if re.search(rf"(?i)\((NYSE\s?American|NYSE\s?MKT|NYSE\s?Amex|AMEX|OTC\w*)\s*:?\s*[\"“]?{s}\b", testo): return True
    return borse.get(sim) == "AMEX" and not re.search(rf"\((?:NYSE|(?i:nasdaq)\w*)\s*:\s*{s}\b", testo)


def eventi():
    v, cal, n_doc = candidati(); d = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False)
    d = pd.read_parquet(D / "barre.parquet"); B = {k: g.set_index("data")[["Open", "Close", "raw", "vraw"]].astype(float) for k, g in d.groupby("chiave")}
    docs = pd.read_csv(D / "risultati_ricerca.csv", dtype=str, keep_default_na=False); borse = dc.elenco_titoli().set_index("simbolo").borsa.to_dict(); R = []
    for r in v.to_dict("records"):
        s = r["simbolo"]; r.update(stato="", chiave="", chiusura_prima=np.nan, mediana=np.nan, entrata="")
        if r["e"] < len(cal): r["entrata"] = str(cal[r["e"]].date())
        if r["sedute_ritardo"] > RITARDO_MAX: r["stato"] = "deposito oltre 5 sedute dal comunicato"
        elif not s: r["stato"] = "senza società nel legame"
        elif r["e"] >= len(cal): r["stato"] = "entrata dopo il 31/12/2024"
        else:
            ch = f"{s}@{r['asof']}"
            x = B.get(ch)
            if x is None or not len(x.loc[cal[max(r["e"] - 20, 0)]:cal[r["e"]]]): ch = f"{s}@{r['accettato'].date()}"; x = B.get(ch)
            u = None if x is None else misura(x, r["e"], cal)
            testo = " ".join(gzip.open(p, "rt").read() for p in (D / "testi").glob(f"{r['acc']}__*.txt.gz"))
            if altra_borsa(s, testo, borse): r["stato"] = "altra borsa"
            elif u is None: r["stato"] = "senza prezzi nelle 20 sedute prima"
            else:
                r["chiave"], (r["chiusura_prima"], r["mediana"]) = ch, u
                if u[0] < MIN_PREZZO: r["stato"] = "prezzo sotto 5"
                elif u[1] < MIN_SCAMBI: r["stato"] = "scambi sotto 10 milioni"
                elif cal[r["e"]] not in x.index: r["stato"] = "senza barra di entrata"
                else: r["stato"] = "ok"
        R.append(r)
    out = pd.DataFrame(R)
    col = ["nome", "cik", "simbolo", "legame", "data_comunicato", "accettato", "entrata", "riacquisto", "come", "sedute_ritardo", "chiusura_prima", "mediana", "stato", "acc", "chiave", "e"]
    out[col].to_csv(QUI / "eventi.csv", index=False)
    print("documenti validi", n_doc, "emissioni", len(out)); print(out.stato.value_counts().to_string())


if __name__ == "__main__": {"prezzi": prezzi, "eventi": eventi}[sys.argv[1]]()
