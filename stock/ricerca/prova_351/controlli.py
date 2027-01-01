"""Prova 351: controlli dei dati PRIMA di ogni rendimento. Uso: python3 -m stock.ricerca.prova_351.controlli scambi | filtro

scambi: 20 esecuzioni di A (seme 351) ricontrollate sugli scambi singoli (AMBIGUITA 25).
filtro: 12 sere con lo scarico al minuto di tutto l'universo: il filtro sulle barre di un'ora perde qualche segnale? (AMBIGUITA 24)."""
import sys
import numpy as np
import pandas as pd
from stock.ricerca.prova_351.comune import D, PROVA, NY, alpaca, pagine, salva
from stock.ricerca.prova_351.scarica import BARRE, par, tavola, universo

RITARDATI = set("ZULP479BWCNR")


def ora_ny(g, t):
    return pd.Timestamp(f"{g:%Y-%m-%d} {t}", tz=NY).isoformat()


def asof_di():
    g = pd.read_parquet(D / "giorni.parquet", columns=["simbolo", "data", "asof", "torna"])
    g = g[g.torna & (g["asof"] != "")]
    return {(s, d): a for s, d, a in zip(g.simbolo, g.data, g["asof"])}


def scambi():
    s = pd.read_parquet(D / "segnali.parquet")
    e = s[s.a & (s.lato == 1) & (s.stato == "ordine") & (s.sotto >= 3 * 4000)].reset_index(drop=True)
    scelti = e.iloc[sorted(np.random.default_rng(351).choice(len(e), 20, replace=False))]
    asof = asof_di()
    righe = []
    for r in scelti.itertuples():
        inizio = r.t + pd.Timedelta(16, "min")
        p = {"symbols": r.simbolo, "start": ora_ny(r.giorno, inizio.strftime("%H:%M")), "end": ora_ny(r.giorno, "19:59:59"), "limit": 10000, "feed": "sip"}
        if (r.simbolo, r.giorno) in asof:
            p["asof"] = asof[(r.simbolo, r.giorno)]
        x = pagine("/v2/stocks/trades", p, "trades").get(r.simbolo, [])
        sotto = [y for y in x if y["p"] <= r.limite - 0.01 + 1e-9]
        buoni = [y for y in sotto if not (set(y.get("c") or []) & RITARDATI)]
        ordine = int(4000 // r.limite) * r.limite
        dollari = sum(y["p"] * y["s"] for y in buoni)
        cond = {}
        for y in sotto:
            k = "".join(c.strip() for c in (y.get("c") or []))
            cond[k] = cond.get(k, 0) + 1
        righe.append({"giorno": r.giorno.date(), "simbolo": r.simbolo, "limite": r.limite, "ordine": round(ordine), "dollari_barre": round(r.sotto),
                      "dollari_scambi_buoni": round(dollari), "scambi_sotto": len(sotto), "buoni": len(buoni),
                      "minimo_buono": min((y["p"] for y in buoni), default=np.nan), "passa": dollari >= 3 * ordine, "condizioni": str(cond)})
    d = pd.DataFrame(righe)
    d.to_csv(PROVA / "controllo_scambi.csv", index=False)
    print("esecuzioni possibili", len(e), "controllate", len(d), "confermate", int(d.passa.sum()))
    print(d[["giorno", "simbolo", "limite", "dollari_barre", "dollari_scambi_buoni", "passa"]].to_string(index=False))


def filtro():
    from stock.ricerca.prova_351.segnali import carica_universo
    s = pd.read_parquet(D / "segnali.parquet")
    u = carica_universo()
    g = pd.read_parquet(D / "giorni.parquet")
    g = g[g.torna]
    giorni = pd.Series(sorted(g.data.unique()))
    giorni = giorni[giorni >= "2016-04-01"]
    spy = pd.read_parquet(D / "giornaliere.parquet")
    spy = spy[spy.simbolo == "SPY"].set_index("data").c
    facili = None
    persi, trovati = [], 0
    for giorno in sorted(giorni.sample(12, random_state=351)):
        mese = str(giorno)[:7]
        x = g[(g.data == giorno) & (g.mese == mese) & (g["asof"] == "")]
        adv = dict(zip(u[u.mese == mese].simbolo, u[u.mese == mese].adv))
        ch = dict(zip(x.simbolo, x.c_r))
        f = D / "tmp" / "r" / f"intero_{giorno:%Y%m%d}.parquet"
        if not f.exists():
            p = tavola(pagine(BARRE, par(sorted(ch) + ["SPY"], "1Min", ora_ny(giorno, "16:05"), ora_ny(giorno, "19:59")), "bars"))
            salva(p, f)
        p = pd.read_parquet(f)
        sp = p[p.simbolo == "SPY"].set_index("t").c.sort_index()
        for sim, y in p[p.simbolo != "SPY"].groupby("simbolo"):
            y = y.sort_values("t")
            k = np.searchsorted(sp.index.to_numpy(), y.t.to_numpy(), side="right") - 1
            m = np.where(k >= 0, sp.to_numpy()[np.maximum(k, 0)] / spy.loc[giorno] - 1, 0.0)
            mossa = y.c.to_numpy() / ch[sim] - 1
            cum = np.cumsum(y.v.to_numpy() * y.vw.to_numpy())
            ok = (mossa <= -0.03 + 1e-12) & (mossa - m <= -0.03 + 1e-12) & (cum >= 100_000) & (cum <= 0.05 * adv[sim])
            if ok.any():
                trovati += 1
                if not ((s.giorno == giorno) & (s.simbolo == sim) & (s.lato == 1)).any():
                    persi.append((str(giorno)[:10], sim))
    print("sere 12: segnali d'acquisto con lo scarico intero", trovati, "persi dal filtro", len(persi), persi[:10])


if __name__ == "__main__":
    {"scambi": scambi, "filtro": filtro}[sys.argv[1]]()
