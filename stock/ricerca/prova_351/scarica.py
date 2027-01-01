"""Prova 351: scarichi. Si interrompono e si riprendono. Uso: python3 -m stock.ricerca.prova_351.scarica giornaliere | controllo | sere

giornaliere: barre giornaliere grezze (senza asof) dei simboli dell'universo e dello SPY.
controllo:  confronto con `barre_tutte`; dove non torna si richiede con asof = giorno in cui il mese è formato.
sere:       per ogni seduta barre di un'ora 16:00-19:59 di tutto l'universo, poi barre al minuto solo di chi si è mosso di almeno il 3% (più lo SPY)."""
import sys
import pandas as pd
from stock.ricerca.prova_351.comune import DATI, D, T, FINE, NY, pagine, salva

BARRE = "/v2/stocks/bars"


def par(simboli, quadro, inizio, fine, asof=None):
    p = {"symbols": ",".join(simboli), "timeframe": quadro, "start": inizio, "end": fine, "limit": 10000, "adjustment": "raw", "feed": "sip"}
    if asof:
        p["asof"] = asof
    return p


def universo():
    u = pd.read_parquet(D / "universo.parquet")
    return u[~u.estera].copy()


def tavola(j):
    return pd.DataFrame([(s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"], x.get("vw", x["c"])) for s, v in j.items() for x in v],
                        columns=["simbolo", "t", "o", "h", "l", "c", "v", "vw"])


def giorni_barra(j):
    d = tavola(j)
    d["data"] = pd.to_datetime(d.t.str[:10])
    return d.drop(columns="t")


def giornaliere():
    (T / "g").mkdir(parents=True, exist_ok=True)
    S = sorted(set(universo().simbolo) | {"SPY"})
    for i in range(0, len(S), 100):
        f = T / "g" / f"{i:05d}.parquet"
        if not f.exists():
            salva(giorni_barra(pagine(BARRE, par(S[i:i + 100], "1Day", "2016-01-01", "2024-12-31"), "bars")), f)
            print(i, flush=True)
    salva(pd.concat([pd.read_parquet(f) for f in sorted((T / "g").glob("*.parquet"))]), D / "giornaliere.parquet")


def mesi_righe(u):
    """Per ogni riga dell'universo, i giorni di barre_tutte dal giorno di formazione alla fine del mese."""
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "c_r", "dollari"])
    b = b[(b.data <= FINE) & (b.dollari > 0) & b["col"].isin(set(u["col"]))]
    b["mese"] = b.data.dt.to_period("M").astype(str)
    x = u[["mese", "col", "simbolo", "formata"]]
    dentro = x.merge(b[["col", "mese", "data", "c_r"]], on=["col", "mese"])
    forma = x.merge(b[["col", "data", "c_r"]], left_on=["col", "formata"], right_on=["col", "data"])
    return pd.concat([dentro, forma[dentro.columns]], ignore_index=True)


def controllo():
    u = universo()
    m = mesi_righe(u)
    g = pd.read_parquet(D / "giornaliere.parquet")

    def male(a):
        return (a.c.isna() | ((a.c / a.c_r - 1).abs() > 0.005))

    a = m.merge(g[["simbolo", "data", "c"]], on=["simbolo", "data"], how="left")
    rotti = a[male(a)][["mese", "simbolo", "formata"]].drop_duplicates()
    print("coppie mese-simbolo che non tornano:", len(rotti), "su", len(u), flush=True)
    (T / "a").mkdir(parents=True, exist_ok=True)
    for (mese, formata), x in rotti.groupby(["mese", "formata"]):
        f = T / "a" / f"{mese}.parquet"
        if f.exists():
            continue
        fine = min(pd.Timestamp(mese + "-01") + pd.offsets.MonthEnd(1), FINE)
        j = pagine(BARRE, par(sorted(x.simbolo), "1Day", str(formata.date()), str(fine.date()), str(formata.date())), "bars")
        salva(giorni_barra(j).assign(mese=mese), f)
    v = [pd.read_parquet(f) for f in (T / "a").glob("*.parquet")]
    n = pd.concat(v) if v else pd.DataFrame(columns=["mese", "simbolo", "data", "o", "h", "l", "c", "v", "vw"])
    rotti["asof"] = rotti.formata.dt.strftime("%Y-%m-%d")
    # righe giornaliere giuste per ogni (mese, simbolo, giorno)
    a = a.merge(rotti[["mese", "simbolo", "asof"]], on=["mese", "simbolo"], how="left").drop(columns="c")
    p = g.copy()
    senza = a[a["asof"].isna()].merge(p, on=["simbolo", "data"], how="left")
    con = a[a["asof"].notna()].merge(n, on=["mese", "simbolo", "data"], how="left")
    t = pd.concat([senza, con], ignore_index=True)
    t["torna"] = ~male(t)
    t["asof"] = t["asof"].fillna("")
    # secondo tentativo per chi ancora non torna: asof = ultimo giorno di barre_tutte (chi ha cambiato simbolo dopo il 2024)
    (T / "a2").mkdir(parents=True, exist_ok=True)
    ancora = t[~t.torna][["mese", "simbolo"]].drop_duplicates()
    for mese, x in ancora.groupby("mese"):
        f = T / "a2" / f"{mese}.parquet"
        if not f.exists():
            fine = min(pd.Timestamp(mese + "-01") + pd.offsets.MonthEnd(1), FINE)
            inizio = pd.Timestamp(mese + "-01") - pd.Timedelta(days=7)
            j = pagine(BARRE, par(sorted(x.simbolo), "1Day", str(max(inizio, pd.Timestamp("2016-01-01")).date()), str(fine.date()), "2024-12-31"), "bars")
            salva(giorni_barra(j).assign(mese=mese), f)
    v = [pd.read_parquet(f) for f in (T / "a2").glob("*.parquet")]
    if v:
        n2 = t.loc[~t.torna, ["mese", "col", "simbolo", "data", "c_r"]].merge(pd.concat(v), on=["mese", "simbolo", "data"], how="left")
        n2["torna"] = ~male(n2)
        n2["asof"] = "2024-12-31"
        buoni = set(map(tuple, n2[n2.torna][["mese", "simbolo"]].drop_duplicates().to_numpy()))
        chiave = pd.Series(list(zip(t.mese, t.simbolo)), index=t.index).isin(buoni)
        t = pd.concat([t[~chiave], n2[pd.Series(list(zip(n2.mese, n2.simbolo)), index=n2.index).isin(buoni)]], ignore_index=True)
    salva(t[["mese", "col", "simbolo", "data", "c_r", "asof", "o", "h", "l", "c", "torna"]], D / "giorni.parquet")
    print("righe", len(t), "tornano", round(float(t.torna.mean()), 5), "con asof", int((t["asof"] != "").sum()))


def sere():
    u = universo()
    t = pd.read_parquet(D / "giorni.parquet")
    t = t[t.torna]
    facili = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    facili = set(facili[facili.facile_prestito.astype(str) == "True"].simbolo)
    cal = pd.read_parquet(D / "giornaliere.parquet")
    cal = sorted(cal[cal.simbolo == "SPY"].data)
    (T / "o").mkdir(parents=True, exist_ok=True)
    (D / "minuti").mkdir(exist_ok=True)
    mesi = sorted(u.mese.unique())
    for mese in mesi:
        f = D / "minuti" / f"{mese}.parquet"
        if f.exists():
            continue
        um = u[u.mese == mese]
        corti = set(um[um.a & um.simbolo.isin(facili)].simbolo)
        tutte = []
        giorni = [d for d in cal if str(d)[:7] == mese]
        # i pochi simboli con asof: barre di un'ora di tutto il mese con una richiesta sola
        mese_ore = {}
        for asof, x in t[(t.mese == mese) & (t["asof"] != "") & t.data.isin(giorni)].groupby("asof"):
            j = pagine(BARRE, par(sorted(set(x.simbolo)), "1Hour", pd.Timestamp(f"{giorni[0]:%Y-%m-%d} 16:00", tz=NY).isoformat(),
                                  pd.Timestamp(f"{giorni[-1]:%Y-%m-%d} 19:59", tz=NY).isoformat(), asof), "bars")
            d = tavola(j)
            ny = pd.to_datetime(d.t, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
            d = d[(ny.dt.hour >= 16) & (ny.dt.hour <= 19)].assign(data=ny.dt.normalize())
            mese_ore[asof] = {k: v.to_dict("records") for k, v in d.groupby(["data", "simbolo"])}
        for g in giorni:
            fg = T / "o" / f"{g:%Y%m%d}.parquet"
            if fg.exists():
                tutte.append(pd.read_parquet(fg))
                continue
            x = t[(t.data == g) & (t.mese == mese)]
            chiusura = dict(zip(x.simbolo, x.c_r))
            gruppi = x.groupby("asof").simbolo.apply(sorted)
            ini = pd.Timestamp(f"{g:%Y-%m-%d} 16:00", tz=NY).isoformat()
            ini5 = pd.Timestamp(f"{g:%Y-%m-%d} 16:05", tz=NY).isoformat()
            fin = pd.Timestamp(f"{g:%Y-%m-%d} 19:59", tz=NY).isoformat()
            pezzi, spy_preso = [], False
            for asof, simboli in gruppi.items():
                if asof:
                    ore = {s: mese_ore[asof][(g, s)] for s in simboli if (g, s) in mese_ore.get(asof, {})}
                else:
                    ore = pagine(BARRE, par(simboli, "1Hour", ini, fin), "bars")
                cand = sorted(s for s, v in ore.items() if s in chiusura and (min(y["l"] for y in v) <= chiusura[s] * 0.9701
                              or (s in corti and max(y["h"] for y in v) >= chiusura[s] * 1.0299)))
                if not asof:
                    cand, spy_preso = cand + ["SPY"], True
                if cand:
                    pezzi.append(tavola(pagine(BARRE, par(cand, "1Min", ini5, fin, asof or None), "bars")))
            if not spy_preso:
                pezzi.append(tavola(pagine(BARRE, par(["SPY"], "1Min", ini5, fin), "bars")))
            p = pd.concat(pezzi, ignore_index=True).drop_duplicates(["simbolo", "t"])
            p["t"] = pd.to_datetime(p.t, utc=True).dt.tz_convert(NY).dt.tz_localize(None)
            p["giorno"] = g
            salva(p, fg)
            tutte.append(p)
        salva(pd.concat(tutte, ignore_index=True), f)
        for g in [d for d in cal if str(d)[:7] == mese]:
            (T / "o" / f"{g:%Y%m%d}.parquet").unlink(missing_ok=True)
        print(mese, sum(len(p) for p in tutte), flush=True)


if __name__ == "__main__":
    {"giornaliere": giornaliere, "controllo": controllo, "sere": sere}[sys.argv[1]]()
