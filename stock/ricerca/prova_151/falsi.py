"""Prova 151, CORREZIONE FATTA DOPO aver visto i primi rendimenti (richiesta della sessione principale): salti d'apertura falsi e titoli
contati due volte. Scrive risultati/eventi_falsi.csv, che prova.carica() toglie. La scelta usa solo operazioni societarie e il confronto
con Yahoo (risultati/salti_grandi.csv, dati/az.txt), non i rendimenti. Lancio: python3 -W ignore -m stock.ricerca.prova_151.falsi
"""
import pandas as pd

from stock.ricerca.prova_151 import scarica as sc

FALSI = [
    ("2022-10-04", "BHVN", "scorporo (acquisto di Pfizer): Yahoo +6,7% contro -95,2%"),
    ("2017-12-05", "DLPH", "scorporo di Delphi Technologies registrato come raggruppamento: il simbolo passa a un'altra societa'"),
    ("2019-04-09", "NVS", "scorporo di Alcon: Yahoo -0,4% contro -82,1%"),
    ("2016-11-01", "AA", "scorporo di Arconic: Yahoo -3,9% contro -74,4%"),
    ("2020-07-01", "IAC", "scorporo di Match"),
    ("2020-07-01", "PPLI", "scorporo di Match (stessa serie di IAC): Yahoo -2,7% contro -68,2%"),
    ("2018-11-13", "EQT", "scorporo di Equitrans: Yahoo +0,2% contro -56,4%"),
    ("2018-06-01", "TNL", "scorporo di Wyndham Hotels: Yahoo +3,5% contro -53,3%"),
    ("2017-03-21", "DB", "diritti di sottoscrizione registrati come raggruppamento 2->1: Yahoo +7,9% contro -51,8%"),
    ("2017-02-14", "BTI", "cambio del rapporto del certificato estero (1:2): Yahoo -0,2% contro -49,9%"),
    ("2016-04-08", "UA", "dividendo in azioni di classe C: Yahoo +0,1% contro -47,3%"),
    ("2018-11-27", "TRI", "rimborso di capitale con raggruppamento: Yahoo +0,6% contro -8,7%"),
    ("2022-07-19", "GSK", "scorporo di Haleon con raggruppamento: prezzo vero fermo (rapporto 1,000) contro -20,0%"),
    ("2017-01-03", "XRX", "scorporo di Conduent: salto rettificato a rovescio (+13,6%)"),
]


def main():
    e = pd.read_csv(sc.DATI / "eventi.csv.gz", parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
    righe = []
    for d, s, motivo in FALSI:
        r = e[(e["data"] == d) & (e["simbolo"] == s)]
        assert len(r) >= 1, (d, s)
        righe += [(d, x.col, s, round(x.salto, 4), bool(x.modulo), "salto falso", motivo) for x in r.itertuples()]
    via = {(r[0], r[1]) for r in righe}
    resto = e[[(str(d.date()), c) not in via for d, c in zip(e["data"], e["col"])]].sort_values(["data", "rango"])
    for x in resto[resto.duplicated(["data", "o_r", "c_r", "c_r_prima"])].itertuples():
        righe.append((str(x.data.date()), x.col, x.simbolo, round(x.salto, 4), bool(x.modulo), "doppione",
                      "stessa serie di prezzi sotto due simboli nello stesso giorno: resta quello con piu' scambi"))
    f = pd.DataFrame(righe, columns=["data", "col", "simbolo", "salto", "modulo", "tipo", "motivo"])
    f.to_csv(sc.QUI / "risultati" / "eventi_falsi.csv", index=False)
    print(f["tipo"].value_counts().to_dict())


if __name__ == "__main__":
    main()
