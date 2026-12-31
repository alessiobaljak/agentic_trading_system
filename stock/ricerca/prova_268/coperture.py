"""Prova 268: quota coperta per ogni coppia fondo-cambio, con l'ultimo elenco depositato prima del secondo venerdì. Solo dati già in casa, nessun rendimento.
Uso: python3 -m stock.ricerca.prova_268.coperture  ->  coppie.csv"""
import pandas as pd
from stock.ricerca.prova_268 import abbina as a


def main():
    t = pd.read_parquet(a.P / "abbinati.parquet"); E = pd.read_csv(a.Q / "elenchi.csv", dtype={"periodo": str, "deposito": str}); R = []
    for anno in range(2016, 2025):
        for mese in (3, 6, 9, 12):
            ven2 = [g for g in pd.date_range(f"{anno}-{mese:02d}-01", periods=21) if g.weekday() == 4][1]
            for fondo in ("XBI", "XHB", "XOP", "XRT", "KRE", "XME"):
                e = E[(E.fondo == fondo) & (pd.to_datetime(E.deposito) < ven2)].sort_values(["deposito", "periodo"]).iloc[-1]
                x = t[(t.fondo == fondo) & (t.periodo == e.periodo) & (t.deposito == e.deposito)]
                R.append(dict(fondo=fondo, cambio=f"{anno}-{mese:02d}", periodo_elenco=e.periodo, depositato=e.deposito, titoli=len(x), senza_simbolo=int(x.col.isna().sum()),
                              quota=round(float(x.valore[x.col.notna()].sum() / x.valore.sum()), 4), senza_prezzo_precedente=bool(anno == 2016 and mese == 3)))
    r = pd.DataFrame(R); r["saltata"] = (r.quota < 0.90) | r.senza_prezzo_precedente; r.to_csv(a.Q / "coppie.csv", index=False)
    print("coppie", len(r), "| sotto 0,90:", int((r.quota < 0.90).sum()), "| saltate in tutto:", int(r.saltata.sum()), "| quota minima", r.quota.min(), "mediana", round(r.quota.median(), 4))
    print(r[r.quota < 0.90].groupby("fondo").size().to_dict()); print("titoli per elenco:", r.groupby("fondo").titoli.median().to_dict())


if __name__ == "__main__": main()
