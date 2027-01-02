"""Prova 364, passo dei dati: un anno per volta, indicatori (come scout_conta.py, con correggi()) e rapporti massimo/chiusura e minimo/chiusura
delle serie che hanno almeno un segnale. Riprendibile: gli anni già scritti si saltano. Nessun rendimento di strategia.
Uso: python3 /home/user/agentic_trading_system/stock/ricerca/prova_364/prepara.py"""
import io, re, sys, time, contextlib
from pathlib import Path
import numpy as np, pandas as pd, requests

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.serie_complete import attacca_serie
from stock.ricerca.rettifiche import correggi, ELENCO
from numpy.lib.stride_tricks import sliding_window_view

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
OUT = DATI / "p364"
FINE = pd.Timestamp("2024-12-31")
URL = "https://data.alpaca.markets/v2/stocks/bars"


def rsi(x, col, n):
    d = x.groupby(col).diff()
    su = d.clip(lower=0).groupby(col).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().droplevel(0)
    giu = (-d.clip(upper=0)).groupby(col).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().droplevel(0)
    tot = su + giu
    return (100 * su / tot.where(tot > 0)).reindex(x.index).fillna(50.0)


def indicatori(p):
    col = p["col"]
    ret = p.groupby("col").c_a.pct_change()
    segno = np.sign(ret.fillna(0))
    blocco = ((segno != segno.shift()) | (col != col.shift())).cumsum()
    fila = (segno.groupby(blocco).cumcount() + 1) * segno
    r = np.full(len(p), np.nan)
    v = ret.to_numpy()
    for _, i in p.groupby("col", sort=False).indices.items():
        if len(i) < 102:
            continue
        w = sliding_window_view(v[i[1:]], 101)
        r[i[101:]] = 100 * (w[:, :100] < w[:, 100:101]).sum(1) / 100
    p["crsi"] = (rsi(p.c_a, col, 3) + rsi(fila, col, 2) + r) / 3
    p["vol100"] = np.log1p(ret).groupby(col).rolling(100).std().droplevel(0) * np.sqrt(252)
    p["azioni21"] = (p.dollari / p.c_r).groupby(col).rolling(21).mean().droplevel(0)
    return p


def rettifica(p):
    nomi = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
    for c, g in p[p.simbolo.isin(nomi)].groupby("col"):
        s = g.simbolo.iloc[0]
        C = pd.DataFrame({s: g.c_a.to_numpy()}, index=pd.DatetimeIndex(g.data))
        O = pd.DataFrame({s: g.o_a.to_numpy()}, index=pd.DatetimeIndex(g.data))
        with contextlib.redirect_stdout(io.StringIO()):
            C2, O2 = correggi(C, O)
        p.loc[g.index, "c_a"] = C2[s].to_numpy()
        p.loc[g.index, "o_a"] = O2[s].to_numpy()
    return p


def universo(anno):
    fine = min(pd.Timestamp(f"{anno + 1}-03-31"), FINE)
    p = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"],
                        filters=[("data", ">=", pd.Timestamp(f"{anno - 1}-01-01")), ("data", "<=", fine)])
    p = p[(p.dollari > 0) & (p.c_a > 0)].sort_values(["col", "data"]).reset_index(drop=True)
    p = p[~p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) & ~((p.simbolo == "IBO") & (p.data < "2019-01-01"))].reset_index(drop=True)
    p = rettifica(p)
    p = indicatori(p)
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    fondi = re.compile(r"\b(ETF|ETN|Fund|Trust|ProShares|Direxion|iShares|Index|Daily|Bull|Bear|2X|3X|SPDR|VanEck|Invesco|Portfolio|Notes)\b", re.I)
    nome = p.simbolo.map(t.nome).fillna("")
    p["fondo"] = nome.str.contains(fondi) & ~nome.str.contains(r"Common Stock|Ordinary Share", case=False)
    p["facile"] = p.simbolo.map(t.facile_prestito.astype(str)).fillna("False") == "True"
    p = attacca_serie(p, L=pd.read_parquet(DATI / "legame_tutte.parquet"))
    p["ok"] = p.cik.notna() & ~p.fondo
    return p


def scarica(simboli, da, a, asof=None):
    righe = []

    def giro(gruppo):
        pagina = None
        tentativi = 0
        while True:
            par = {"symbols": ",".join(gruppo), "timeframe": "1Day", "start": da, "end": a, "limit": 10000, "adjustment": "all", "feed": "sip"}
            if asof:
                par["asof"] = asof
            if pagina:
                par["page_token"] = pagina
            time.sleep(1.6)
            try:
                r = requests.get(URL, params=par, timeout=90)
            except requests.RequestException:
                tentativi += 1
                if tentativi > 20:
                    raise
                time.sleep(20)
                continue
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(20)
                continue
            if r.status_code in (400, 422) and not pagina:
                if len(gruppo) == 1:
                    return
                m = len(gruppo) // 2
                giro(gruppo[:m])
                giro(gruppo[m:])
                return
            r.raise_for_status()
            j = r.json()
            for s, bb in (j.get("bars") or {}).items():
                righe.extend((s, b["t"][:10], b["h"], b["l"], b["c"], b["v"]) for b in bb)
            pagina = j.get("next_page_token")
            if not pagina:
                return

    for i in range(0, len(simboli), 100):
        giro(simboli[i:i + 100])
    d = pd.DataFrame(righe, columns=["simbolo", "data", "h", "l", "c", "v"])
    d["data"] = pd.to_datetime(d.data)
    return d[(d.v > 0) & (d.c > 0)]


def torna(casa, g):
    """La serie di Alpaca è la stessa di casa: rendimenti giornalieri entro il 3% in almeno 97 giorni su 100."""
    com = casa.index.intersection(g.index)
    if len(com) < max(5, 0.8 * len(casa)):
        return False
    ra = (g.c[com].pct_change() - casa.c_a[com].pct_change()).abs()
    return (ra > 0.03).mean() <= 0.03


def anno_(anno):
    p = universo(anno)
    q = p[(p.data.dt.year == anno) & p.ok & (p.c_r > 5)]
    pre = q[(q.crsi >= 90) & (q.azioni21 >= 1_000_000) & (q.vol100 >= 1.0)]
    cols = set(pre.col)
    ultima = p[p.col.isin(cols)].groupby("col").data.max()
    d = p[p.col.isin(cols) & (p.data >= f"{anno}-01-01")][["col", "simbolo", "data", "o_a", "c_a", "c_r", "crsi", "vol100", "azioni21", "facile", "ok"]].copy()
    d["segnale"] = False
    d.loc[d.index.isin(pre.index), "segnale"] = True
    del p, q
    d = d.reset_index(drop=True)
    d["ultima"] = d.col.map(ultima)
    limite = min(pd.Timestamp(f"{anno + 1}-01-15"), FINE)
    serve = d[d.data <= limite]
    k = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "data", "h_a", "l_a", "c_a", "c_r"],
                        filters=[("data", ">=", pd.Timestamp(f"{anno}-01-01")), ("data", "<=", limite)])
    k = k[(k.c_a > 0) & k.simbolo.isin(set(serve.simbolo))].drop_duplicates(["simbolo", "data"])
    k = k.assign(hr=k.h_a / k.c_a, lr=k.l_a / k.c_a, crk=k.c_r)[["simbolo", "data", "hr", "lr", "crk"]]
    j = serve[["col", "simbolo", "data", "c_r"]].merge(k, on=["simbolo", "data"], how="left")
    j["buono"] = j.hr.notna() & ((j.crk / j.c_r - 1).abs() < 0.005)
    intere = j.groupby("col").buono.all()
    di_casa = set(intere.index[intere])
    mancano = sorted(cols - di_casa)
    simb = d.groupby("col").simbolo.first()
    primo = d[d.segnale].groupby("col").data.min()
    buoni = lambda s: bool(re.fullmatch(r"[A-Z]+(\.[A-Z]+)?", s))
    # campione di controllo: fino a 12 serie di casa chieste anche ad Alpaca
    campione = list(pd.Series(sorted(di_casa)).sample(min(12, len(di_casa)), random_state=364)) if di_casa else []
    a = scarica(sorted({simb[c] for c in mancano + campione if buoni(simb[c])}), f"{anno}-01-01", str(limite.date()))
    alp = {s: g.set_index("data") for s, g in a.groupby("simbolo")}
    rapporti, persi, con_asof = [], [], 0
    for c in mancano:
        casa = serve[serve.col == c].set_index("data")
        g = alp.get(simb[c])
        if g is None or not torna(casa, g):
            g = None
            if buoni(simb[c]):
                b = scarica([simb[c]], f"{anno}-01-01", str(limite.date()), asof=str(primo[c].date()))
                if len(b) and torna(casa, b.set_index("data")):
                    g = b.set_index("data")
                    con_asof += 1
        if g is None:
            persi.append(c)
            continue
        com = casa.index.intersection(g.index)
        rapporti.append(pd.DataFrame({"col": c, "data": com, "hr": (g.h[com] / g.c[com]).to_numpy(), "lr": (g.l[com] / g.c[com]).to_numpy()}))
    casa_ok = j[j.col.isin(di_casa)][["col", "data", "hr", "lr"]]
    rr = pd.concat([casa_ok] + rapporti, ignore_index=True)
    d = d.merge(rr, on=["col", "data"], how="left")
    # confronto del campione
    conf = []
    for c in campione:
        g = alp.get(simb[c])
        if g is None:
            continue
        x = j[j.col == c].set_index("data")
        com = x.index.intersection(g.index)
        conf.append(pd.DataFrame({"simbolo": simb[c], "data": com, "dh": (g.h[com] / g.c[com] - x.hr[com]).abs().to_numpy(),
                                  "dl": (g.l[com] / g.c[com] - x.lr[com]).abs().to_numpy()}))
    if conf:
        pd.concat(conf).to_parquet(OUT / f"confronto_{anno}.parquet", index=False)
    d.to_parquet(OUT / f"anno_{anno}.parquet", index=False)
    print(f"{anno}: serie {len(cols)}, di casa {len(di_casa)}, da Alpaca {len(mancano) - len(persi)} (con asof {con_asof}), senza riscontro {len(persi)}; "
          f"giorni-titolo con segnale {int(d.segnale.sum())}", flush=True)
    if persi:
        s = d[d.col.isin(persi) & d.segnale]
        print(f"{anno}: segnali delle serie senza riscontro {len(s)}: {sorted(simb[c] for c in persi)[:20]}", flush=True)


OUT.mkdir(parents=True, exist_ok=True)
for y in range(2016, 2025):
    if not (OUT / f"anno_{y}.parquet").exists():
        anno_(y)
print("FINITO", flush=True)
