"""Passo 4: le offerte, la serie di prezzi (legame.py), le barre Alpaca, l'universo. Nessun rendimento qui (il controllo di V3 si calcola in prova.py)."""
import gzip, re, time
import numpy as np
import pandas as pd
import requests
from stock.ricerca.legame import legame
from stock.ricerca.prova_212.comune import DATI, INDICE, fondi
from stock.ricerca.prova_212.documenti import testo
from stock.ricerca.prova_212.leggi import DATA

FINE = pd.Timestamp("2024-12-31")
PREFERITE = {(897802, 2016), (897802, 2022)}


def offerte():
    t = pd.read_csv(DATI / "letti.csv", parse_dates=["dep", "E"])
    g = t[t.copertina & t.E.notna()].sort_values(["cik", "dep"]).copy()
    g["gr"] = (g.cik.ne(g.cik.shift()) | ((g.E - g.E.shift()).dt.days.abs() > 60)).cumsum()
    o = g.groupby("gr").agg(cik=("cik", "first"), nome=("nome", "first"), E=("E", "max"), prima=("dep", "min"), docs=("id", list)).reset_index(drop=True)
    o.loc[(o.cik.isin(t.cik[t.nome.str.startswith("GABELLI GLOBAL")])) & (o.E == "2022-06-23"), "E"] = pd.Timestamp("2022-06-29")
    motivo = pd.Series("", index=o.index)
    motivo[[(c, e.year) in PREFERITE or (n.startswith("GDL") and e.year == 2018) for c, e, n in zip(o.cik, o.E, o.nome)]] = "diritti su privilegiate"
    d = pd.read_csv(INDICE, sep="\t", header=None, names=["m", "nome", "cik", "data", "file"], quoting=3, parse_dates=["data"])
    d = d[d.m.isin(["N-CSR", "N-CSRS"]) & (d.data <= FINE)]
    for i, x in o.iterrows():
        if not d[(d.cik == x.cik) & d.data.between(x.E - pd.Timedelta(548, "D"), x.E + pd.Timedelta(365, "D"))].shape[0] and not motivo[i]:
            motivo[i] = "non piu' fondo (nessun N-CSR)"
    a = pd.read_csv(DATI / "annunci_letti.csv", parse_dates=["data", "E"])
    a = a[a["cop"] & ~a["shelf"]]
    o["annuncio"] = [min([x.prima] + list(a.data[(a.cik == x.cik) & a.data.between(x.E - pd.Timedelta(180, "D"), x.E)])) for x in o.itertuples()]
    o["motivo"] = motivo
    return o


def barre(sim, asof, agg):
    f = DATI / "barre" / f"{sim}_{asof}_{agg}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    f.parent.mkdir(parents=True, exist_ok=True)
    righe, pagina = [], None
    while True:
        par = {"symbols": sim, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": agg, "feed": "sip", "asof": asof}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(3); continue
        if r.status_code == 400:
            break
        r.raise_for_status()
        j = r.json(); righe += (j.get("bars") or {}).get(sim, []); pagina = j.get("next_page_token")
        if not pagina:
            break
    d = pd.DataFrame(righe, columns=["t", "o", "h", "l", "c", "v"])
    d.index = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    d = d[["c", "v"]]; d.index.name = "g"
    d = d[(d.v > 0) & (d.index <= FINE)]
    d.to_parquet(f)
    return d


def serie(cik, E, L):
    """(sim, asof, tipo) delle serie del legame per questa societa' alla data E."""
    x = L[L.cik == cik]
    if x.empty:
        return []
    dist = np.maximum((x.da - E).dt.days, (E - x.a).dt.days).clip(lower=0)
    x = x[dist == dist.min()] if dist.min() <= 540 else x.iloc[:0]
    return sorted({(r.sim, str(E.date()) if r.tipo == "simbolo" else "2024-12-31", r.tipo) for r in x.itertuples()})


def ultimo_prezzo(docs, cik):
    """Coppie (giorno, prezzo) scritte nei prospetti come ultimo prezzo di borsa."""
    R = []
    for i in docs:
        s = re.sub(r"\s+", " ", testo(cik, i))[:30000]
        for m in re.finditer(r"(?i)(last reported (sales?|market) price|last sales? price|closing (sales? |market )?price)", s):
            z = s[max(0, m.start() - 200): m.end() + 300]
            dd = list(re.finditer(DATA, z)); pp = list(re.finditer(r"\$\s?(\d+\.\d{2})", s[m.end(): m.end() + 300]))
            R += [(pd.Timestamp(d.group(1).replace(",", "")), float(p.group(1))) for d in dd for p in pp]   # tutte le coppie: basta che una combaci
    return R


def tabella():
    o = offerte(); L = legame(); L = L[L.da <= FINE]
    spy = barre("SPY", "2024-12-31", "all"); giorni = spy.index
    R = []
    for x in o.itertuples():
        r = dict(cik=x.cik, nome=x.nome.split("  (")[0], E=x.E, annuncio=x.annuncio, motivo=x.motivo, sim="", asof="", tipo="", prezzo=np.nan, scambio=np.nan, controllo="", entrata=pd.NaT)
        R.append(r)
        if r["motivo"]:
            continue
        S = serie(x.cik, x.E, L)
        if not S:
            r["motivo"] = "senza legame"; continue
        cand = []
        for sim, asof, tipo in S:
            raw = barre(sim, asof, "raw")
            w = raw[(raw.index >= x.annuncio - pd.Timedelta(100, "D")) & (raw.index < x.annuncio)]
            cand.append((float((w.c * w.v).median()) if len(w) else 0.0, sim, asof, tipo))
        _, r["sim"], r["asof"], r["tipo"] = max(cand)
        raw, tot = barre(r["sim"], r["asof"], "raw"), barre(r["sim"], r["asof"], "all")
        if raw.empty or tot.empty:
            r["motivo"] = "senza prezzi"; continue
        err = [abs(raw.c[g] / p - 1) for g, p in ultimo_prezzo(x.docs, x.cik) if g in raw.index and p > 0]
        r["controllo"] = "" if not err else ("ok" if min(err) <= 0.03 else f"diverso {min(err):.2f}")
        if r["controllo"].startswith("diverso"):
            r["motivo"] = "prezzo diverso dal prospetto"; continue
        prima = giorni[giorni < x.annuncio]
        storia = prima[prima >= raw.index[0]][-60:]
        if len(storia) < 20 or storia[-1] < x.annuncio - pd.Timedelta(10, "D"):
            r["motivo"] = "meno di 20 sedute di storia"; continue
        noti = raw.c[raw.index <= storia[-1]]
        r["prezzo"] = float(noti.iloc[-1]); r["scambio"] = float((raw.c * raw.v).reindex(storia).fillna(0).median())
        if r["prezzo"] < 3 or r["scambio"] < 250_000:
            r["motivo"] = "fuori universo (prezzo o scambio)"; continue
        dopo = giorni[giorni > x.E][:5]
        buoni = [g for g in dopo if g in tot.index]
        if not buoni:
            r["motivo"] = "nessun prezzo all'entrata"; continue
        r["entrata"] = buoni[0]
    return pd.DataFrame(R)


if __name__ == "__main__":
    t = tabella(); t.to_csv(DATI.parents[1] / "prova_212" / "eventi.csv", index=False)
    print(len(t), "offerte;", t.motivo.replace("", "UTILI").value_counts().to_dict())
    u = t[t.motivo == ""]; print("utili per anno", u.entrata.dt.year.value_counts().sort_index().to_dict())
    print("controllo prezzo sugli utili", u.controllo.replace("", "non leggibile").value_counts().to_dict(), "legame", u.tipo.value_counts().to_dict())
    print("giorni fra annuncio e E", (t.E - t.annuncio).dt.days.describe().round().to_dict())
