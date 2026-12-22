"""Prova 144, DOPO il calcolo (non cambia niente): per gli eventi con simbolo solo dal documento, il nome che i «fails» danno a quel simbolo
nell'anno prima di D ha almeno una parola in comune con la società? Lancio: python3 -B -W ignore -m stock.ricerca.prova_144.controllo_solo_documento"""
import pandas as pd
from stock.ricerca.prova_144 import copertura as C


def main():
    t = pd.read_csv(C.QUI / "copertura_eventi.csv", keep_default_na=False)
    t = t[(t.unito != "") & (t.ftd == "") & (t.per_nome == "")]
    ftd = C.leggi_ftd()
    ftd = ftd[ftd.simbolo.isin(set(t.unito))]
    righe = []
    for r in t.itertuples():
        D = pd.Timestamp(r.data_D)
        g = ftd[(ftd.simbolo == r.unito) & (ftd.data <= D) & (ftd.data > D - pd.Timedelta(days=365))]
        nomi = sorted(g.nome.unique())
        comune = any(C.parole(r.societa) & C.parole(n) for n in nomi)
        righe.append((r.societa, r.unito, r.data_D, " | ".join(nomi[:2]), "" if not nomi else ("sì" if comune else "NO")))
    d = pd.DataFrame(righe, columns=["societa", "simbolo", "D", "nome_fails", "parola_in_comune"])
    d.to_csv(C.QUI / "risultati" / "solo_documento_nomi.csv", index=False)
    print(d.parola_in_comune.value_counts().to_dict())
    ops = {v: set(zip(o.simbolo, o.D)) for v in ("V1", "V6") for o in [pd.read_csv(C.QUI / "risultati" / f"operazioni_{v}.csv")]}
    for r in d[d.parola_in_comune == "NO"].itertuples():
        print(f"{r.simbolo:6s} {r.D} {r.societa[:40]:40s} | {r.nome_fails[:50]:50s} | V1={(r.simbolo, r.D) in ops['V1']} V6={(r.simbolo, r.D) in ops['V6']}")


if __name__ == "__main__":
    main()
