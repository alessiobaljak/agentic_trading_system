"""Prova 149: controllo dei dati (copertura dei simboli, campione dei legami, raggruppamenti). Nessun rendimento.
  python3 -B -W ignore -m stock.ricerca.prova_149.copertura"""
import gzip
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_149 import lega as L, scarica as SC

QUI = L.QUI
RIS = QUI / "risultati"


def flottante(cik) -> dict:
    """{anno di deposito: flottante massimo dichiarato quell'anno}"""
    j = json.load(gzip.open(L.DATI / "fatti" / f"{cik}.json.gz", "rt"))
    out = {}
    for x in j["dei"].get("EntityPublicFloat", []):
        a = int(x["filed"][:4])
        out[a] = max(out.get(a, 0), x["val"])
    return out


def main():
    s = SC.indice()
    s["cik"] = s["cik"].astype(int)
    soc = set(s.loc[s["sic"].isin(SC.SETTORI), "cik"])
    s = s[s["cik"].isin(soc) & s["form"].str.match("10-[KQ]")]
    ultimo = s.groupby("cik")["filed"].max()
    anni = s.assign(anno=s["filed"].str[:4].astype(int))[["cik", "anno"]].drop_duplicates()
    anni = anni[anni["anno"].between(2016, 2024)]
    leg = pd.read_csv(RIS / "legami.csv", dtype={"simbolo": str, "al": str, "dal": str}, keep_default_na=False)
    ok = leg[leg["confermato"] & ~leg["scartato_conteso"]]
    barre = {}
    for r in ok.itertuples():
        t = L.leggi_barre(r.simbolo, r.al)
        if t is not None:
            barre.setdefault(r.cik, set()).update(t.index.year)
    fl = {c: flottante(c) for c in anni["cik"].unique()}
    anni["flottante"] = [max(fl[c].get(a, 0), fl[c].get(a - 1, 0)) for c, a in zip(anni["cik"], anni["anno"])]
    anni["coperta"] = [a in barre.get(c, ()) for c, a in zip(anni["cik"], anni["anno"])]
    anni["uscita"] = [ultimo[c] < "20240101" for c in anni["cik"]]
    anni.to_csv(RIS / "copertura_societa_anno.csv", index=False)
    righe = []
    for soglia in (20e6, 75e6):
        d = anni[anni["flottante"] >= soglia]
        for nome, g in [("tutte", d), ("uscite", d[d["uscita"]]), ("rimaste", d[~d["uscita"]])] + [(str(a), g) for a, g in d.groupby("anno")]:
            righe.append({"flottante_minimo": int(soglia), "gruppo": nome, "societa_anno": len(g), "coperte": int(g["coperta"].sum()),
                          "quota": round(float(g["coperta"].mean()), 3)})
    c = pd.DataFrame(righe)
    c.to_csv(RIS / "copertura.csv", index=False)
    print(c[c["flottante_minimo"] == 20_000_000].to_string(index=False))
    manca = anni[(anni["flottante"] >= 20e6) & ~anni["coperta"]]["cik"].drop_duplicates()
    nomi = s.drop_duplicates("cik", keep="last").set_index("cik")["name"]
    pd.DataFrame({"cik": manca, "nome": [nomi[x] for x in manca]}).to_csv(RIS / "non_coperte.csv", index=False)
    ok.sample(60, random_state=149)[["cik", "simbolo", "nome_sec", "nome_fails", "come", "dal", "al", "confronti", "quota"]].to_csv(
        RIS / "campione_legami.csv", index=False)


if __name__ == "__main__":
    main()
