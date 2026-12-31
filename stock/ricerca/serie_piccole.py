"""Le società piccole che mancano in `dati/barre_complete.parquet` (31 dicembre 2026, buco visto dalla prova 306). Quel file nasce dai titoli che in qualche mese erano fra i più scambiati:
sopra 10 milioni di dollari al giorno è quasi completo, sotto i 5 mancano da un terzo a due terzi dei titoli, e chi c'è può esserci perché è diventato grande DOPO (sguardo nel futuro).
Non cambia `barre_complete.parquet` (lo leggono le prove in calcolo): scrive un file nuovo che lo contiene. Solo fino al 31/12/2024. Una richiesta ogni 3 secondi.

  python3 -m stock.ricerca.serie_piccole elenco    ->  dati/piccole/elenco.csv        simboli con almeno 2 mesi sopra 0,5 milioni al giorno che il file non ha
  python3 -m stock.ricerca.serie_piccole scarica   ->  dati/piccole/giorni_*.parquet  barre giornaliere grezze e corrette (si può interrompere e riprendere)
  python3 -m stock.ricerca.serie_piccole unisci    ->  dati/barre_tutte.parquet       barre_complete + le nuove, stesse colonne
  python3 -m stock.ricerca.serie_piccole rettifiche ->  aggiunge a rettifiche_sbagliate.csv i giorni con la correzione sbagliata delle serie nuove (dopo un nuovo giro di rettifiche.py va rilanciato)
  python3 -m stock.ricerca.serie_piccole legame    ->  dati/legame_tutte.parquet
  python3 -m stock.ricerca.serie_piccole misura    quota di titoli mancanti per fascia di scambi, prima e dopo"""
import glob, os, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati"); P = D / "piccole"
PRIMA, TUTTE, LEGAME_TUTTE = D / "barre_complete.parquet", D / "barre_tutte.parquet", D / "legame_tutte.parquet"
FINE = "2024-12-31"; URL = "https://data.alpaca.markets/v2/stocks/bars"; PASSO = 3.0; ULTIMA = [0.0]
FONDO = re.compile(r"\b(?:ETF|ETN|ETP|Fund|Funds|Index|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Trust Units|Notes due|Warrants?|Rights?|Units?|Preferred|Depositary Shares each)\b", re.I)


def mesi():
    """Ogni simbolo e mese visto in casa, con gli scambi medi al giorno in milioni."""
    a = pd.read_csv(D / "mensili_tutti.csv.gz", keep_default_na=False, na_values={"PrezzoMedio": [""]})
    a = pd.DataFrame(dict(sim=a.simbolo, g=a.ora.str[:10], c=a.Close, v=a.Volume, vw=a.PrezzoMedio.fillna(a.Close)))
    m = pd.concat([pd.read_parquet(D / "p272" / "mensili_noti.parquet")[["sim", "g", "c", "v", "vw"]], a]).drop_duplicates(["sim", "g"])
    m = m[(m.g >= "2016-01-01") & (m.g <= FINE) & (m.v > 0)].copy(); m["mese"] = m.g.str[:7]; m["tot"] = m.v * m.vw; m["dol"] = m.tot / 21e6
    return m[m.sim.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")]


def nomi():
    return pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome


def coperti(m, f):
    """Il simbolo ha una serie nel file in quel mese. Chi ha cambiato simbolo risulta mancante anche se c'è col nome vecchio: i doppioni li toglie unisci(), giorno per giorno."""
    p = pd.read_parquet(f, columns=["simbolo", "data"]); H = set(zip(p.simbolo, p.data.dt.strftime("%Y-%m")))
    return np.array([z in H for z in zip(m.sim, m.mese)])


def elenco():
    P.mkdir(exist_ok=True); m = mesi(); N = nomi(); m["nome"] = m.sim.map(N).fillna(""); m = m[(m.dol >= 0.5) & ~m.nome.str.contains(FONDO)].copy()
    m["c_e"] = coperti(m, PRIMA); s = m[~m.c_e].groupby("sim").agg(mesi=("mese", "size"), dol=("dol", "median"), nome=("nome", "first")); s = s[s.mesi >= 2].sort_values("dol", ascending=False)
    s.to_csv(P / "elenco.csv"); print("simboli da scaricare", len(s), "| mesi", int(s.mesi.sum())); print(s.head(12).to_string())


def chiedi(par):
    for k in range(80):
        time.sleep(max(0, PASSO - (time.time() - ULTIMA[0]))); ULTIMA[0] = time.time()
        try:
            r = requests.get(URL, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 + k); continue
        raise ValueError(f"{r.status_code} {r.text[:150]}")
    raise RuntimeError("troppi tentativi")


def barre(S, adj):
    righe, tok = [], None
    while True:
        j = chiedi(dict(symbols=",".join(S), timeframe="1Day", start="2016-01-01", end=FINE, limit=10000, adjustment=adj, feed="sip", **({"page_token": tok} if tok else {})))
        for s, L in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw") or b["c"]) for b in L]
        tok = j.get("next_page_token")
        if not tok:
            return pd.DataFrame(righe, columns=["sim", "g", "o", "c", "v", "vw"])


def scarica(n=60):
    S = sorted(pd.read_csv(P / "elenco.csv", keep_default_na=False).sim); t0 = time.time()
    for i in range(0, len(S), n):
        f = P / f"giorni_{i:05d}.parquet"
        if f.exists():
            continue
        r, a = barre(S[i:i + n], "raw"), barre(S[i:i + n], "all")
        d = a[["sim", "g", "o", "c"]].rename(columns={"o": "o_a", "c": "c_a"}).merge(r[["sim", "g", "c", "v", "vw"]].rename(columns={"c": "c_r"}), on=["sim", "g"]); d = d[d.g <= FINE]
        d.to_parquet(str(f) + ".tmp"); os.replace(str(f) + ".tmp", f); print(i, "di", len(S), len(d), "righe", round(time.time() - t0), "s", flush=True)
    print("SCARICO COMPLETO", flush=True)


def unisci():
    e = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(P / "giorni_*.parquet")))]).drop_duplicates(["sim", "g"]); e = e[e.v > 0]
    n = pd.DataFrame(dict(col=e.sim + "~p", simbolo=e.sim, data=pd.to_datetime(e.g), o_a=e.o_a, c_a=e.c_a, c_r=e.c_r, dollari=e.v * e.vw)); del e
    x = pd.read_parquet(D / "p293" / "barre_mancanti.parquet"); n = pd.concat([n, x[~x.simbolo.isin(set(n.simbolo))][n.columns]], ignore_index=True)
    p = pd.read_parquet(PRIMA); assert n.data.max() <= pd.Timestamp(FINE)
    # lo stesso giorno della stessa società non deve comparire due volte: stesso giorno, stesso prezzo grezzo, stessi scambi (entro il 3%)
    chiave = p[["data", "simbolo"]].drop_duplicates().assign(gia=True); n = n.merge(chiave, on=["data", "simbolo"], how="left"); n = n[n.gia.isna()].drop(columns="gia")
    q = p[["col", "data", "c_r", "dollari"]].assign(cc=(p.c_r * 100).round().astype("int64")).drop(columns="c_r").rename(columns={"dollari": "d0", "col": "col0"})
    z = n.assign(cc=(n.c_r * 100).round().astype("int64")).merge(q, on=["data", "cc"]); z = z[(z.dollari / z.d0 - 1).abs() < 0.03].drop_duplicates(["col", "data"])
    doppi = z.groupby(["col", "col0"]).size().reset_index(name="n"); lunga = n.groupby("col").size(); doppi = doppi[doppi.n >= np.minimum(20, 0.5 * doppi.col.map(lunga))]
    via = z.merge(doppi[["col", "col0"]], on=["col", "col0"])[["col", "data"]].assign(via=True); n = n.merge(via, on=["col", "data"], how="left"); n = n[n.via.isna()].drop(columns="via")
    # la stessa società scaricata con il nome vecchio e con quello nuovo: stesso giorno, stesso prezzo grezzo, stessi scambi al centesimo. Resta la serie più lunga
    n = n[(n[["o_a", "c_a", "c_r"]] > 0).all(axis=1)].copy(); n["lun"] = n.groupby("col").data.transform("size"); n = n.sort_values(["lun", "col", "data"], ascending=[False, True, True])
    n["primo"] = n.groupby(["data", "c_r", "dollari"]).col.transform("first"); c = n[n.primo != n.col].groupby(["col", "primo"]).size(); stesse = set(c.index[c >= 20])
    n = n[[(x, y) not in stesse for x, y in zip(n.col, n.primo)]].drop(columns=["lun", "primo"]).sort_values(["col", "data"])
    # un buco di oltre 30 giorni: può essere un'altra società con lo stesso simbolo, diventa un'altra serie
    pezzo = (n.data.diff().dt.days.gt(30) & n.col.eq(n.col.shift())).groupby(n.col).cumsum(); n["col"] = n.col + pezzo.astype(str)
    corte = n.groupby("col").size(); n = n[n.col.map(corte) >= 20]; print("coppie di nomi della stessa società", len(stesse))
    print("serie nuove", n.col.nunique(), "righe", len(n), "| tratti già presenti sotto un altro nome", len(doppi))
    t = pd.concat([p, n], ignore_index=True).sort_values(["col", "data"]); assert not t.duplicated(["col", "data"]).any() and not (n.c_r <= 0).any()
    t.to_parquet(TUTTE, index=False, compression="zstd"); print("in tutto", t.col.nunique(), "serie", len(t), "righe")


def rettifiche():
    """Aggiunge all'elenco di rettifiche.py i giorni in cui la correzione di Alpaca inventa una mossa nelle serie nuove (solo simboli che barre_complete non ha: le prove in calcolo non cambiano)."""
    from stock.ricerca.rettifiche import sospetti, ELENCO
    p = pd.read_parquet(TUTTE); vecchi = set(pd.read_parquet(PRIMA, columns=["simbolo"]).simbolo); n = p[p.col.str.contains("~p") & ~p.simbolo.isin(vecchi)]
    R = [(g.simbolo.iloc[0], *z, "serie_piccole") for _, g in n.sort_values(["col", "data"]).set_index("data").groupby("col") for z in sospetti(g.c_a, g.c_r)]
    E = pd.read_csv(ELENCO, keep_default_na=False, dtype=str); N = pd.DataFrame(R, columns=E.columns).astype(str); T = pd.concat([E, N]).drop_duplicates(["simbolo", "giorno"]).sort_values(["giorno", "simbolo"])
    T.to_csv(ELENCO, index=False); print("giorni sbagliati aggiunti", len(T) - len(E), "in tutto", len(T))


def legame():
    from stock.ricerca import serie_complete as S
    S.BARRE, S.LEGAME = TUTTE, LEGAME_TUTTE; S.fai_legame()


def misura():
    m = mesi(); N = nomi(); m["nome"] = m.sim.map(N).fillna(""); m = m[(m.dol >= 0.5) & (m.c >= 2) & ~m.nome.str.contains(FONDO) & m.mese.str.endswith("-06")].copy()
    m["fascia"] = pd.cut(m.dol, [0.5, 1, 2, 5, 10, 25, 1e9], labels=["0,5-1", "1-2", "2-5", "5-10", "10-25", "25+"])
    for f in (PRIMA, TUTTE):
        if f.exists():
            m["ok"] = coperti(m, f); t = 100 * (1 - m.pivot_table(index="mese", columns="fascia", values="ok", aggfunc="mean", observed=True)); print(f.name, "mancanti %"); print(t.round(1).to_string())


if __name__ == "__main__":
    {"elenco": elenco, "scarica": scarica, "unisci": unisci, "rettifiche": rettifiche, "legame": legame, "misura": misura}[sys.argv[1]]()
