"""Prova 225: dalle date lette agli eventi (società, data nota nel tempo) e ai prezzi. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_225.eventi ore|prezzi"""
import re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

from stock.ricerca.legame import legame
from stock.ricerca.rettifiche import correggi

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p225"
B = D / "barre"
NY = "America/New_York"
FINE = pd.Timestamp("2024-12-31")
FESTE_2025 = ["2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25"]


def spy():
    s = pd.read_csv(QUI.parent / "dati" / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-12-01") & (s.index <= FINE)]


def calendario():
    """Sedute 2016-2024 (dai giorni dello SPY) più il calendario 2025 e inizio 2026, senza prezzi, solo per contare le sedute fino alla data."""
    a = spy().index; a = a[a >= "2016-01-01"]
    b = pd.bdate_range("2025-01-01", "2026-06-30").difference(pd.DatetimeIndex(FESTE_2025))
    return a.append(b)


def ore():
    """Ora di accettazione (ora di New York) di ogni deposito con una data."""
    from stock.ricerca.prova_225.scarica import get
    d = pd.read_csv(D / "date_lette.csv")
    p = pd.read_parquet(QUI.parent / "dati" / "p184" / "depositi.parquet", columns=["acc", "utc"]).drop_duplicates("acc")
    p = p[p.acc.isin(set(d.acc))]
    ora = {a: u.tz_localize("UTC").tz_convert(NY).tz_localize(None) for a, u in zip(p.acc, p.utc)}
    manca = d[~d.acc.isin(ora)].drop_duplicates("acc"); print("depositi con data", d.acc.nunique(), "ora già in casa", len(ora), "da chiedere", len(manca), flush=True)
    controllo = list(d[d.acc.isin(ora)].drop_duplicates("acc").sample(5, random_state=1).itertuples())

    def pagina(cik, acc):
        r = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}-index.htm")
        m = re.search(r"Accepted</div>\s*<div[^>]*>([\d\-: ]{19})<", r.text) if r is not None else None
        return pd.Timestamp(m[1]) if m else None
    for x in controllo: print("controllo ora", x.acc, "in casa", ora[x.acc], "pagina SEC", pagina(x.cik, x.acc))
    for x in manca.itertuples():
        t = pagina(x.cik, x.acc)
        ora[x.acc] = t if t is not None else pd.Timestamp(x.deposito) + pd.Timedelta(hours=17.5)
    pd.DataFrame({"acc": list(ora), "ora": list(ora.values())}).to_csv(D / "ore.csv", index=False)


def eventi():
    """Un evento = una società e una data PDUFA; la storia è [(ora nota, data)]."""
    d = pd.read_csv(D / "date_lette.csv", parse_dates=["data"]).merge(pd.read_csv(D / "ore.csv", parse_dates=["ora"]), on="acc")
    d = d.sort_values(["cik", "ora", "data"]); E = []
    for cik, x in d.groupby("cik"):
        aperti = []
        for r in x.itertuples():
            vicino = [e for e in aperti if abs((e["storia"][-1][1] - r.data).days) <= 5]
            if not vicino and r.estesa:
                vicino = [e for e in aperti if 60 <= (r.data - e["storia"][-1][1]).days <= 120 and e["storia"][-1][1] > r.ora.normalize()][:1]
            if vicino:
                e = vicino[0]
                if e["storia"][-1][1] != r.data: e["storia"].append((r.ora, r.data))
            else: aperti.append(dict(cik=int(cik), nome=r.nome, storia=[(r.ora, r.data)], acc=r.acc))
        E += aperti
    return E


def una(sim, asof, tipo):
    """Barre giornaliere di Alpaca 2016-2024, solo lette; senza volume zero."""
    f = B / f"{sim}_{asof or 'oggi'}_{tipo}.csv.gz"
    casa = QUI.parent / "dati" / f"alpaca_{sim}_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz"            # le stesse barre senza «asof», già scaricate con barre_alpaca()
    if asof is None and casa.exists():
        d = pd.read_csv(casa, usecols=["ora", "Open", "Close", "Volume"]).rename(columns={"Open": "o", "Close": "c", "Volume": "v"})
        d["g"] = pd.to_datetime(d.ora.str[:10])
        d = d[["g", "o", "c", "v"]]
    elif f.exists(): d = pd.read_csv(f, parse_dates=["g"])
    else:
        righe, pagina = [], None
        while True:
            par = {"symbols": sim, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": tipo, "feed": "sip"}
            if asof: par["asof"] = asof
            if pagina: par["page_token"] = pagina
            time.sleep(.35)
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
            if r.status_code == 429: time.sleep(20); continue
            if r.status_code in (400, 404, 422): break
            r.raise_for_status(); j = r.json(); righe += (j.get("bars") or {}).get(sim, []); pagina = j.get("next_page_token")
            if not pagina: break
        d = pd.DataFrame(righe, columns=["t", "o", "c", "v"])
        d["g"] = pd.to_datetime(d.t.astype(str).str[:10])
        d = d[["g", "o", "c", "v"]]
        d.to_csv(f, index=False)
    assert not len(d) or d.g.max() <= FINE
    return d[d.v > 0].drop_duplicates("g").set_index("g")


def serie(sim, asof):
    """Tavola: o, c corrette; ro, rc grezze; v."""
    a, r = una(sim, asof, "all"), una(sim, asof, "raw")
    g = a.index.intersection(r.index)
    if not len(g): return None
    x = pd.DataFrame({"o": a.o[g], "c": a.c[g], "ro": r.o[g], "rc": r.c[g], "v": r.v[g]}).astype(float)
    C, O = correggi(x[["c"]].rename(columns={"c": sim}), x[["o"]].rename(columns={"o": sim}))
    x["c"], x["o"] = C[sim], O[sim]
    return x


def candidati(E):
    """Per ogni evento: i simboli del legame validi fra l'annuncio e la data; si sceglie quello con più scambi."""
    L = legame(); L = L[L.sim.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")]
    per = {c: x for c, x in L.groupby("cik")}; cal = calendario()
    for e in E:
        x = per.get(e["cik"]); e["sim"] = e["asof"] = None; e["senza"] = "nel legame manca la società"
        if x is None: continue
        t0, data = e["storia"][0][0], e["storia"][-1][1]
        i = cal.searchsorted(data); ingresso = min(max(cal[max(i - 30, 0)], t0.normalize()), FINE)
        y = x[(x.da <= ingresso) & (x.a >= ingresso)]
        if not len(y): e["senza"] = "legame non valido in quei giorni"; continue
        meglio = None
        for r in y.itertuples():
            quando = str(ingresso.date())
            for asof in ([quando, None] if r.tipo == "simbolo" else [None, quando]):
                s = serie(r.sim, asof)
                if s is None: continue
                prima = s[s.index < ingresso].tail(20)
                if len(prima) == 20 and (ingresso - prima.index[-1]).days <= 10:
                    peso = float((prima.rc * prima.v).median())
                    if meglio is None or peso > meglio[0]: meglio = (peso, r.sim, asof)
                    break
        if meglio: e["sim"], e["asof"], e["senza"] = meglio[1], meglio[2], ""
        else: e["senza"] = "nessuna serie di prezzi con 20 sedute prima dell'entrata"
    return E


def prezzi():
    B.mkdir(exist_ok=True)
    E = candidati(eventi())
    d = pd.DataFrame([dict(cik=e["cik"], nome=e["nome"], data=e["storia"][-1][1].date(), sim=e["sim"], asof=e["asof"], senza=e["senza"]) for e in E])
    d.to_csv(QUI / "eventi.csv", index=False)
    print("eventi", len(d), "società", d.cik.nunique(), "con serie", int((d.senza == "").sum()))
    print(d.senza.value_counts().to_dict())


if __name__ == "__main__": {"ore": ore, "prezzi": prezzi}[sys.argv[1]]()
