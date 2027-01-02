"""Copertura dei dati, senza rendimenti: giorni senza z per valuta e anno, giorni senza prezzo alle 9:00 di Londra per coppia e anno."""
import pandas as pd
from forex.ricerca.prova_056 import motore as M


def main():
    z, S, completi = M.segnali()
    mancano = z.isna().groupby(z.index.year).sum()
    mancano.to_csv(M.QUI / "copertura_z.csv")
    prep = M.prepara(M.TUTTE)
    v = pd.DataFrame({c: ~prep[c]["valido"] for c in M.TUTTE}, index=M.CAL).groupby(M.CAL.year).sum()
    v.to_csv(M.QUI / "copertura_9.csv")
    print("giorni", M.N, "paniere incompleto", int((completi < 10).sum()), "senza nessuna", int((completi <= 1).sum()))
    print("giorni senza z (massimo fra le valute) per anno", mancano.max(axis=1).to_dict())
    print("giorni senza z (mediana fra le valute) per anno", mancano.median(axis=1).to_dict())
    print("giorni senza prezzo alle 9 (media per coppia) per anno", v.mean(axis=1).round(1).to_dict())
    print("peggiori coppie alle 9", v.sum().sort_values(ascending=False).head(5).to_dict())
    print("segnali di coppia per anno", (S != 0).sum(axis=1).groupby(M.CAL.year).sum().to_dict())
    print("giorni con almeno un segnale su cento", round(100 * (S != 0).any(axis=1).mean(), 1))


if __name__ == "__main__":
    main()
