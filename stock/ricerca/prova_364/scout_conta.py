"""Conteggio dei casi per le prove 363 (acquisto a limite dopo un calo) e 364 (vendita a limite dopo una fiammata).
Solo conteggi: nessun rendimento. Dati fino al 31/12/2024.
Uso: python3 /percorso/conta.py ANNO"""
import sys, time, re
from pathlib import Path
import numpy as np, pandas as pd, requests
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, "/home/user/agentic_trading_system")
from stock.ricerca.serie_complete import attacca_serie

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
TMP = DATI / "p363" / "tmp"
ANNO = int(sys.argv[1])
assert ANNO <= 2023, "serve anche il mese dopo"


def rsi(x, col, n):
    d = x.groupby(col).diff()
    su = d.clip(lower=0).groupby(col).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().droplevel(0)
    giu = (-d.clip(upper=0)).groupby(col).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().droplevel(0)
    tot = su + giu
    return (100 * su / tot.where(tot > 0)).reindex(x.index).fillna(50.0)


def indicatori(p):
    col = p["col"]
    ret = p.groupby("col").c_a.pct_change()
    # giorni di fila in su o in giu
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


def universo():
    p = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_a", "c_r", "dollari"],
                        filters=[("data", ">=", pd.Timestamp(f"{ANNO-1}-01-01")), ("data", "<=", pd.Timestamp(f"{ANNO+1}-01-31"))])
    p = p[(p.dollari > 0) & (p.c_a > 0)].sort_values(["col", "data"]).reset_index(drop=True)
    p = p[~p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) & ~((p.simbolo == "IBO") & (p.data < "2019-01-01"))].reset_index(drop=True)
    p = indicatori(p)
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    fondi = re.compile(r"\b(ETF|ETN|Fund|Trust|ProShares|Direxion|iShares|Index|Daily|Bull|Bear|2X|3X|SPDR|VanEck|Invesco|Portfolio|Notes)\b", re.I)
    nome = p.simbolo.map(t.nome).fillna("")
    p["fondo"] = nome.str.contains(fondi) & ~nome.str.contains(r"Common Stock|Ordinary Share", case=False)
    p["facile"] = p.simbolo.map(t.facile_prestito.astype(str)).fillna("False") == "True"
    p = attacca_serie(p, L=pd.read_parquet(DATI / "legame_tutte.parquet"))
    p["ok"] = p.cik.notna() & ~p.fondo
    return p


def scarica(simboli):
    """Barre giornaliere corrette di Alpaca con massimo e minimo, al massimo 20 richieste al minuto."""
    f = TMP / f"barre_{ANNO}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    righe, n = [], 0

    def giro(gruppo):
        nonlocal n
        pagina = None
        while True:
            par = {"symbols": ",".join(gruppo), "timeframe": "1Day", "start": f"{ANNO-1}-08-01", "end": f"{ANNO+1}-01-31",
                   "limit": 10000, "adjustment": "all", "feed": "sip"}
            if pagina:
                par["page_token"] = pagina
            time.sleep(3.1)
            n += 1
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(20)
                continue
            if r.status_code == 400 and not pagina:
                if len(gruppo) == 1:
                    return
                m = len(gruppo) // 2
                giro(gruppo[:m])
                giro(gruppo[m:])
                return
            r.raise_for_status()
            j = r.json()
            for s, bb in (j.get("bars") or {}).items():
                righe.extend((s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bb)
            pagina = j.get("next_page_token")
            if not pagina:
                return

    for i in range(0, len(simboli), 100):
        giro(simboli[i:i + 100])
    d = pd.DataFrame(righe, columns=["simbolo", "data", "o", "h", "l", "c", "v"])
    d["data"] = pd.to_datetime(d.data)
    d = d[d.v > 0]
    d.to_parquet(f, index=False)
    print("richieste ad Alpaca:", n)
    return d


def adx(g, n=10):
    h, l, c = g.h, g.l, g.c
    su, giu = h.diff(), -l.diff()
    piu = su.where((su > giu) & (su > 0), 0.0)
    meno = giu.where((giu > su) & (giu > 0), 0.0)
    tr = pd.concat([h - l, (h - c.shift()).abs(), (l - c.shift()).abs()], axis=1).max(axis=1)
    liscia = lambda s: s.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    a = liscia(tr)
    pp, mm = 100 * liscia(piu) / a, 100 * liscia(meno) / a
    dx = 100 * (pp - mm).abs() / (pp + mm).where(pp + mm > 0)
    return liscia(dx)


def conto(segnali, serie, z, lungo, uscita, posti=10):
    """segnali: (data, col, ordine) ; serie: col -> DataFrame indicizzato per data con o h l c crsi.
    Torna: ordini, eseguiti senza tetto, operazioni con al massimo `posti`, giorni tenuti, posti medi occupati."""
    giorni = sorted({d for s in serie.values() for d in s.index if d.year == ANNO})
    per_giorno = {d: g.sort_values("ordine") for d, g in segnali.groupby("data")}
    tenute, ordini, fatti, occup = {}, 0, [], []
    for k, d in enumerate(giorni[:-1]):
        dom = giorni[k + 1]
        # uscita decisa alla chiusura di d, eseguita all'asta di domani
        for c in [c for c, e in tenute.items() if d >= e["da"]]:
            s = serie[c]
            if d in s.index and uscita(s.crsi[d]) or s.index[-1] <= d:
                e = tenute.pop(c)
                fatti.append((c, e["segnale"], e["da"], dom, e["prezzo"]))
        occup.append(len(tenute))
        liberi = posti - len(tenute)
        g = per_giorno.get(d)
        if g is None:
            continue
        for r in g.itertuples():
            if liberi <= 0:
                break
            if r.col in tenute:
                continue
            liberi -= 1
            ordini += 1
            s = serie[r.col]
            if dom not in s.index:
                continue
            lim = s.c[d] * (1 - z) if lungo else s.c[d] * (1 + z)
            preso = s.l[dom] < lim if lungo else s.h[dom] > lim
            if preso:
                prezzo = min(lim, s.o[dom]) if lungo else max(lim, s.o[dom])
                tenute[r.col] = {"da": dom, "segnale": d, "prezzo": prezzo}
    durata = [sum(1 for g in giorni if a < g <= b) for _, _, a, b, _ in fatti]
    return ordini, fatti, (np.mean(durata) if durata else 0), (np.mean(occup) if occup else 0)


def main():
    p = universo()
    q = p[(p.data.dt.year == ANNO) & p.ok & (p.c_r > 5)]
    pre_a = q[(q.crsi < 10) & (q.azioni21 >= 250_000)]
    pre_b = q[(q.crsi >= 90) & (q.azioni21 >= 1_000_000) & (q.vol100 >= 1.0)]
    print(f"ANNO {ANNO}: serie nell'universo {q.col.nunique()}; con CRSI<10: {len(pre_a)} giorni-titolo, {pre_a.col.nunique()} serie; "
          f"363 con fiammata: {len(pre_b)} giorni-titolo, {pre_b.col.nunique()} serie")
    simboli = sorted(s for s in set(pre_a.simbolo) | set(pre_b.simbolo) if re.fullmatch(r"[A-Z]+(\.[A-Z]+)?", s))
    a = scarica(simboli)

    # una serie di Alpaca (simbolo di oggi) per ogni col, controllata contro il prezzo di casa
    alp = {s: g.set_index("data") for s, g in a.groupby("simbolo")}
    serie, persi = {}, set()
    for c, casa in p[p.col.isin(set(pre_a.col) | set(pre_b.col))].groupby("col"):
        s = casa.simbolo.iloc[0]
        g = alp.get(s)
        if g is None:
            persi.add(c)
            continue
        casa = casa.set_index("data")
        com = g.index.intersection(casa.index)
        if len(com) < 20:
            persi.add(c)
            continue
        ra = (g.c[com].pct_change() - casa.c_a[com].pct_change()).abs()
        if (ra > 0.03).mean() > 0.03:
            persi.add(c)
            continue
        g = g.loc[com].copy()
        g["crsi"], g["adx"] = casa.crsi[com], adx(g)
        g["cade"] = 1 - g.l / g.c.shift()
        g["dove"] = (g.c - g.l) / (g.h - g.l).where(g.h > g.l)
        serie[c] = g
    print("serie senza riscontro in Alpaca:", len(persi), "su", len(serie) + len(persi))

    def prendi(pre):
        r = []
        for x in pre.itertuples():
            g = serie.get(x.col)
            if g is not None and x.data in g.index:
                y = g.loc[x.data]
                r.append((x.data, x.col, x.simbolo, x.crsi, x.c_r, y.adx, y.cade, y.dove, x.vol100, x.facile))
        return pd.DataFrame(r, columns=["data", "col", "simbolo", "crsi", "prezzo", "adx", "cade", "dove", "vol100", "facile"])

    A, B = prendi(pre_a), prendi(pre_b)
    A = A[(A.adx > 30) & (A.cade >= 0.04) & (A.dove <= 0.25)].copy()
    A["ordine"] = A.crsi
    B["ordine"] = -B.crsi
    mesi = lambda d: d.groupby(d.data.dt.month).size().reindex(range(1, 13), fill_value=0).tolist()
    for nome, S, lungo, usc, zz in (("363", A, True, lambda v: v > 70, (0.08, 0.04, 0.10)), ("364", B, False, lambda v: v < 30, (0.05, 0.03))):
        print(f"{nome}: segnali {len(S)}, serie {S.col.nunique()}, giorni con segnale {S.data.nunique()}, facili da prestare oggi {S.facile.mean():.2f}; per mese {mesi(S)}")
        for z in zz:
            ordini, tutti, dur, _ = conto(S, serie, z, lungo, usc, posti=10_000)
            o10, f10, dur10, occ = conto(S, serie, z, lungo, usc, posti=10)
            cari = sum(1 for x in f10 if x[4] > 1000)
            print(f"  limite {z:.0%}: senza tetto {len(tutti)} operazioni; con 10 posti {len(f10)} operazioni, {o10} ordini, tenute {dur10:.1f} sedute, posti occupati in media {occ:.1f}, sopra 1000 $ a quota {cari}")
            if z == zz[0]:
                T = pd.DataFrame(tutti, columns=["col", "segnale", "entrata", "uscita", "prezzo"])
                T = T.merge(S[["col", "data", "simbolo", "crsi", "adx", "cade", "dove", "vol100", "prezzo", "facile"]].rename(columns={"data": "segnale", "prezzo": "chius"}), on=["col", "segnale"])
                T.to_csv(TMP / f"casi_{nome}_{ANNO}.csv", index=False)
                dieci = T.sample(min(10, len(T)), random_state=1).sort_values("segnale")
                righe = []
                for x in dieci.itertuples():
                    g = serie[x.col]
                    i = g.index.get_loc(x.segnale)
                    righe.append((x.simbolo, str(x.segnale.date()), [round(float(v), 2) for v in g.c.iloc[max(0, i - 5):i + 1]],
                                  [round(float(g[k].iloc[i + 1]), 2) for k in ("o", "h", "l", "c")], round(x.crsi), round(x.adx), round(x.vol100, 2), x.facile, str(x.uscita.date())))
                (TMP / f"dieci_{nome}_{ANNO}.txt").write_text("\n".join(map(str, righe)))


main()
