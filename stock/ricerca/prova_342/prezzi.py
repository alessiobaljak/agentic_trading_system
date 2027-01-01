"""Prova 342: barre giornaliere grezze (per il minimo, regola 201) e aste ufficiali dei titoli dei casi, da Alpaca. Al massimo 15 richieste al minuto.
Si può interrompere e rifare: un file per blocco di simboli. Uso: python3 -m stock.ricerca.prova_342.prezzi [simboli in più]"""
import sys, time
import pandas as pd, requests
from stock.ricerca.prova_342.comune import D, QUI
from stock.ricerca.scarica_aste import scegli

BASE = "https://data.alpaca.markets/v2/stocks/"
PASSO = 4.1
_ultima = [0.0]


def chiedi(che, par):
    for k in range(60):
        time.sleep(max(0, _ultima[0] + PASSO - time.time())); _ultima[0] = time.time()
        try:
            r = requests.get(BASE + che, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def scarica(che, simboli):
    righe, tok = [], None
    while True:
        p = dict(symbols=",".join(simboli), start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, feed="sip")
        if che == "bars":
            p.update(timeframe="1Day", adjustment="raw")
        if tok:
            p["page_token"] = tok
        j = chiedi(che, p)
        for s, L in (j.get("bars" if che == "bars" else "auctions") or {}).items():
            for r in L:
                if che == "bars":
                    righe.append((s, r["t"][:10], r["o"], r["l"], r["c"]))
                else:
                    ap = scegli(r.get("o"))[0]; ch = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                    righe.append((s, r["d"], ap, ch))
        tok = j.get("next_page_token")
        if not tok:
            break
    return pd.DataFrame(righe, columns=["sim", "g", "o", "l", "c"] if che == "bars" else ["sim", "g", "ap", "ch"])


def main():
    C = pd.read_csv(QUI / "casi.csv")
    S = sorted(set(C.simbolo) | {"IWM"} | set(sys.argv[1:]))
    for che, per in (("bars", 100), ("auctions", 25)):
        c = D / che; c.mkdir(exist_ok=True)
        fatti = set()
        for f in c.glob("*.simboli"):
            fatti |= set(f.read_text().split())
        resto = [s for s in S if s not in fatti]
        for k in range(0, len(resto), per):
            blocco = resto[k:k + per]
            d = scarica(che, blocco)
            nome = f"{blocco[0]}_{len(blocco)}"
            d.to_parquet(c / f"{nome}.parquet"); (c / f"{nome}.simboli").write_text(" ".join(blocco))
            print(che, k + len(blocco), "su", len(resto), len(d), flush=True)
    print("fatto", flush=True)


if __name__ == "__main__":
    main()
