"""Prova 305: dagli elenchi delle pause agli eventi, con le barre al minuto dei soli titoli-giorno con una pausa. Nessun rendimento. Riprende da dove era (un file per giorno in dati/p305/).
Passi:  python3 -m stock.ricerca.prova_305.eventi <passo>
  giorni   titoli-giorno con pausa, serie e filtro del giorno prima (barre giornaliere grezze di Alpaca con asof del giorno, per i simboli cambiati)
  minuti   barre al minuto dei titoli-giorno ammessi
  scegli   pause al ribasso, entrata, uscita V2 -> eventi.parquet e conta (almeno 300, almeno 15 l'anno)
  caso     20 titoli senza pause per ogni seduta con eventi (seme 305), con le loro barre
  aste     asta di chiusura del giorno e d'apertura della seduta dopo, per eventi e titoli a caso
Serve SCELTA_PAUSE.txt. Il controllo dei dati (controllo.json) lo chiede il motore, prima di ogni rendimento."""
import json, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_305 import comune as K

COL = ["sym", "t", "h", "c", "v", "vw"]


def verifica():
    """Per la preparazione dei dati (nessun rendimento) basta la scelta sulle pause; il controllo dei dati lo chiede il motore."""
    K.scelta()


def righe_pause():
    """Pause utilizzabili: una per (giorno, simbolo, ora), con l'istante della pausa e della ripresa; chi non riprende lo stesso giorno prima della chiusura si conta e si salta."""
    p = K.pause_della_prova()
    p = p.drop_duplicates(["g", "IssueSymbol", "HaltTime"]).rename(columns={"IssueSymbol": "sym", "IssueName": "nome", "Mkt": "mercato"})
    g = p.g.dt.strftime("%Y-%m-%d")
    p["pausa"] = pd.to_datetime(g + " " + p.HaltTime, errors="coerce")
    p["ripresa"] = pd.to_datetime(p.ResumptionDate + " " + p.ResumptionTradeTime, format="mixed", errors="coerce")
    chiusura = p.g + pd.to_timedelta(np.where(g.isin(K.CORTE), 13, 16), unit="h")
    p["senza_ripresa"] = p.ripresa.isna() | (p.ripresa >= chiusura)
    ora = p.pausa - p.g
    # l'ultima barra prima della pausa sta fra 09:45 e 15:30: la pausa non può essere prima delle 09:45
    return p[(ora >= pd.Timedelta("09:45:00")) & (p.pausa < chiusura)]


def minuti_di(giorno, simboli, asof):
    """Barre al minuto grezze, ora di New York, dalle 09:30 alla chiusura (13:00 nelle sedute corte)."""
    fine = "13:00" if f"{giorno:%Y-%m-%d}" in K.CORTE else "16:00"
    R = []
    for i in range(0, len(simboli), 100):
        a, b = (pd.Timestamp(f"{giorno:%Y-%m-%d} {o}", tz="America/New_York").isoformat() for o in ("09:30", fine))
        par = {"symbols": ",".join(simboli[i:i + 100]), "timeframe": "1Min", "start": a, "end": b, "adjustment": "raw"}
        if asof:
            par["asof"] = f"{giorno:%Y-%m-%d}"
        for j in K.alpaca("bars", par):
            for s, L in (j.get("bars") or {}).items():
                R += [(s, x["t"], x["h"], x["c"], x["v"], x["vw"]) for x in L]
    d = pd.DataFrame(R, columns=COL)
    d["t"] = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    d = d[d.t < giorno + pd.Timedelta(hours=int(fine[:2]))]
    return d.astype({"h": "float32", "c": "float32", "v": "float32", "vw": "float32"})


def salva(d, f):
    t = f.with_suffix(".tmp"); d.to_parquet(t, index=False, compression="zstd"); t.replace(f)


def giorni():
    """Ogni titolo-giorno con pausa: la serie (per simbolo e prezzo di chiusura; per i simboli cambiati per prezzo e scambi del giorno) e il filtro del giorno prima."""
    verifica()
    p = righe_pause()
    u = p[~p.senza_ripresa].drop_duplicates(["g", "sym"])[["g", "sym", "nome", "mercato"]]
    conta = {"titoli_giorno_con_pausa": int(len(u)), "righe_senza_ripresa": int(p.senza_ripresa.sum())}
    u = u[[K.ordinaria(s, n, m) for s, n, m in zip(u.sym, u.nome, u.mercato)]]
    conta["ordinarie"] = int(len(u))
    cart = K.C / "gior"; cart.mkdir(exist_ok=True)
    for g, x in u.groupby("g"):
        f = cart / f"{g:%Y-%m-%d}.parquet"
        if f.exists():
            continue
        R = []
        S = sorted(x.sym)
        for i in range(0, len(S), 100):
            par = {"symbols": ",".join(S[i:i + 100]), "timeframe": "1Day", "start": f"{g:%Y-%m-%d}", "end": f"{g:%Y-%m-%d}", "adjustment": "raw", "asof": f"{g:%Y-%m-%d}"}
            for j in K.alpaca("bars", par):
                R += [(s, y["c"], y["v"] * y["vw"]) for s, L in (j.get("bars") or {}).items() for y in L]
        salva(pd.DataFrame(R, columns=["sym", "chiusura", "scambi"]), f)
    B = pd.concat([pd.read_parquet(f).assign(g=pd.Timestamp(f.stem)) for f in sorted(cart.glob("*.parquet"))], ignore_index=True)
    u = u.merge(B, on=["g", "sym"], how="left")
    conta["senza_barra_giornaliera"] = int(u.chiusura.isna().sum())
    u["cent"] = u.chiusura.round(2)
    chiave = lambda g, c: g.to_numpy().astype("datetime64[D]").astype("int64") * 10**9 + np.nan_to_num(c.to_numpy() * 100).round().astype("int64")
    volute = np.unique(chiave(u.g[u.cent.notna()], u.cent[u.cent.notna()]))
    oggi = K.serie(set(u.g), lambda p: np.isin(chiave(p.data, p.c_r), volute)).rename(columns={"data": "g", "data_prima": "data_p"})
    oggi["cent"] = oggi.c_r.round(2)
    m = u.merge(oggi, on=["g", "cent"], how="left")
    m["stesso"] = m.sym == m.simbolo
    vicino = (m.dollari / m.scambi - 1).abs()
    m = m[m.stesso & vicino.notna() | (vicino < 0.03)].assign(v=vicino).sort_values(["stesso", "v"], ascending=[False, True]).drop_duplicates(["g", "sym"])
    conta["con_serie"] = int(len(m))
    m = m[K.adatta(m.rename(columns={"g": "data", "data_p": "data_prima"})).to_numpy()]
    conta["ammessi"] = int(len(m))
    salva(m[["g", "sym", "col", "c_r", "c_r_prima", "med_prima"]], K.C / "giorni_evento.parquet")
    (K.QUI / "conta_giorni.json").write_text(json.dumps(conta, indent=1)); print(conta)


def minuti():
    verifica()
    u = pd.read_parquet(K.C / "giorni_evento.parquet")
    cart = K.C / "min"; cart.mkdir(exist_ok=True)
    for n, (g, x) in enumerate(u.groupby("g")):
        f = cart / f"{g:%Y-%m-%d}.parquet"
        prima = pd.read_parquet(f) if f.exists() else None
        mancano = sorted(set(x.sym) - (set() if prima is None else set(prima.sym)))        # se l'elenco dei titoli del giorno cresce, si scaricano solo i nuovi
        if mancano:
            nuovi = minuti_di(g, mancano, True)
            salva(nuovi if prima is None else pd.concat([prima, nuovi], ignore_index=True), f)
        if n % 100 == 0:
            print(n, f"{g:%Y-%m-%d}", flush=True)


def eventi_del_giorno(x, barre, pause_g):
    """x: titoli ammessi del giorno; barre: minuti del giorno; pause_g: pause del giorno. Rende la lista degli eventi (la prima pausa al ribasso per titolo) e i salti."""
    E, salti = [], {"senza_barre": 0, "senza_due_barre": 0, "senza_ripresa": 0}
    per = {s: b.sort_values("t").reset_index(drop=True) for s, b in barre.groupby("sym")}
    for r in x.itertuples():
        b = per.get(r.sym)
        if b is None:
            salti["senza_barre"] += 1; continue
        for q in pause_g[pause_g.sym == r.sym].sort_values("pausa").itertuples():
            prima = b[b.t <= q.pausa.floor("min")]
            if prima.empty:
                continue
            u = prima.iloc[-1]
            ora = u.t - q.g
            if not pd.Timedelta("09:45:00") <= ora <= pd.Timedelta("15:30:00"):
                continue
            massimo = float(prima[prima.t > u.t - pd.Timedelta(minutes=5)].h.max())
            if not float(u.c) <= 0.92 * massimo:
                continue
            if q.senza_ripresa:
                salti["senza_ripresa"] += 1; break
            dopo = b[b.t >= q.ripresa.floor("min")]
            if len(dopo) < 2 or not dopo.t.iloc[1] < q.ripresa + pd.Timedelta(minutes=15):
                salti["senza_due_barre"] += 1; break
            e = dopo.iloc[1]
            poi = b[b.t >= e.t + pd.Timedelta(minutes=30)]
            E.append(dict(g=q.g, sym=r.sym, col=r.col, t_ultima=u.t, caduta=float(u.c) / massimo - 1, ripresa=q.ripresa, t_entrata=e.t, p_entrata=float(e.c),
                          dollari_barra=float(e.v) * float(e.vw), t_v2=poi.t.iloc[0] if len(poi) else pd.NaT, p_v2=float(poi.c.iloc[0]) if len(poi) else np.nan,
                          p_ultimo=float(b.c.iloc[-1])))
            break                                                     # solo la prima pausa al ribasso del giorno
    return E, salti


def scegli():
    verifica()
    u = pd.read_parquet(K.C / "giorni_evento.parquet")
    p = {g: x for g, x in righe_pause().groupby("g")}
    E, S = [], {}
    for g, x in u.groupby("g"):
        e, s = eventi_del_giorno(x, pd.read_parquet(K.C / "min" / f"{g:%Y-%m-%d}.parquet"), p[g])
        E += e
        S = {k: S.get(k, 0) + v for k, v in s.items()}
    E = pd.DataFrame(E, columns="g sym col t_ultima caduta ripresa t_entrata p_entrata dollari_barra t_v2 p_v2 p_ultimo".split())
    E = E.astype({k: "datetime64[ns]" for k in ("g", "t_ultima", "ripresa", "t_entrata", "t_v2")})
    salva(E, K.C / "eventi.parquet")
    anni = {a: int((E.g.dt.year == a).sum()) for a in range(2019, 2025)}
    out = {"eventi": len(E), "per_anno": anni, "salti": S, "misurabile": bool(len(E) >= 300 and min(anni[a] for a in range(2020, 2025)) >= 15)}
    (K.QUI / "conta_eventi.json").write_text(json.dumps(out, indent=1)); print(out)


def misurabile():
    """Per scaricare il resto: nessun anno del 2020-2024 sotto i 15 eventi. Il criterio intero (300 in tutto, 15 ogni anno) lo chiede il motore."""
    anni = json.loads((K.QUI / "conta_eventi.json").read_text())["per_anno"]
    if min(anni[str(a)] for a in range(2020, 2025)) < 15:
        raise SystemExit("un anno del 2019-2024 ha meno di 15 eventi: la prova è non misurabile, ci si ferma")


def caso():
    """20 titoli senza pause per ogni seduta con eventi; il prezzo di chiusura dei minuti deve tornare con la serie (simboli riusati o cambiati)."""
    verifica(); misurabile()
    E = pd.read_parquet(K.C / "eventi.parquet")
    T = pd.concat([K.pause_della_prova(), K.pause("LUDP"), K.pause("M")], ignore_index=True)
    fermi = {g: set(x.IssueSymbol) for g, x in T.groupby("g")}
    nomi = pd.read_csv(K.D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    for n_, s_ in zip(T.IssueName, T.IssueSymbol):
        nomi.setdefault(s_, n_)
    p = K.serie(set(E.g), K.adatta)
    p = K.SC.attacca_serie(p[["col", "simbolo", "data", "c_r"]])
    mercato = lambda s: "Q" if len(s) == 5 else ""
    p = p[[K.ordinaria(s, nomi.get(s, ""), mercato(s)) and (s in nomi or pd.notna(c)) for s, c in zip(p.simbolo, p.cik)]]
    cart = K.C / "caso"; cart.mkdir(exist_ok=True)
    for n, (g, x) in enumerate(p.groupby("data")):
        f = cart / f"{g:%Y-%m-%d}.parquet"
        if f.exists():
            continue
        x = x[~x.simbolo.isin(fermi.get(g, set()))].drop_duplicates("simbolo").sort_values("col")
        x = x.sample(frac=1, random_state=np.random.default_rng([305, int(f"{g:%Y%m%d}")]))
        buoni, presi, i = [], 0, 0
        while presi < 20 and i < len(x):
            y = x.iloc[i:i + 24]; i += 24
            b = minuti_di(g, sorted(y.simbolo), False)
            ultimo = b.sort_values("t").groupby("sym").c.last()
            for r in y.itertuples():
                if presi < 20 and r.simbolo in ultimo and abs(ultimo[r.simbolo] / r.c_r - 1) < 0.02:
                    buoni.append(b[b.sym == r.simbolo].assign(col=r.col)); presi += 1
        salva(pd.concat(buoni) if buoni else pd.DataFrame(columns=COL + ["col"]), f)
        if n % 100 == 0:
            print(n, f"{g:%Y-%m-%d}", presi, flush=True)


def aste():
    """Asta di chiusura del giorno e asta d'apertura delle sedute dopo (fino a 20 se manca): lo scambio più grande, come scarica_aste.py."""
    verifica(); misurabile()
    from stock.ricerca.scarica_aste import scegli as maggiore
    E = pd.read_parquet(K.C / "eventi.parquet")
    S = K.sedute()
    cart = K.C / "aste"; cart.mkdir(exist_ok=True)
    for n, (g, x) in enumerate(E.groupby("g")):
        f = cart / f"{g:%Y-%m-%d}.parquet"
        if f.exists():
            continue
        caso_g = pd.read_parquet(K.C / "caso" / f"{g:%Y-%m-%d}.parquet", columns=["sym"])
        i = S.get_loc(g)
        fine = S[min(i + 1, len(S) - 1)]
        R = []
        for simboli, asof in ((sorted(x.sym), True), (sorted(set(caso_g.sym)), False)):
            mancano = list(simboli)
            for dopo in (fine, S[min(i + 20, len(S) - 1)]):
                if not mancano:
                    break
                par = {"symbols": ",".join(mancano), "start": f"{g:%Y-%m-%d}", "end": f"{dopo:%Y-%m-%d}T23:59:00Z"}
                if asof:
                    par["asof"] = f"{g:%Y-%m-%d}"
                T = {}
                for j in K.alpaca("auctions", par):
                    for s, L in (j.get("auctions") or {}).items():
                        T.setdefault(s, []).extend(L or [])
                for s, L in T.items():
                    ch = next((maggiore([y for y in (r.get("c") or []) if y["t"][:10] == r["d"]])[0] for r in L if r["d"] == f"{g:%Y-%m-%d}"), None)
                    ap = next(((r["d"], maggiore(r.get("o"))[0]) for r in sorted(L, key=lambda z: z["d"]) if r["d"] > f"{g:%Y-%m-%d}" and maggiore(r.get("o"))[0]), None)
                    if ap or dopo != fine:
                        R.append((s, asof, ch, ap[1] if ap else None, ap[0] if ap else None))
                mancano = [s for s in mancano if s not in {r[0] for r in R if r[1] == asof}]
        salva(pd.DataFrame(R, columns=["sym", "evento", "chiusura", "apertura_dopo", "giorno_dopo"]), f)
        if n % 100 == 0:
            print(n, f"{g:%Y-%m-%d}", flush=True)


if __name__ == "__main__":
    {"giorni": giorni, "minuti": minuti, "scegli": scegli, "caso": caso, "aste": aste}[sys.argv[1]]()
