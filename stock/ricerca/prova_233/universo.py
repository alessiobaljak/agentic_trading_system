"""Prova 233, universo trimestrale (posti 501-700 per dollari scambiati). Solo dati, nessun rendimento. Scrive solo in dati/p233/.
Uso: python3 -m stock.ricerca.prova_233.universo"""
import re
import time

import pandas as pd
import requests

from stock.ricerca import vault
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.legame import attacca, legame
from stock.ricerca.simboli import simboli_noti

P = DATI / "p233"
BARRE = P / "barre_mancanti.parquet"
FONDO = (r"\bETF\b|\bETN\b|\bETP\b|Fund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|First Trust|Global X|\b[1-4]X\b|Leveraged|\bUltra|\bInverse\b|"
         r"\bIndex\b|Select Sector|VelocityShares|iPath|Trust Series|Municipal|Closed[- ]End|Term Trust|Income Trust|Gold Trust|Silver Trust|Bitcoin|Currency|Commodity|"
         r"Warrant|\bRights?\b|\bUnits?\b|Preferred|\bNotes due\b")


def mancanti(noti):
    in_casa = {f.name.split("_1Day_")[0][7:] for f in DATI.glob("alpaca_*_1Day_2015-01-01_2024-12-31_raw.csv.gz")}
    return in_casa, [s for s in noti if s not in in_casa]


def _barre(simboli):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": "raw", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        t = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5)
            continue
        time.sleep(max(0, 0.6 - (time.time() - t)))          # al massimo 100 richieste al minuto
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(15)
            continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return _barre(simboli[:m]) + _barre(simboli[m:])
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def scarica_mancanti(lista):
    if BARRE.exists():
        return pd.read_parquet(BARRE)
    righe = []
    for i in range(0, len(lista), 200):
        righe += _barre(lista[i:i + 200])
    d = pd.DataFrame(righe, columns=["sim", "g", "c", "v"])
    d["g"] = pd.to_datetime(d.g)
    d = d[d.g <= vault.FINE_SVILUPPO]
    d.to_parquet(BARRE)
    return d


def nomi():
    """Nomi di tutti i titoli di Alpaca, ARCA e BATS comprese (solo lettura)."""
    f = P / "nomi_titoli.csv"
    if not f.exists():
        righe = []
        for stato in ("active", "inactive"):
            r = requests.get("https://paper-api.alpaca.markets/v2/assets", params={"status": stato, "asset_class": "us_equity"}, timeout=90)
            r.raise_for_status()
            righe += [{"sim": a["symbol"], "borsa": a.get("exchange"), "stato": stato, "nome": a.get("name", "")} for a in r.json()]
        pd.DataFrame(righe).to_csv(f, index=False)
    return pd.read_csv(f, keep_default_na=False)


def tutte_le_barre(in_casa, extra):
    pezzi = [extra]
    for s in sorted(in_casa):
        d = pd.read_csv(DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_raw.csv.gz", usecols=lambda c: c in ("ora", "Close", "Volume"))
        if "ora" not in d.columns or d.empty:
            continue
        pezzi.append(pd.DataFrame({"sim": s, "g": pd.to_datetime(d.ora.str[:10]), "c": d.Close, "v": d.Volume}))
    d = pd.concat(pezzi, ignore_index=True)
    d = d[(d.v > 0) & (d.g >= "2016-01-01") & (d.g <= vault.FINE_SVILUPPO)]
    return d.drop_duplicates(["sim", "g"])


def doppioni(x, ordine):
    """x: barre della finestra dei candidati. ordine: simboli dal preferito. Rende i simboli da togliere."""
    T = {s: g.set_index("g")[["c", "v"]] for s, g in x.groupby("sim")}
    ultimo = {}
    for s, t in T.items():
        for g, c, v in zip(t.index[-10:], t.c.iloc[-10:], t.v.iloc[-10:]):
            ultimo.setdefault((g, c, v), set()).add(s)
    coppie = {tuple(sorted((a, b), key=ordine.get)) for q in ultimo.values() for a in q for b in q if a != b}
    via = set()
    for a, b in sorted(coppie, key=lambda k: (ordine[k[0]], ordine[k[1]])):
        j = T[a].join(T[b], rsuffix="_b", how="inner")
        if a not in via and len(j) and ((j.c == j.c_b) & (j.v == j.v_b)).mean() >= 0.9:
            via.add(b)
    return via


def main():
    P.mkdir(exist_ok=True)
    noti = simboli_noti()
    in_casa, lista = mancanti(noti)
    extra = scarica_mancanti(lista)
    N = nomi()
    fondo = set(N.sim[N.nome.str.contains(FONDO, case=False, regex=True)])
    attivi = set(N.sim[N.stato == "active"])
    B = tutte_le_barre(in_casa, extra)
    B["d"] = B.c * B.v
    giorni = pd.DatetimeIndex(sorted(B.g.value_counts().loc[lambda n: n > 1000].index))
    B = B[B.g.isin(giorni)]
    L = legame()
    primi = [giorni[giorni >= q][0] for q in pd.date_range("2016-04-01", "2024-10-01", freq="QS")]
    U, info = [], []
    for p in primi:
        finestra = giorni[giorni < p][-63:]
        x = B[(B.g >= finestra[0]) & (B.g <= finestra[-1])]
        a = x.groupby("sim").d.agg(["median", "size"])
        ult = x[x.g == finestra[-1]].set_index("sim").c
        a = a[(a["size"] >= 40) & a.index.isin(ult.index[ult >= 5])].sort_values("median", ascending=False)
        a = a[~a.index.isin(fondo)]
        t = attacca(pd.DataFrame({"g": finestra[-1], "sim": a.index}), L)
        a["cik"] = t.cik.to_numpy()
        senza = a.head(900)
        senza = senza[senza.cik.isna()]
        a = a[a.cik.notna()]
        cima = a.head(900)
        ordine = {s: i for i, s in enumerate(sorted(cima.index, key=lambda s: (s not in attivi, s)))}
        via = doppioni(x[x.sim.isin(cima.index)], ordine)
        a = a[~a.index.isin(via)].iloc[500:700]
        U.append(pd.DataFrame({"trimestre": p, "sim": a.index, "posto": range(501, 501 + len(a)), "mediana_dollari": a["median"].to_numpy(), "cik": a.cik.to_numpy()}))
        info.append({"trimestre": p.date(), "n": len(a), "senza_societa": len(senza), "doppioni": len(via), "soglia_alta_M": round(a["median"].max() / 1e6, 1),
                     "soglia_bassa_M": round(a["median"].min() / 1e6, 1), "esempi_senza": " ".join(senza.index[:25])})
    u = pd.concat(U, ignore_index=True)
    u.to_parquet(P / "universo.parquet")
    pd.DataFrame(info).to_csv(P / "universo_controllo.csv", index=False)
    pd.Series(giorni, name="g").to_csv(P / "giorni.csv", index=False)
    I = pd.DataFrame(info)
    print("noti", len(noti), "in casa", len(in_casa), "scaricati", extra.sim.nunique(), "trimestri", len(primi), "simboli", u.sim.nunique())
    print(I.drop(columns="esempi_senza").iloc[::5].to_string(index=False))
    print("senza societa (ultimo):", I.esempi_senza.iloc[-1])


if __name__ == "__main__":
    main()
