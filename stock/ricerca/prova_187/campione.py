"""Prova 187, controllo 2: 50 voci 1 a caso (seme 187) riscaricate dalla SEC (al massimo 3 richieste al secondo). Uso: python3 -m stock.ricerca.prova_187.campione"""
import glob, time
import numpy as np, pandas as pd, requests
from stock.ricerca import scarica_bilanci as SB
from stock.ricerca.prova_187 import gemelli as G


def main():
    B = G.documenti(parole=True); d = B.sort_values("acc").sample(50, random_state=187)
    doc = pd.read_parquet(G.DATI / "depositi_sec" / "depositi.parquet", columns=["acc", "cik", "documento", "form"]).query("form == '10-K'").drop_duplicates("acc").set_index("acc")
    nomi = pd.read_parquet(G.DATI / "depositi_sec" / "societa.parquet").drop_duplicates("cik").set_index("cik").nome
    s, R = requests.Session(), []
    for x in d.itertuples():
        time.sleep(0.4); pagina = SB.prendi(s, pd.Series(dict(cik=x.cik, acc=x.acc, documento=doc.documento[x.acc])))
        if pagina is None: R.append(dict(cik=x.cik, acc=x.acc, anno=x.t.year, parole=x.n, scaricato=False)); continue
        v = SB.parte(SB.testo(pagina), "B"); k, n = SB.conta(v)
        R.append(dict(cik=x.cik, societa=nomi.get(x.cik, ""), acc=x.acc, anno=x.t.year, parole=x.n, scaricato=True, parole_uguali=bool(k.tobytes() == x.parole), prime200=v.strip()[:200], ultime200=v.strip()[-200:]))
    R = pd.DataFrame(R); R.to_csv(G.RIS / "campione_voce1.csv", index=False)
    print("scaricati", int(R.scaricato.sum()), "parole uguali a quelle salvate", int(R.parole_uguali.fillna(False).sum()), "senza voce 1", int((R.parole == 0).sum()))
    T = B.assign(anno=B.t.dt.year, manca=B.n == 0).groupby("anno").manca.agg(["size", "sum", "mean"]); T.columns = ["documenti", "voce1_mancante", "quota"]; T.to_csv(G.RIS / "voci_mancanti.csv", float_format="%.4f"); print(T.round(3).to_string())


if __name__ == "__main__": main()
