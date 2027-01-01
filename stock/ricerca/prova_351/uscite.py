"""Prova 351: aste d'apertura della seduta dopo, operazioni societarie, e l'universo intero nelle sere delle operazioni per il rimescolato.
Uso: python3 -m stock.ricerca.prova_351.uscite aste | societarie | pozzo"""
import sys
import numpy as np
import pandas as pd
from stock.ricerca.prova_351.comune import D, T, NY, alpaca, pagine, salva
from stock.ricerca.prova_351.scarica import BARRE, par, tavola
from stock.ricerca.prova_351.controlli import asof_di, ora_ny
from stock.ricerca.prova_351 import depositi


def calendario():
    g = pd.read_parquet(D / "giornaliere.parquet")
    return pd.DatetimeIndex(sorted(g[g.simbolo == "SPY"].data))


def prezzo_apertura(righe):
    for a in righe:
        o = a.get("o") or []
        for cond in ("Q", "O"):
            for x in o:
                if x.get("c") == cond and x.get("p"):
                    return float(x["p"])
    return None


def chiedi_aste(simboli, giorno, asof=None):
    p = {"symbols": ",".join(simboli), "start": f"{giorno:%Y-%m-%d}", "end": f"{giorno:%Y-%m-%d}", "feed": "sip", "limit": 10000}
    if asof:
        p["asof"] = asof
    j = pagine("/v2/stocks/auctions", p, "auctions")
    return {s: prezzo_apertura(v) for s, v in j.items()}


def uscite_di(coppie, cartella):
    """coppie = tabella (giorno d'entrata, simbolo). Rende (giorno, simbolo, uscita, prezzo, fonte)."""
    cal = calendario()
    asof = asof_di()
    g = pd.read_parquet(D / "giornaliere.parquet").set_index(["simbolo", "data"]).o
    cartella.mkdir(parents=True, exist_ok=True)
    tutte = []
    for giorno, x in coppie.groupby("giorno"):
        f = cartella / f"{giorno:%Y%m%d}.parquet"
        if f.exists():
            v = pd.read_parquet(f)
            if set(x.simbolo) <= set(v.simbolo):
                tutte.append(v)
                continue
        i = cal.searchsorted(giorno, side="right")
        resta, righe = sorted(set(x.simbolo)), []
        for passo in range(0, 8):                                     # la prima asta disponibile
            if not resta or i + passo >= len(cal):
                break
            uscita = cal[i + passo]
            gruppi = {}
            for s in resta:
                gruppi.setdefault(asof.get((s, giorno), ""), []).append(s)
            trovate = {}
            for a, sim in gruppi.items():
                trovate.update(chiedi_aste(sim, uscita, a or None))
            for s in list(resta):
                if trovate.get(s):
                    righe.append((giorno, s, uscita, trovate[s], "asta"))
                    resta.remove(s)
                elif passo == 0 and (s, uscita) in g.index and g.loc[(s, uscita)] > 0:
                    righe.append((giorno, s, uscita, float(g.loc[(s, uscita)]), "barra"))
                    resta.remove(s)
        righe += [(giorno, s, pd.NaT, np.nan, "nessuna") for s in resta]
        v = pd.DataFrame(righe, columns=["giorno", "simbolo", "uscita", "prezzo", "fonte"])
        salva(v, f)
        tutte.append(v)
    return pd.concat(tutte, ignore_index=True)


def aste():
    s = pd.read_parquet(D / "segnali.parquet")
    s = s[(s.stato == "ordine") & (s.sotto >= 1000)]
    v = uscite_di(s[["giorno", "simbolo"]].drop_duplicates(), T / "u")
    salva(v, D / "aste.parquet")
    print("uscite", len(v), v.fonte.value_counts().to_dict())


def societarie():
    from stock.ricerca.prova_351.segnali import carica_universo
    S = sorted(set(carica_universo().simbolo))
    tipi = "cash_dividend,forward_split,reverse_split,stock_dividend,spin_off,unit_split"
    (T / "c").mkdir(parents=True, exist_ok=True)
    for i in range(0, len(S), 100):
        f = T / "c" / f"{i:05d}.parquet"
        if f.exists():
            continue
        righe, pag = [], None
        while True:
            p = {"symbols": ",".join(S[i:i + 100]), "types": tipi, "start": "2016-01-01", "end": "2024-12-31", "limit": 1000}
            j = alpaca("/v1/corporate-actions", dict(p, page_token=pag) if pag else p)
            for tipo, v in (j.get("corporate_actions") or {}).items():
                for x in v:
                    righe.append((tipo, x.get("symbol") or x.get("source_symbol") or x.get("old_symbol"), x.get("ex_date") or x.get("process_date"),
                                  x.get("rate"), x.get("old_rate"), x.get("new_rate"), x.get("source_rate"), x.get("new_symbol")))
            pag = j.get("next_page_token")
            if not pag:
                break
        salva(pd.DataFrame(righe, columns=["tipo", "simbolo", "ex", "rate", "old_rate", "new_rate", "source_rate", "nuovo"]), f)
    d = pd.concat([pd.read_parquet(f) for f in sorted((T / "c").glob("*.parquet"))], ignore_index=True)
    d["ex"] = pd.to_datetime(d.ex)
    salva(d, D / "societarie.parquet")
    print(d.tipo.value_counts().to_dict())


def pozzo():
    """Per ogni operazione eseguita di A (file operazioni_A.csv) tutti i titoli dell'universo di A che quella sera si potevano estrarre."""
    from stock.ricerca.prova_351.segnali import carica_universo
    from stock.ricerca.prova_351.comune import PROVA
    ops = pd.read_csv(PROVA / "operazioni_A.csv", parse_dates=["giorno", "t"])
    u = carica_universo()
    u = u[u.a]
    g = pd.read_parquet(D / "giorni.parquet")
    g = g[g.torna]
    dep = depositi.leggi(set(u.cik.astype(int)))
    (T / "p").mkdir(parents=True, exist_ok=True)
    tutte = []
    for giorno, x in ops.groupby("giorno"):
        f = T / "p" / f"{giorno:%Y%m%d}.parquet"
        if f.exists():
            tutte.append(pd.read_parquet(f))
            continue
        mese = f"{giorno:%Y-%m}"
        um = u[u.mese == mese]
        gg = g[(g.data == giorno) & (g.mese == mese)]
        gg = gg[gg.simbolo.isin(set(um.simbolo))]
        senza = []
        da = np.datetime64(giorno) + np.timedelta64(570, "m")
        cik = dict(zip(um.simbolo, um.cik.astype(int)))
        for s in gg.simbolo:
            ny, forme, voci = dep.get(cik[s], (np.array([], "datetime64[ns]"), [], []))
            i0 = np.searchsorted(ny, da, side="right")
            i1 = np.searchsorted(ny, da + np.timedelta64(1440, "m"), side="right")
            if not any(forme[j] == "8-K" and "2.02" in voci[j] for j in range(i0, i1)):
                senza.append(s)
        fin = ora_ny(giorno, x.t.max().strftime("%H:%M"))
        pezzi = []
        for a, y in gg[gg.simbolo.isin(senza)].groupby("asof"):
            pezzi.append(tavola(pagine(BARRE, par(sorted(y.simbolo), "1Min", ora_ny(giorno, "16:05"), fin, a or None), "bars")))
        p = pd.concat(pezzi, ignore_index=True)
        p["t"] = pd.to_datetime(p.t, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
        righe = []
        for k, r in enumerate(x.itertuples()):
            z = p[p.t <= r.t].sort_values("t").groupby("simbolo").c.last()
            righe += [(giorno, r.t, k, s, float(c)) for s, c in z.items()]
        v = pd.DataFrame(righe, columns=["giorno", "t", "n", "simbolo", "prezzo_entrata"])
        salva(v, f)
        tutte.append(v)
    v = pd.concat(tutte, ignore_index=True)
    salva(v, D / "pozzo.parquet")
    e = uscite_di(v[["giorno", "simbolo"]].drop_duplicates(), T / "pu")
    salva(e, D / "aste_pozzo.parquet")
    print("operazioni", len(ops), "titoli estraibili per operazione (media)", round(len(v) / len(ops)), e.fonte.value_counts().to_dict())


if __name__ == "__main__":
    {"aste": aste, "societarie": societarie, "pozzo": pozzo}[sys.argv[1]]()
