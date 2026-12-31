"""Prova 287: prezzi d'asta di chiusura (e apertura) mancanti in casa per i giorni di possesso dei quinti estremi. Al massimo 18 richieste al minuto, solo lettura.
Riprende da dove era (un file per blocco). Uso: python3 -m stock.ricerca.prova_287.aste conta | scarica"""
import sys, time
import numpy as np, pandas as pd, requests
from stock.ricerca.prova_287 import prepara as P
from stock.ricerca.prova_284.scarica import in_casa
from stock.ricerca.scarica_aste import scegli

D = P.D


def servono():
    E = pd.read_parquet(D / "eventi.parquet")
    E = E[E.basso | E.alto]
    cal = P.calendario()
    R = [(r.simbolo, cal[j]) for r in E.itertuples() for j in range(r.iT - 3, r.iesce + 1) if j < len(cal)]
    return pd.DataFrame(R, columns=["sim", "g"]).drop_duplicates()


def mancanti():
    f = D / "da_chiedere.parquet"
    if f.exists():
        return pd.read_parquet(f)
    s = servono()
    casa = in_casa(s)
    m = s.merge(casa[["sim", "g"]], on=["sim", "g"], how="left", indicator=True)
    m = m[m._merge == "left_only"][["sim", "g"]].reset_index(drop=True)
    print("servono", len(s), "in casa", len(casa), "da chiedere", len(m), flush=True)
    casa.to_parquet(D / "aste_in_casa.parquet", index=False)
    m.to_parquet(f, index=False)
    return m


def scarica():
    m = mancanti()
    sett = m.g.dt.strftime("%G-%V")
    m["blocco"] = sett.map({w: k // 3 for k, w in enumerate(sorted(sett.unique()))})
    (D / "aste").mkdir(exist_ok=True)
    s = requests.Session()
    richieste, ultimo, t0 = 0, 0.0, time.time()
    B = list(m.groupby("blocco"))
    for n, (b, x) in enumerate(B):
        S = sorted(x.sim.unique())
        for k in range(0, len(S), 100):
            sim = S[k:k + 100]
            dest = D / "aste" / f"{b:04d}_{k // 100:02d}.parquet"
            if dest.exists():
                continue
            vuole = set(zip(x.sim, x.g))
            R, tok = [], None
            while sim:
                p = dict(symbols=",".join(sim), start=str(x.g.min().date()), end=str(x.g.max().date()) + "T23:59:00Z", limit=10000, feed="sip")
                if tok: p["page_token"] = tok
                time.sleep(max(0, 3.4 - (time.time() - ultimo)))
                ultimo = time.time()
                try:
                    r = s.get("https://data.alpaca.markets/v2/stocks/auctions", params=p, timeout=60)
                except requests.RequestException:
                    time.sleep(10); continue
                richieste += 1
                if r.status_code == 429 or r.status_code >= 500:
                    time.sleep(30); continue
                if r.status_code == 400 and "invalid symbol" in r.text:
                    cattivo = r.json()["message"].split(":")[-1].strip()
                    print("simbolo non accettato", cattivo, flush=True)
                    sim = [z for z in sim if z != cattivo]; tok = None; R = []; continue
                if r.status_code != 200:
                    raise RuntimeError(f"{r.status_code} {r.text[:200]}")
                j = r.json()
                for z, L in (j.get("auctions") or {}).items():
                    for u in L:
                        g = pd.Timestamp(u["d"])
                        if (z, g) in vuole:
                            R.append((z, g, scegli(u.get("o"))[0], scegli([v for v in (u.get("c") or []) if v["t"][:10] == u["d"]])[0]))
                tok = j.get("next_page_token")
                if not tok: break
            d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"])
            d["g"] = pd.to_datetime(d.g)
            d[d.g <= P.FINE].astype({"ap": "float64", "ch": "float64"}).to_parquet(dest)
        if n % 10 == 0:
            print(n + 1, "di", len(B), "blocchi, richieste", richieste, "secondi", round(time.time() - t0), flush=True)
    print("FINITO richieste", richieste)


if __name__ == "__main__":
    if sys.argv[1] == "conta":
        m = mancanti()
        w = m.g.dt.strftime("%G-%V")
        b = w.map({x: k // 3 for k, x in enumerate(sorted(w.unique()))})
        print("da chiedere", len(m), "blocchi da 100 simboli circa", int(np.ceil(m.groupby(b).sim.nunique() / 100).sum()))
    else:
        scarica()
