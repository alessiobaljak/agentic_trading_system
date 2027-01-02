"""Conta i casi delle idee 366 e 367 (nessun rendimento: si guardano solo apertura, minimo, massimo e chiusura del giorno PRIMA).
Alpaca in sola lettura, una richiesta ogni 3,5 secondi. Dati fino al 31/12/2024."""
import re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati"); T = D / "p366" / "tmp"
URL = "https://data.alpaca.markets/v2/stocks/bars"; ULT = [0.0]; NREQ = [0]
FONDO = re.compile(r"\b(?:ETF|ETFs|ETN|ETNs|ETP|Fund|Funds|Index|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Trust Units|Notes due|Warrants?|Rights?|Units?|Preferred|Depositary Shares each|VelocityShares|GraniteShares|Bull|Bear|Daily|Ultra|UltraShort|UltraPro|2X|3X)\b", re.I)


def chiedi(par):
    for k in range(20):
        time.sleep(max(0, 3.5 - (time.time() - ULT[0]))); ULT[0] = time.time(); NREQ[0] += 1
        try:
            r = requests.get(URL, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 + 5 * k); continue
        raise ValueError(f"{r.status_code} {r.text[:150]}")
    raise RuntimeError("troppi tentativi")


def scarica(S, da, a, tf="1Day"):
    righe = []
    for i in range(0, len(S), 100):
        tok = None
        while True:
            p = dict(symbols=",".join(S[i:i + 100]), timeframe=tf, start=da, end=a, limit=10000, adjustment="split", feed="sip")
            if tok:
                p["page_token"] = tok
            j = chiedi(p)
            for s, L in (j.get("bars") or {}).items():
                righe += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in L]
            tok = j.get("next_page_token")
            if not tok:
                break
    return pd.DataFrame(righe, columns=["sim", "t", "o", "h", "l", "c", "v"])


def casa():
    p = pd.read_parquet(D / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.data <= "2024-12-31")].sort_values(["col", "data"])
    N = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    nome = p.simbolo.map(N).fillna("")
    fondo = nome.str.contains(FONDO)
    prova = p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((p.simbolo == "IBO") & (p.data < "2019-01-01"))
    return p[~fondo & ~prova].reset_index(drop=True)


def giornaliere(nome, S, anno):
    f = T / f"{nome}_{anno}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    d = scarica(S, f"{anno - 1}-12-01", f"{anno}-12-31"); d["data"] = pd.to_datetime(d.t.str[:10]); d = d.drop(columns="t")
    d.to_parquet(f); return d


def idea366(p, anno):
    g = p.groupby("col")
    p = p.assign(c5=g.c_a.shift(5), d5=g.data.shift(5), med=g.dollari.transform(lambda x: x.rolling(5).median()), dopo=g.data.shift(-1))
    q = p[(p.c_a / p.c5 >= 1.5) & (p.c_r >= 2) & (p.med >= 5e6) & ((p.data - p.d5).dt.days <= 10) & ((p.dopo - p.data).dt.days <= 5)]
    q = q[q.dopo.dt.year == anno]
    print("anno", anno, "| corse da barre di casa:", len(q), "| serie", q.col.nunique())
    d = giornaliere("g366", sorted(q.simbolo.unique()), anno).sort_values(["sim", "data"])
    gg = d.groupby("sim"); d = d.assign(cp=gg.c.shift(1), dp=gg.data.shift(1), c5=gg.c.shift(6))
    k = q[["simbolo", "data", "dopo", "c_r"]].rename(columns={"simbolo": "sim", "data": "prima", "dopo": "data"}).merge(d, on=["sim", "data"])
    k = k[k.dp == k.prima]
    # controllo con Alpaca: la salita del 50% in cinque sedute deve tornare anche con le barre di Alpaca
    k = k[k.c5.isna() | (k.cp / k.c5 >= 1.45)]
    k = k.assign(lim=(k.cp * 0.7), fill=lambda x: x.l <= x.lim)
    f = k[k.fill].drop_duplicates(["sim", "data"])
    print("confermati con Alpaca:", len(k), "| minimo del giorno sotto il 70% della chiusura prima:", len(f))
    # entro le 11:00: barre di 30 minuti 9:30-11:00
    fm = T / f"m366_{anno}.parquet"
    if fm.exists():
        m = pd.read_parquet(fm)
    else:
        R = []
        for r in f.itertuples():
            a = pd.Timestamp(f"{r.data.date()} 09:30", tz="America/New_York"); b = a + pd.Timedelta(minutes=89)
            x = scarica([r.sim], a.isoformat(), b.isoformat(), "30Min")
            R.append((r.sim, r.data, x.l.min() if len(x) else np.nan, x.o.iloc[0] if len(x) else np.nan))
        m = pd.DataFrame(R, columns=["sim", "data", "min11", "ap"]); m.to_parquet(fm)
    z = f.merge(m, on=["sim", "data"]); e = z[z.min11 <= z.lim]
    per = e.groupby("data").size()
    print("riempiti fra 9:30 e 11:00:", len(e), "| giorni diversi:", len(per), "| aperti già sotto il limite:", int((e.ap <= e.lim).sum()), "| giorni con più di 5:", int((per > 5).sum()), "| casi entro i 5 per giorno:", int(per.clip(upper=5).sum()))
    print("per mese:", e.groupby(e.data.dt.month).size().to_dict())
    e.to_csv(T / f"casi366_{anno}.csv", index=False)
    if anno == 2021:
        x = e.sample(min(10, len(e)), random_state=1).sort_values("data")
        for r in x.itertuples():
            print(r.sim, str(r.data.date()), "chiusura prima", round(r.cp, 2), "6 sedute fa", round(r.c5, 2), "apertura", r.ap, "limite", round(r.lim, 2), "minimo 9:30-11", r.min11, "prezzo grezzo prima", round(r.c_r, 2))


def idea367(p, anno):
    g = p.groupby("col")
    p = p.assign(med=g.dollari.transform(lambda x: x.rolling(20).mean()), dopo=g.data.shift(-1))
    q = p[p.med.notna() & ((p.dopo - p.data).dt.days <= 5) & (p.dopo.dt.year == anno)].copy()
    q["posto"] = q.groupby("data").med.rank(ascending=False, method="first")
    q = q[(q.posto > 30) & (q.posto <= 1030) & (q.c_r >= 5)]
    print("anno", anno, "| titoli-giorno nell'universo:", len(q), "| simboli", q.simbolo.nunique())
    d = giornaliere("g367", sorted(q.simbolo.unique()), anno).sort_values(["sim", "data"])
    gg = d.groupby("sim"); d = d.assign(lp=gg.l.shift(1), hp=gg.h.shift(1), cp=gg.c.shift(1), dp=gg.data.shift(1))
    k = q[["simbolo", "data", "dopo", "med"]].rename(columns={"simbolo": "sim", "data": "prima", "dopo": "data"}).merge(d, on=["sim", "data"])
    k = k[(k.dp == k.prima) & (k.v > 0)].drop_duplicates(["sim", "data"])
    giu = k[(k.o < k.lp) & (k.o / k.cp > 0.6)].copy(); giu["vuoto"] = (giu.lp - giu.o) / giu.cp
    scelti = giu.sort_values(["data", "vuoto"], ascending=[True, False]).groupby("data").head(20)
    e = scelti[scelti.h >= scelti.lp]
    per = e.groupby("data").size()
    print("con apertura sotto il minimo di ieri:", len(giu), "| scelti (i 20 col vuoto più grande):", len(scelti), "| poi tornati al minimo di ieri:", len(e), "| giorni", len(per), "| eseguiti mediani al giorno", per.median(), "| vuoto mediano dei scelti", round(float(scelti.vuoto.median()), 4))
    print("tutti (senza il tetto di 20) tornati al minimo:", int((giu.h >= giu.lp).sum()))
    e.to_csv(T / f"casi367_{anno}.csv", index=False)
    if anno == 2019:
        x = e.sample(10, random_state=2).sort_values("data")
        for r in x.itertuples():
            print(r.sim, str(r.data.date()), "min ieri", round(r.lp, 2), "chius. ieri", round(r.cp, 2), "apertura", r.o, "massimo", r.h)


if __name__ == "__main__":
    p = casa()
    for a in (int(x) for x in sys.argv[2:]):
        {"366": idea366, "367": idea367}[sys.argv[1]](p, a)
    print("richieste ad Alpaca:", NREQ[0])
