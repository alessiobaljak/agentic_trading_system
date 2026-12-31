"""Prova 271: ciò che manca, da Alpaca (solo dati, fino al 31/12/2024), al massimo 24 richieste al minuto.
  python3 -m stock.ricerca.prova_271.scarica mancanti   -> società grandi senza serie: simbolo dai moduli degli amministratori, barre raw e all; scrive dati/p271/extra.parquet e mappa.csv
  python3 -m stock.ricerca.prova_271.scarica aste       -> aste di apertura che non sono già in casa, per i titoli di dati/p271/servono.txt"""
import glob, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests

from stock.ricerca.prova_184.scarica import moduli

DATI = Path(__file__).resolve().parents[1] / "dati"; OUT = DATI / "p271"; FINE = "2024-12-31"; BASE = "https://data.alpaca.markets/"; _ultima = [0.0]


def chiedi(percorso, par):
    for k in range(60):
        time.sleep(max(0.0, 2.6 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try: r = requests.get(BASE + percorso, params=par, timeout=90)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(10); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def barre(sim, asof, agg):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(sim), timeframe="1Day", start="2016-01-01", end=FINE, limit=10000, adjustment=agg, feed="sip", asof=asof)
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p)
        for s, bb in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for b in bb]
        tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"]); d["g"] = pd.to_datetime(d.g); return d[(d.g <= FINE) & (d.v > 0)]


def mancanti():
    M = pd.read_parquet(OUT / "mesi.parquet"); con = set(M.cik.dropna().astype(int))
    nom = pd.read_parquet(OUT / "nomi.parquet")
    grandi = {}
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        t = Path(f).stem
        if t < "2016q1": continue
        k = pd.read_parquet(f, columns=["cik", "tag", "value", "uom", "form", "accettato"])
        k = k[(k.tag == "Assets") & (k.uom == "USD") & (k.value > 4e9) & k.form.str.match("10-[KQ]") & (k.accettato <= "2025-01-01")]
        for c, a in k.groupby("cik").accettato.min().items(): grandi.setdefault(int(c), a)
    m = moduli(); R = []
    B = pd.read_parquet(OUT / "barre.parquet", columns=["sim", "g"]); in_casa = set(B.sim.astype(str))
    for c in sorted(set(grandi) - con):
        x = m[(m.cik == c) & (m.data >= "2016-01-01")]
        if len(x) < 5: continue
        v = x.sim.value_counts(); s = v.index[0]
        if not re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", s) or v.iloc[0] < 5: continue
        y = x[x.sim == s].data
        R.append((c, s, y.min(), y.max(), s in in_casa, str(nom.name.get(c))))
    R = pd.DataFrame(R, columns=["cik", "sim", "da", "a", "in_casa", "nome"])
    # serie in casa: la società si attacca solo ai mesi senza società; nomi mai visti: si scaricano
    nuovi = sorted(set(R.sim[~R.in_casa]))
    print("società grandi senza serie", len(R), "simboli da scaricare", len(nuovi), flush=True)
    P = []
    for i in range(0, len(nuovi), 40):
        r, a = barre(nuovi[i:i + 40], "2016-02-01", "raw"), barre(nuovi[i:i + 40], "2016-02-01", "all")
        if len(r): P.append(r.merge(a[["sim", "g", "c"]].rename(columns={"c": "ca"}), on=["sim", "g"], how="left"))
    E = pd.concat(P, ignore_index=True) if P else pd.DataFrame(columns=["sim", "g", "o", "c", "v", "ca"])
    # chiusure all mancanti per titoli che potrebbero entrare fra le 500 (un posto entro 800 per valore)
    M["r"] = M[~M.fondo].groupby("m").cap.rank(ascending=False)
    senza = sorted(set(M.sim[(M.r <= 800) & M.ca.isna()]))
    print("senza all fra i primi 800", len(senza), " ".join(senza)[:400], flush=True)
    if senza:
        r = pd.read_parquet(OUT / "barre.parquet"); r = r[r.sim.isin(senza)].drop(columns="ca"); r["sim"] = r.sim.astype(str)
        a = pd.concat([barre(senza[i:i + 40], FINE, "all") for i in range(0, len(senza), 40)])
        E = pd.concat([E, r.merge(a[["sim", "g", "c"]].rename(columns={"c": "ca"}), on=["sim", "g"], how="left")], ignore_index=True)
    for k in ("o", "c", "v", "ca"): E[k] = E[k].astype("float32")
    E.to_parquet(OUT / "extra.parquet", index=False); R.to_csv(OUT / "mappa.csv", index=False)
    print("scaricati", E.sim.nunique(), "righe", len(E))


def aste():
    sim = (OUT / "servono.txt").read_text().split()
    cart = OUT / "aste"; cart.mkdir(exist_ok=True)
    ho = set()
    for f in [f for c in ("aste500", "aste1500", "p025bis/aste", "p271/aste") for f in glob.glob(str(DATI / c / "*.parquet"))]:
        d = pd.read_parquet(f); col = "sim" if "sim" in d else "simbolo"
        if len(d): ho |= set(d[col].unique())
    manca = sorted(set(sim) - ho)
    print("servono", len(sim), "da scaricare", len(manca), flush=True)
    vecchi = dict(pd.read_csv(OUT / "vecchi.csv")[["sim", "asof"]].itertuples(index=False, name=None))
    for s in [x for x in manca if x.endswith("~")]:                       # simbolo riusato: con il giorno di validità, uno alla volta
        R, tok = [], None
        while True:
            p = dict(symbols=s[:-1], start="2016-01-01", end=FINE + "T23:59:00Z", limit=10000, feed="sip", asof=vecchi[s])
            if tok: p["page_token"] = tok
            j = chiedi("v2/stocks/auctions", p)
            for L in (j.get("auctions") or {}).values():
                for r in L:
                    o = [x for x in (r.get("o") or []) if x.get("p", 0) > 0]
                    if o: R.append((s, r["d"], max(o, key=lambda z: z.get("s", 0))["p"]))
            tok = j.get("next_page_token")
            if not tok: break
        d = pd.DataFrame(R, columns=["sim", "g", "ap"]); d["g"] = pd.to_datetime(d.g); d[d.g <= FINE].to_parquet(cart / f"vecchio_{s[:-1]}.parquet"); print(s, len(d), flush=True)
    manca = [x for x in manca if not x.endswith("~")]
    for i in range(0, len(manca), 20):
        f = cart / f"{manca[i]}_{len(manca[i:i + 20])}.parquet"
        if f.exists(): continue
        R, tok = [], None
        while True:
            p = dict(symbols=",".join(manca[i:i + 20]), start="2016-01-01", end=FINE + "T23:59:00Z", limit=10000, feed="sip")
            if tok: p["page_token"] = tok
            j = chiedi("v2/stocks/auctions", p)
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    o = [x for x in (r.get("o") or []) if x.get("p", 0) > 0]
                    if o: R.append((s, r["d"], max(o, key=lambda z: z.get("s", 0))["p"]))
            tok = j.get("next_page_token")
            if not tok: break
        d = pd.DataFrame(R, columns=["sim", "g", "ap"]); d["g"] = pd.to_datetime(d.g); d[d.g <= FINE].to_parquet(f)
        print(i // 20 + 1, (len(manca) + 19) // 20, len(d), flush=True)


if __name__ == "__main__":
    {"mancanti": mancanti, "aste": aste}[sys.argv[1]]()
