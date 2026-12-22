"""Prova 144: controlli sulle operazioni DOPO il calcolo (descrittivi: non cambiano niente). Salti raw/all durante la tenuta, quota di
società veicolo (prezzo grezzo in D fra 9,5 e 11,5 $ o «acquisition» nel nome), confronto V1 − C1 per anno.
Lancio: python3 -B -W ignore -m stock.ricerca.prova_144.controllo_dopo"""
import numpy as np
import pandas as pd
from stock.ricerca.prova_144 import eventi as EV

QUI = EV.QUI


def main():
    cal = EV.P70.calendario()
    ev = {(e["cik"], cal[e["D"]].date().isoformat()): e for e in EV.prepara(cal)}
    for v in ("V1", "V6"):
        o = pd.read_csv(QUI / "risultati" / f"operazioni_{v}.csv")
        spac, salti = [], []
        for r in o.itertuples():
            e = ev[(r.cik, r.D)]
            sy = EV.P70.riempi(e["sym"])
            spac.append(9.5 <= sy["Cr"][e["D"]] <= 11.5 or "acquisition" in r.societa.lower())
            pos = sy["pos"][(sy["pos"] >= e["D"] + 6) & (sy["pos"] <= cal.searchsorted(pd.Timestamp(r.uscita)))]
            k = sy["Cr"][pos] / sy["C"][pos]
            if len(k) > 1 and np.abs(k[1:] / k[:-1] - 1).max() > 0.2:
                salti.append((r.simbolo, r.ingresso, round(r.resa, 3)))
        spac = np.array(spac)
        print(v, f"veicoli {spac.sum()} su {len(o)} ({spac.mean():.0%}); resa media veicoli {o.resa[spac].mean():+.4f} (mediana {o.resa[spac].median():+.4f}), altri {o.resa[~spac].mean():+.4f} (mediana {o.resa[~spac].median():+.4f})")
        print(v, "salti raw/all oltre 20% nella tenuta:", len(salti), salti[:10])
        print(v, "quota veicoli per anno:", {a: round(float(spac[o.ingresso.str[:4] == a].mean()), 2) for a in sorted(o.ingresso.str[:4].unique())})
    d = pd.read_csv(QUI / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    g = (1 + d).groupby(d.index.year).prod() - 1
    print((g * 100).round(1).to_string())
    print("V1-C1 medio annuo (punti)", round(float((d.V1 - d["C1_accordi_in_contanti"]).mean() * 252 * 100), 2))


if __name__ == "__main__":
    main()


def solo_documento():
    """Operazioni il cui simbolo viene SOLO dal prefisso del documento (nessuna conferma di nome o di «fails»)."""
    t = pd.read_csv(QUI.parent / "prova_144" / "copertura_eventi.csv", keep_default_na=False)
    nomi = pd.read_csv(QUI.parent / "dati" / "titoli_alpaca.csv", dtype=str, keep_default_na=False)
    nomi = dict(zip(nomi.simbolo, nomi.nome))
    solo = t[(t.unito != "") & (t.ftd == "") & (t.per_nome == "")]
    chiavi = set(zip(solo.cik, solo.data_D))
    print("eventi con simbolo solo dal documento:", len(solo), "su", int((t.unito != "").sum()))
    for v in ("V1", "V6"):
        o = pd.read_csv(QUI / "risultati" / f"operazioni_{v}.csv")
        x = o[[(c, d) in chiavi for c, d in zip(o.cik, o.D)]].copy()
        print(v, "operazioni", len(x), "su", len(o), f"resa media {x.resa.mean():+.4f} somma delle rese x 3% del conto {x.resa.sum() * 0.028:+.4f}")
        x["nome_alpaca"] = x.simbolo.map(nomi).fillna("").str[:45]
        x[["societa", "simbolo", "D", "resa", "nome_alpaca"]].to_csv(QUI / "risultati" / f"solo_documento_{v}.csv", index=False)


if __name__ == "__main__":
    solo_documento()
