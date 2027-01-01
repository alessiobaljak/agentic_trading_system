"""Prova 320: barre delle società fallite che mancano in barre_tutte.parquet. Simbolo dai moduli degli amministratori di quei mesi (e lo stesso con la Q), barre da Alpaca con `asof`.
Solo lettura, al massimo 20 richieste al minuto, solo fino al 31/12/2024.  Uso: python3 -m stock.ricerca.prova_320.buchi  ->  dati/p320/buchi.parquet"""
import time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_184.scarica import moduli

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p320"); URL = "https://data.alpaca.markets/v2/stocks/bars"; ULTIMA = [0.0]; PASSO = 3.1
FINE = pd.Timestamp("2024-12-31")


def chiedi(par):
    for k in range(20):
        time.sleep(max(0, PASSO - (time.time() - ULTIMA[0]))); ULTIMA[0] = time.time()
        try: r = requests.get(URL, params=par, timeout=90)
        except requests.RequestException: time.sleep(10); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5 + k); continue
        return {"errore": r.status_code}
    raise RuntimeError("troppi tentativi")


def barre(simbolo, asof, da, a, adj):
    R, tok = [], None
    while True:
        j = chiedi(dict(symbols=simbolo, timeframe="1Day", start=str(da.date()), end=str(min(a, FINE).date()), limit=10000, adjustment=adj, feed="sip", asof=str(asof.date()), **({"page_token": tok} if tok else {})))
        R += (j.get("bars") or {}).get(simbolo, []); tok = j.get("next_page_token")
        if not tok: return pd.DataFrame([(b["t"][:10], b["o"], b["c"], b["v"], b.get("vw") or b["c"]) for b in R], columns=["g", "o", "c", "v", "vw"])


def main():
    no = pd.read_parquet(D / "tmp" / "senza.parquet"); m = moduli(); R, fatti = [], []
    for i, r in enumerate(no.itertuples()):
        x = m[(m.cik == r.cik) & (m.data > r.giorno - pd.Timedelta(days=900)) & (m.data <= r.giorno + pd.Timedelta(days=90))]
        sim = [s for s in x.sim.value_counts().index[:2] if str(s).replace(".", "").isalpha() and len(str(s)) <= 5 and s not in ("NONE", "NA")]
        trovato = ""
        for s in sim:
            raw = barre(s, r.giorno, r.giorno - pd.Timedelta(days=60), r.giorno + pd.Timedelta(days=150), "raw"); raw = raw[raw.v > 0]
            prima = raw[(pd.to_datetime(raw.g) > r.giorno - pd.Timedelta(days=30)) & (pd.to_datetime(raw.g) <= r.giorno + pd.Timedelta(days=6))]
            if prima.empty: continue
            trovato = s
            if (raw.c.max() >= 3) and (raw.c * raw.v).max() >= 1e6:                    # solo chi può passare l'universo si scarica anche corretto
                tot = barre(s, r.giorno, r.giorno - pd.Timedelta(days=60), r.giorno + pd.Timedelta(days=150), "all")
                d = tot[["g", "o", "c"]].rename(columns={"o": "o_a", "c": "c_a"}).merge(raw[["g", "c", "v", "vw"]].rename(columns={"c": "c_r"}), on="g")
                R.append(d.assign(col=f"{s}~b{r.cik}", simbolo=s, cik=r.cik, giorno=r.giorno))
            break
        fatti.append((r.cik, r.giorno, ",".join(sim), trovato))
        if i % 40 == 0: print(i, "di", len(no), flush=True)
    b = pd.concat(R, ignore_index=True); b["data"] = pd.to_datetime(b.g); b["dollari"] = b.v * b.vw
    b[["col", "simbolo", "cik", "giorno", "data", "o_a", "c_a", "c_r", "dollari"]].to_parquet(D / "buchi.parquet", index=False)
    f = pd.DataFrame(fatti, columns=["cik", "giorno", "simboli", "trovato"]); f.to_csv(D / "buchi_esito.csv", index=False)
    print("casi", len(f), "con simbolo", int((f.simboli != "").sum()), "con barre", int((f.trovato != "").sum()), "salvati", b.col.nunique())


if __name__ == "__main__":
    main()
