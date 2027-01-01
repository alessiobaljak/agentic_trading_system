"""Prova 321: scarico da Alpaca (operazioni societarie; poi mese per mese barre giornaliere grezze, barre a 5 minuti dei candidati, aste di chiusura degli scelti).
Meno di 40 richieste al minuto, un processo solo, riprende da dove era. Aspetta i file dell'elenco del mese. Niente dopo il 31/12/2024.
Uso: setsid nohup python3 -m stock.ricerca.prova_321.scarica &"""
import fcntl, time
import numpy as np, pandas as pd
from stock.ricerca.prova_321.comune import *
from stock.ricerca.prova_321.segnali import stato_elenco, gruppi

FINE = pd.Timestamp("2024-12-31")


def salva(d, f):
    d.to_parquet(D / "tmp" / "parziale.parquet", index=False, compression="zstd"); (D / "tmp" / "parziale.parquet").rename(f)


def operazioni():
    f = D / "societarie.parquet"
    if f.exists():
        return pd.read_parquet(f)
    R, tok = [], None
    while True:
        j = chiedi("/v1/corporate-actions", dict(types="forward_split,reverse_split,unit_split,stock_dividend,cash_dividend,spin_off", start="2016-01-01", end="2024-12-31", limit=1000, **({"page_token": tok} if tok else {})))
        for tipo, L in (j.get("corporate_actions") or {}).items():
            for x in L:
                R.append((tipo, x.get("symbol") or x.get("old_symbol") or x.get("source_symbol"), x.get("ex_date"), x.get("rate"), x.get("old_rate"), x.get("new_rate")))
        tok = j.get("next_page_token")
        if not tok:
            break
    d = pd.DataFrame(R, columns=["tipo", "sym", "giorno", "rate", "old_rate", "new_rate"]); d["giorno"] = pd.to_datetime(d.giorno)
    d = d[d.giorno <= FINE]; salva(d, f); return d


def mese_barre(mese, giorni, tutte, visti, divisi):
    """Candidati del mese: visti prima del giorno, chiusura di ieri >= 5, mediana 20 giorni >= 5 milioni, minimo del giorno <= -7% oppure nell'elenco di oggi. Salva anche il conto del legame."""
    primi = giorni[0]
    noti, per_giorno, oggi = set(visti), {}, {}
    for g in giorni:
        per_giorno[g] = set(noti)
        e = leggi_elenco(g)
        if e is not None:
            noti |= set(e.sym); visti.update(e.drop_duplicates("sym", keep="last").set_index("sym").nome.to_dict())
            n = e[(e.t.dt.normalize() == g) & (e.t >= g + pd.Timedelta("09:30:00"))]
            oggi[g] = set(n.sym)
        else:
            oggi[g] = set()
    nomi = dict(visti)
    S = sorted(s for s in nomi if motivo_fuori(s, nomi[s]) in ("", "fondo"))   # i fondi si scaricano e si tolgono nel conto
    ind = tutte.index(primi); inizio = tutte[ind - 30] if ind >= 30 else pd.Timestamp("2016-01-01")
    R = []
    for i in range(0, len(S), 200):
        R += pagine("/v2/stocks/bars", S[i:i + 200], dict(timeframe="1Day", start=f"{inizio:%Y-%m-%d}", end=f"{giorni[-1]:%Y-%m-%d}", adjustment="raw", feed="sip", asof=f"{primi:%Y-%m-%d}"), "bars")
    d = pd.DataFrame([(s, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for s, x in R], columns=["sym", "g", "o", "h", "l", "c", "v"])
    d["g"] = pd.to_datetime(d.g); d = d[d.v > 0].sort_values(["sym", "g"])
    num = {g: i for i, g in enumerate(tutte)}; d["i"] = d.g.map(num); k = d.groupby("sym")
    d["pc"] = k.c.shift(); d["ip"] = k.i.shift(); d["dol"] = d.c * d.v
    d["med"] = k.dol.transform(lambda x: x.shift().rolling(20).median())
    legame, cand = [], []
    barre_del = set(zip(d.sym, d.g))
    for g in giorni:
        for s in oggi[g]:
            m = motivo_fuori(s, nomi[s])
            if m in ("", "fondo"):
                legame.append((g, s, (s, g) in barre_del))
        x = d[(d.g == g) & (d.ip == num[g] - 1) & (d.pc >= 5) & (d.med >= 5e6)]
        x = x[x.sym.isin(per_giorno[g]) & ~x.sym.isin(divisi.get(g, set()))]
        x = x[(x.l / x.pc - 1 <= -0.07) | x.sym.isin(oggi[g])]
        cand.append(x[["g", "sym", "o", "h", "l", "c", "v", "pc", "med"]])
    salva(pd.DataFrame(legame, columns=["g", "sym", "barre"]), D / f"legame_{mese}.parquet")
    salva(pd.concat(cand), D / f"cand_{mese}.parquet")


def mese_minuti(mese, giorni):
    c = pd.read_parquet(D / f"cand_{mese}.parquet")
    R = []
    for g in giorni:
        S = sorted(c.sym[c.g == g]) + ["IWM"]
        L = pagine("/v2/stocks/bars", S, dict(timeframe="5Min", start=utc(g, "09:30"), end=utc(g, "15:59"), adjustment="raw", feed="sip", asof=f"{g:%Y-%m-%d}"), "bars")
        d = pd.DataFrame([(s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for s, x in L], columns=["sym", "t", "o", "h", "l", "c", "v"])
        t = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York")
        d["m"] = (t.dt.hour * 60 + t.dt.minute).astype("int16"); d["g"] = g
        R.append(d.drop(columns="t"))
    salva(pd.concat(R), D / f"min_{mese}.parquet")


def mese_aste(mese, giorni, tutte):
    """Aste di chiusura dei titoli dei gruppi di A e B del giorno e di B del giorno di borsa prima (che esce oggi), più IWM."""
    c = pd.read_parquet(D / f"cand_{mese}.parquet"); b = pd.read_parquet(D / f"min_{mese}.parquet")
    prima_mese = D / f"aste_in_coda_{mese}.csv"
    R, coda = [], []
    i0 = tutte.index(giorni[0])
    precedenti = sorted(D.glob("aste_in_coda_*.csv"))
    precedenti = [f for f in precedenti if f.stem[-6:] < mese]
    if precedenti:
        coda = pd.read_csv(precedenti[-1], keep_default_na=False).sym.tolist()
    for g in giorni:
        i = tutte.index(g)
        nuovi, vecchi = stato_elenco(g, tutte[i - 1] if i else None)
        x, y = c[c.g == g], b[b.g == g]
        A, B = (gruppi(v, g, x, y, nuovi, vecchi) for v in "AB")          # tutti i titoli dei due gruppi, non solo i 10
        S = sorted(set(A.sym) | set(B.sym) | set(coda) | {"IWM"})
        L = pagine("/v2/stocks/auctions", S, dict(start=f"{g:%Y-%m-%d}T00:00:00Z", end=f"{g:%Y-%m-%d}T23:59:59Z", feed="sip", asof=f"{g:%Y-%m-%d}"), "auctions")
        for s, z in L:
            for a in z.get("c") or []:
                R.append((g, s, a.get("c"), a.get("p"), a.get("s"), a.get("x")))
        coda = sorted(set(B.sym))
    pd.DataFrame({"sym": coda}).to_csv(prima_mese, index=False)
    salva(pd.DataFrame(R, columns=["g", "sym", "cond", "p", "s", "x"]), D / f"aste_{mese}.parquet")


def main():
    lucchetto = open(D / "tmp" / "alpaca.lock", "w"); fcntl.flock(lucchetto, fcntl.LOCK_EX | fcntl.LOCK_NB)
    tutte = sedute()
    op = operazioni(); print("operazioni societarie", len(op), op.tipo.value_counts().to_dict(), flush=True)
    sp = op[op.tipo.isin(["forward_splits", "reverse_splits", "unit_splits", "stock_dividends"])]
    divisi = sp.groupby("giorno").sym.apply(set).to_dict()
    mesi = pd.Series(tutte).dt.strftime("%Y%m")
    visti = {}
    mancanti = D / "elenco_mancanti.txt"
    for mese in mesi.unique():
        giorni = [g for g, m in zip(tutte, mesi) if m == mese]
        while True:
            saltati = set(mancanti.read_text().split()) if mancanti.exists() else set()
            if all((D / "elenco" / f"{g:%Y%m%d}.txt").exists() or f"{g:%Y%m%d}" in saltati for g in giorni):
                break
            time.sleep(60)
        con_file = [g for g in giorni if leggi_elenco(g) is not None]
        if not (D / f"cand_{mese}.parquet").exists():
            mese_barre(mese, con_file, tutte, visti, divisi)
        else:
            for g in con_file:
                visti.update(leggi_elenco(g).drop_duplicates("sym", keep="last").set_index("sym").nome.to_dict())
        if not (D / f"min_{mese}.parquet").exists():
            mese_minuti(mese, con_file)
        if not (D / f"aste_{mese}.parquet").exists():
            mese_aste(mese, con_file, tutte)
        print("mese", mese, "candidati", len(pd.read_parquet(D / f"cand_{mese}.parquet")), flush=True)
    print("FINITO", flush=True)


if __name__ == "__main__":
    main()
