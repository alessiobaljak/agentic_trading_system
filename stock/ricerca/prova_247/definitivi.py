"""Per gli accordi di cui il primo brano era una proposta: il primo modulo 425 (o 8-K) delle societa' col rapporto dell'accordo firmato, nella finestra indicata."""
import json, re
import pandas as pd
from stock.ricerca.prova_247 import documenti as C
# nome nell'indice, da, a, rapporto, contanti, simbolo presa, simbolo chi compra
CASI = [("Cheniere Energy Partners LP Hold|CHENIERE ENERGY INC", "2018-06-18", "2018-07-10", "0.4750", 0, "CQH", "LNG"),
        ("Noble Midstream", "2021-03-04", "2021-03-12", "0.1393", 0, "NBLX", "CVX"),
        ("SPECTRA ENERGY PARTNERS", "2018-08-23", "2018-09-05", "1.111", 0, "SEP", "ENB"),
        ("ENBRIDGE ENERGY PARTNERS|ENBRIDGE ENERGY CO", "2018-09-17", "2018-09-30", "0.3350|0.335", 0, "EEP", "ENB"),
        ("ENBRIDGE ENERGY MANAGEMENT|ENBRIDGE ENERGY CO", "2018-09-17", "2018-09-30", "0.3350|0.335", 0, "EEQ", "ENB"),
        ("Euronav", "2022-07-10", "2022-07-20", "1.45", 0, "EURN", "FRO"),
        ("TC PIPELINES", "2020-12-14", "2020-12-20", "0.70|0.7000", 0, "TCP", "TRP"),
        ("Liberty Broadband Corp|CHARTER COMMUNICATIONS", "2024-11-12", "2024-11-20", "0.236|0.2360", 0, "LBRDA", "CHTR"),
        ("SOLARCITY", "2016-08-01", "2016-08-05", "0.110|0.11", 0, "SCTY", "TSLA"),
        ("TerraForm Power", "2020-03-16", "2020-03-25", "0.381|0.47", 0, "TERP", "BEP")]
def main():
    I = pd.read_parquet(C.D / "indice.parquet"); I = I[I.form == "425"]; out = []
    for nome, da, a, rap, cont, p, c in CASI:
        x = I[I.nome.str.match(nome, case=False) & (I.data >= da) & (I.data <= a)].drop_duplicates("acc").sort_values(["data", "acc"]); trovato = None
        for r in x.head(5).itertuples():
            t = C.prendi(r.file); z = C.netto(t[t.find("</SEC-HEADER>"):]); m = re.search(r"(?<![\d.])(" + rap.replace(".", r"\.") + r")(?![\d])", z)
            if m: trovato = dict(sim=p, simc=c, rapporto=float(m.group(1)), contanti=cont, acc=re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", t).group(1), file=r.file, brano=z[max(0, m.start() - 250): m.end() + 150]); break
        print(p, len(x), (trovato["acc"], trovato["rapporto"]) if trovato else "NON TROVATO"); out += [trovato] if trovato else []
    (C.D / "definitivi.json").write_text(json.dumps(out))
if __name__ == "__main__": main()
