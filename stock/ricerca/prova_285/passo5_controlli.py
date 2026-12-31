"""Prova 285, controlli sui dati prima di ogni rendimento: perché gli eventi che passano sono usciti dalla borsa e quali salti di prezzo restano."""
import gzip, json
import numpy as np, pandas as pd
from stock.ricerca.prova_285 import conto as C


def main():
    ordini, fix = C.carica()
    op = json.loads((C.D / "operazioni_societarie.json").read_text())
    righe, salti = [], []
    for o in ordini:
        T, s = o["T"], o["sim"]
        i, fine = o["i"], min(o["i"] + 251, C.N - 1)
        m = pd.Series(T["c"][i - 1: min(fine, T["ultimo"]) + 1]).pct_change()
        for k, z in m[(m > 1.0) | (m < -0.6)].items():
            d = i - 1 + k
            salti.append((s, str(C.K[d].date()), round(float(z), 2), round(float(T["r"][d] / T["r"][d - 1] - 1), 2)))
        r = dict(sim=s, cik=o["cik"], anno=C.K[i].year, entro_tenuta=bool(T["ultimo"] < i + 251 and T["ultimo"] < C.N - 1), uscito=bool(T["ultimo"] < C.N - 1))
        if r["uscito"]:
            u = C.K[T["ultimo"]]
            vicino = lambda g: abs((pd.Timestamp(g) - u).days) <= 15
            motivo = ""
            for tipo, chiave, nome in (("cash_mergers", "acquiree_symbol", "comprata in contanti"), ("stock_mergers", "acquiree_symbol", "comprata con azioni"),
                                       ("stock_and_cash_mergers", "acquiree_symbol", "comprata in contanti e azioni")):
                if any(x.get(chiave) == s and vicino(x["effective_date"]) for x in op.get(tipo, [])):
                    motivo = nome
            if not motivo and any(x.get("old_symbol") == s and vicino(x["process_date"]) for x in op.get("name_changes", [])):
                motivo = "cambio di simbolo (serie forse troncata)"
            if not motivo:
                j = json.loads(gzip.decompress((C.D / "sec" / f"{o['cik']}.json.gz").read_bytes()))
                voci = " ".join(x[4] for x in j["depositi"] if -200 <= (pd.Timestamp(x[2]) - u).days <= 30)
                motivo = ("fallimento (8-K 1.03)" if "1.03" in voci else "cambio di controllo (8-K 5.01)" if "5.01" in voci else
                          "regole di quotazione (8-K 3.01)" if "3.01" in voci else "non noto")
            r.update(ultimo=str(u.date()), motivo=motivo, prezzo_ultimo=round(float(T["r"][T["ultimo"]]), 2), offerta=T["offerta"] is not None)
        righe.append(r)
    t = pd.DataFrame(righe)
    t.to_csv(C.D / "uscite.csv", index=False)
    u = t[t.uscito]
    print("passano", len(t), "| usciti entro 2024", len(u), "| entro la tenuta di 252 sedute", int(t.entro_tenuta.sum()))
    print("motivi (tutti)", u.motivo.value_counts().to_dict())
    print("motivi (entro la tenuta)", u[u.entro_tenuta].motivo.value_counts().to_dict())
    print("correzioni di prezzo", len(fix), fix[:12])
    print("salti oltre +100% o -60% nella tenuta:", len(salti))
    for x in salti:
        print(x)
    senza = sum(int((~o["T"]["a_ap"][o["i"]])) for o in ordini)
    print("entrate senza asta", senza)


if __name__ == "__main__":
    main()
