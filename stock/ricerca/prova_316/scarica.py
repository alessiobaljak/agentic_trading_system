"""Archivi della Commissione elettorale (FEC), un file alla volta: tiene solo le colonne utili e cancella lo zip. Nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_316.scarica"""
import io, time, zipfile
from pathlib import Path
import pandas as pd, requests

P = Path(__file__).parent.parent / "dati" / "p316"
URL = "https://www.fec.gov/files/bulk-downloads/{anno}/{nome}{aa}.zip"
CICLI = range(2012, 2025, 2)
CM = "CMTE_ID CMTE_NM TRES_NM ST1 ST2 CITY ST ZIP DSGN CMTE_TP PTY FREQ ORG_TP CONNECTED_ORG_NM CAND_ID".split()
PAS = ("CMTE_ID AMNDT_IND RPT_TP PGI IMAGE_NUM TP ENTITY_TP NAME CITY STATE ZIP EMPLOYER OCCUPATION DT AMT OTHER_ID CAND_ID "
       "TRAN_ID FILE_NUM MEMO_CD MEMO_TEXT SUB_ID").split()


def scarica(anno, nome):
    z = P / f"{nome}{anno}.zip"
    with requests.get(URL.format(anno=anno, nome=nome, aa=str(anno)[2:]), stream=True, timeout=600, headers={"User-Agent": "ricerca-azioni"}) as r:
        r.raise_for_status()
        with open(z, "wb") as h:
            for pezzo in r.iter_content(1 << 20):
                h.write(pezzo)
    return z


def righe(z, colonne, tieni):
    with zipfile.ZipFile(z) as a:
        membro = max(a.infolist(), key=lambda i: i.file_size).filename
        with a.open(membro) as h:
            for pezzo in pd.read_csv(h, sep="|", names=colonne, usecols=tieni, dtype=str, keep_default_na=False, quoting=3,
                                     encoding="latin-1", chunksize=200000, index_col=False):
                yield pezzo


def main():
    P.mkdir(parents=True, exist_ok=True)
    for anno in CICLI:
        f = P / f"cm_{anno}.parquet"
        if not f.exists():
            z = scarica(anno, "cm")
            d = pd.concat(righe(z, CM, ["CMTE_ID", "CMTE_NM", "CMTE_TP", "ORG_TP", "CONNECTED_ORG_NM"]))
            d[d.ORG_TP == "C"].to_parquet(f, index=False); z.unlink(); time.sleep(3)
        g = P / f"pas2_{anno}.parquet"
        if not g.exists():
            comitati = set(pd.read_parquet(f).CMTE_ID)
            z = scarica(anno, "pas2"); mb = z.stat().st_size / 1e6; tipi = {}; T = []
            for x in righe(z, PAS, ["CMTE_ID", "TP", "DT", "AMT", "CAND_ID"]):
                x = x[x.CMTE_ID.isin(comitati)]
                for k, v in x.TP.value_counts().items(): tipi[k] = tipi.get(k, 0) + int(v)
                x = x[x.TP.isin(["24K", "24Z"]) & (x.CAND_ID != "")]
                x = x.assign(AMT=pd.to_numeric(x.AMT, errors="coerce"), DT=pd.to_datetime(x.DT, format="%m%d%Y", errors="coerce"))
                T.append(x[(x.AMT > 0) & x.DT.notna()][["CMTE_ID", "CAND_ID", "DT"]].drop_duplicates())
            d = pd.concat(T).drop_duplicates(); d.to_parquet(g, index=False, compression="zstd"); z.unlink()
            print(anno, "zip MB", round(mb), "righe tenute", len(d), "comitati", d.CMTE_ID.nunique(), "tipi", tipi, flush=True); time.sleep(3)


if __name__ == "__main__":
    main()
