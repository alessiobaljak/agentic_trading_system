"""Controllo chiesto dal revisore sul 2018-2024: la V2 con le societa' che mancavano dall'elenco (metodo e barre delle prove 134 e 140). Stessi modelli, stesse regole: cambia solo l'universo.
Uso: python3 -m stock.ricerca.prova_176.completo_sviluppo elenco | scarica | conto"""
import glob, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import aste, dati_comuni as dc
from stock.ricerca.scarica_opzioni import chiedi, NY
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_175 import prova as T
DATI, RIS = Q.DATI, Path(__file__).with_name("risultati"); C = DATI / "p176d"; E = C / "elenco.csv"


def elenco():
    from stock.ricerca.prova_140 import comune as co
    C.mkdir(exist_ok=True); s = pd.read_parquet(DATI / "p176d_scoperti.parquet"); s["mese"] = pd.PeriodIndex(s.mese, freq="M"); vecchia = dc.mensili_tutti; o = co.mensili_vecchi("sviluppo"); dc.mensili_tutti = lambda *a, **k: pd.concat([o, co.righe_mensili(s)], ignore_index=True)
    try: u15, u5 = dc.universo_mensile(1500), dc.universo_mensile(500)
    finally: dc.mensili_tutti = vecchia
    k = pd.MultiIndex.from_frame(u5[["mese", "simbolo"]]); u15["gruppo"] = np.where(pd.MultiIndex.from_frame(u15[["mese", "simbolo"]]).isin(k), 500, 1500); u15["mese"] = pd.to_datetime(u15.mese); u15 = u15[u15.mese >= "2017-12-01"]; u15.to_csv(E, index=False); n = u15[u15.simbolo.str.contains("~")]
    print("nuovi:", n.simbolo.nunique(), "titoli;", len(n), "titoli-mese su", len(u15), "| per anno, al mese:", (n.groupby(n.mese.dt.year).size() / 12).round(0).to_dict(), "| grandi", round((n.gruppo == 500).mean(), 2))


def scarica():
    from stock.ricerca.prova_162.scarica import CORTE
    u = pd.read_csv(E, parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False); n = u[u.simbolo.str.contains("~")]; b = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "simbolo", "data", "mese"]); b = b[b.col.isin(set(n.simbolo))]; b["m"] = b.data.dt.to_period("M").dt.to_timestamp()
    G = sorted(b.data[(b.data >= "2017-12-01")].unique()); g_col = {}; att = b.merge(n[["mese", "simbolo"]].rename(columns={"simbolo": "col", "mese": "m"}), on=["col", "m"]); att = att[att.data >= "2017-12-01"]; att = att.drop_duplicates(["data", "simbolo"]); giorni = {g: dict(zip(x.simbolo, x.col)) for g, x in att.groupby("data")}; t0 = time.time()      # simbolo di quel giorno -> colonna
    def finestra(a):
        g, k, h1, h2 = a; f = C / f"{k}_{g:%Y-%m-%d}.parquet"
        if f.exists(): return
        mp = giorni[g]; d3 = pd.Timedelta(hours=3 if str(pd.Timestamp(g).date()) in CORTE else 0); z = lambda h: (pd.Timestamp(f"{g:%Y-%m-%d} {h}", tz=NY) - d3).isoformat(); R, tok = [], None
        while True:
            j = chiedi("v2/stocks/bars", dict(symbols=",".join(sorted(mp)), timeframe="1Min", start=z(h1), end=z(h2), limit=10000, adjustment="raw", feed="sip", asof=f"{g:%Y-%m-%d}", **({"page_token": tok} if tok else {})))
            R += [(mp.get(s, s), pd.Timestamp(y["t"]).minute, y["vw"], y["v"]) for s, L in (j.get("bars") or {}).items() for y in L]; tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame(R, columns=["sim", "min", "vw", "v"]).to_parquet(f)
    def asta(g):
        f = C / f"aste_{g:%Y-%m-%d}.parquet"
        if f.exists(): return
        i = G.index(g); prima = giorni.get(G[i - 1], {}) if i else {}; mp = {**prima, **giorni[g]}; R, tok = [], None         # anche chi era in mano ieri
        while True:
            j = chiedi("v2/stocks/auctions", dict(symbols=",".join(sorted(mp)), start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}T23:59:00Z", limit=10000, feed="sip", asof=f"{g:%Y-%m-%d}", **({"page_token": tok} if tok else {})))
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    if r["d"] == f"{g:%Y-%m-%d}": R.append((mp.get(s, s), g, scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
            tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame(R, columns=["sim", "g", "ap", "ch"]).to_parquet(f)
    H = [pd.Timestamp(g) for g in sorted(giorni)]; G = [pd.Timestamp(g) for g in G]; giorni = {pd.Timestamp(k): v for k, v in giorni.items()}
    with ThreadPoolExecutor(6) as ex:
        for nome, fn, L in (("aste", asta, H), ("p1", finestra, [(g, "p1", "15:40", "15:44") for g in H]), ("q", finestra, [(g, "q", "15:13", "15:29") for g in H])):
            for i, _ in enumerate(ex.map(fn, L)):
                if i % 200 == 0: print(nome, i, len(L), round(time.time() - t0), flush=True)
    print("fatto", round(time.time() - t0))


if __name__ == "__main__": {"elenco": elenco, "scarica": scarica}[sys.argv[1]]() if sys.argv[1] in ("elenco", "scarica") else __import__("stock.ricerca.prova_176.completo_conto", fromlist=["conto"]).conto()
