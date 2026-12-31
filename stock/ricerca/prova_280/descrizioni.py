"""Prova 280: il nome scritto dalla SEC per ogni CUSIP (serve a riconoscere fondi, privilegiate, warrant). Uso: python3 -m stock.ricerca.prova_280.descrizioni"""
import io, zipfile
import pandas as pd
from stock.ricerca.prova_280.scarica import prendi, indirizzi
from stock.ricerca.prova_280.comune import C


def main():
    U = indirizzi(); nomi = {}
    voluti = [f"{a}{m:02d}{h}" for a in range(2016, 2025) for m in range(1, 13) for h in "ab" if not (a == 2024 and m == 12)]
    for k in voluti:
        z = zipfile.ZipFile(io.BytesIO(prendi(U[k])))
        for x in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]:
            p = x.split("|")
            if len(p) >= 6 and p[0].isdigit():
                nomi[p[1]] = p[4]
    pd.DataFrame(sorted(nomi.items()), columns=["cusip", "nome"]).to_parquet(C / "nomi_cusip.parquet", index=False, compression="zstd")
    print("CUSIP", len(nomi))


if __name__ == "__main__":
    main()
