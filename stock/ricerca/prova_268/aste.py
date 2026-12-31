"""Prova 268: prezzi delle aste di chiusura (Alpaca, sola lettura, al massimo 14 richieste al minuto). Nei cambi veri il lunedì e il venerdì per tutti i titoli (servono al rimescolato),
il resto solo per i titoli scelti. Uso: python3 -m stock.ricerca.prova_268.aste  ->  dati/p268/aste.parquet (col, data, ch)"""
import pickle, time
import pandas as pd
from stock.ricerca.prova_268 import abbina as a
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.scarica_opzioni import chiedi

F = a.P / "aste.parquet"; FATTI = a.P / "aste_fatte.csv"


def richieste(S):
    """{data: insieme di serie}"""
    R = {}
    for e in S["eventi"]:
        scelti = set(e["compre"] + e["vendite"]); base = set(e["adv"]) if e["vero"] else scelti
        for g in (e["lun"], e["v3"]): R.setdefault(g, set()).update(base)
        if e["vero"]:
            for g in (e["mer"], e["v3p"]): R.setdefault(g, set()).update(scelti)
    return R


def main():
    S = pickle.load(open(a.P / "segnali.pkl", "rb")); sim = S["sim"]; R = richieste(S)
    fatti = set(FATTI.read_text().split()) if FATTI.exists() else set(); t0 = time.time()
    for n, (g, cols) in enumerate(sorted(R.items())):
        giorno = f"{g:%Y-%m-%d}"
        if giorno in fatti: continue
        gruppi = {}
        for c in sorted(cols):
            asof = c.split("~x")[1] if "~x" in c else ""
            gruppi.setdefault(asof, {}).setdefault(sim[c], []).append(c)
        righe = []
        for asof, mp in gruppi.items():
            simboli = sorted(mp)
            for i in range(0, len(simboli), 100):
                tok = None
                while True:
                    par = dict(symbols=",".join(simboli[i:i + 100]), start=giorno, end=giorno + "T23:59:00Z", limit=10000, feed="sip", **({"asof": asof} if asof else {}), **({"page_token": tok} if tok else {}))
                    j = chiedi("v2/stocks/auctions", par); time.sleep(4.3)
                    for s, L in (j.get("auctions") or {}).items():
                        for r in L:
                            if r["d"] != giorno: continue
                            p = scegli([x for x in (r.get("c") or []) if x["t"][:10] == giorno])[0]
                            if p: righe += [(c, g, p) for c in mp.get(s, ())]
                    tok = j.get("next_page_token")
                    if not tok: break
        e = pd.DataFrame(righe, columns=["col", "data", "ch"])
        if F.exists(): e = pd.concat([pd.read_parquet(F), e], ignore_index=True).drop_duplicates(["col", "data"])
        e.to_parquet(F); fatti.add(giorno); FATTI.write_text("\n".join(sorted(fatti)))
        if n % 20 == 0: print(n, "di", len(R), "date,", round(time.time() - t0), "secondi", flush=True)
    d = pd.read_parquet(F)
    chiesti = sum(map(len, R.values())); print("fatto: prezzi d'asta", len(d), "su", chiesti, "chiesti")


if __name__ == "__main__": main()
