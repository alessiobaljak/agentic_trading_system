"""Prova 216: l'elenco dei casi, letti a mano nei documenti, scritto PRIMA dei prezzi. Uso: python3 -m stock.ricerca.prova_216.casi"""
import pandas as pd
from pathlib import Path
QUI = Path(__file__).resolve().parent
U = "https://www.sec.gov/Archives/edgar/data/"
# incluso: cik, nome, simbolo, accettazione (UTC, del primo documento con prezzo e soglia), documento, prezzo, soglia (minimo dell'intervallo), efficacia, nota
CASI = [
 (30831, "Dynasil", "DYSL", "2019-05-02T12:30:28Z", "8-K 0001144204-19-023127", 1.15, 8000, "2019-08-08", "Nasdaq; efficace il 7/8/2019 alle 17:01; intermediari trattati come gli intestatari"),
 (76321, "Parker Drilling", "PKD", "2019-09-10T20:48:32Z", "8-K 0000076321-19-000066", 30.00, 100, "2020-03-19", "NYSE; dal 21/10/2019 intervallo 5-100 (PRER14A), finale 50; via dal NYSE il 29/1/2020"),
 (1002135, "Westell", "WSTL", "2020-07-10T20:09:10Z", "8-K 0001002135-20-000029", 1.48, 1000, "2020-10-02", "Nasdaq; efficace il 1/10/2020 alle 17:01"),
 (768710, "Reliv", "RELV", "2020-10-19T13:55:14Z", "8-K 0001437749-20-021257", 3.75, 2000, "2020-12-22", "Nasdaq; titolo sospeso dal 22/12/2020"),
 (86115, "Safeguard Scientifics", "SFE", "2023-10-05T21:00:29Z", "8-K 0001104659-23-107243", 1.65, 50, "2024-01-12", "Nasdaq; intervallo 50-100, finale 100"),
 (1604738, "Ashford Inc.", "AINC", "2024-04-02T10:23:23Z", "8-K 0001604738-24-000027", 5.00, 10000, "2024-07-29", "NYSE American"),
 (806517, "Psychemedics", "PMD", "2024-08-12T20:24:25Z", "8-K 8.01 (allegato 99.1)", 2.35, 4000, "2024-12-04", "Nasdaq; intervallo 4000-6000, finale 5000; efficace il 3/12/2024 alle 17:01"),
]
# esclusi letti uno per uno
ESCLUSI = {
 54473: "Kansas City Life: primo documento e uscita dal Nasdaq nel 2015, prima del periodo",
 1303330: "China Housing & Land: primo documento con prezzo nel 2015, prima del periodo",
 1327603: "Vestin Realty II: il prezzo è il più alto fra medie di mercato, anche future",
 1359555: "Pendrell: prezzo = il maggiore fra 6,55 $ e la media dei 20 giorni prima dell'efficacia (media futura)",
 914712: "Steel Connect: prezzo «valore equo» alla data di efficacia, non fisso",
 718332: "Rave: prezzo «valore equo» alla data di efficacia, non fisso",
 931799: "GlyEco: prezzo = media di mercato futura",
 96793: "SunLink: riacquisto volontario in borsa, non un raggruppamento con pagamento obbligatorio",
 19149: "Champion Industries: fuori listino (Pink)", 95047: "Deer Valley: fuori listino", 1334740: "Utilicraft: fuori listino",
 1065860: "Lime Energy: fuori dal Nasdaq dal 31/8/2016, primo documento dopo", 919130: "Onstream: fuori listino", 879703: "Paybox: fuori listino",
 1685311: "Bagger Dave's: fuori listino", 1083243: "NZCH: fuori listino", 64463: "Mechanical Technology: fuori listino", 1468780: "Powin: fuori listino",
 1627811: "Mr. Amazing Loans: non quotata", 1135657: "Eco-Stim: fuori listino (Pink)", 1374328: "FitLife: fuori listino", 887151: "Capstone: fuori listino",
 1100778: "Rokk3r: fuori listino", 1063104: "Proteo: fuori listino", 1011452: "Medical Information Technology: non quotata", 18172: "A. M. Castle: fuori listino (OTCQX)",
 749038: "CCUR: fuori listino (OTCQB)", 1245791: "GI Dynamics: non quotata negli Stati Uniti", 949852: "Thanksgiving Coffee: non quotata", 1527383: "BankGuam: fuori listino",
 886835: "Superior Energy: non quotata", 1017655: "PAID: fuori listino (OTCQB)", 878802: "Quadrant 4: fuori listino", 911650: "Speed Commerce: fuori listino (Pink)",
 703329: "First Farmers & Merchants: non quotata", 1229146: "Surrey Bancorp: fuori listino, pagamento a scelta", 1573683: "Fantex: titoli non quotati in una borsa principale",
 1322439: "Eagle Bulk: il prezzo è un esempio ipotetico, non un prezzo fissato",
}
def main():
    R = [dict(cik=c, nome=n, incluso="si", simbolo=s, accettazione_utc=a, documento=d, prezzo=p, soglia=q, efficacia=e, nota=t, motivo="") for c, n, s, a, d, p, q, e, t in CASI]
    R += [dict(cik=c, nome=m.split(":")[0], incluso="no", motivo=m.split(": ", 1)[1]) for c, m in ESCLUSI.items()]
    fatti = {r["cik"] for r in R}
    D = QUI.parent / "dati" / "p216"
    c = pd.concat([pd.read_pickle(D / "cand.pkl"), pd.read_pickle(D / "cand_no.pkl")])
    for k, g in c[~c.cik.isin(fatti)].groupby("cik"):
        R.append(dict(cik=k, nome=g.nome.iloc[0].split(" (CIK")[0], incluso="no", motivo="la cifra trovata nel testo non è un pagamento in contanti a prezzo fisso per le frazioni (opzioni, chiusure, note; raggruppamento ordinario)"))
    pd.DataFrame(R).sort_values(["incluso", "accettazione_utc", "cik"], ascending=[False, True, True]).to_csv(QUI / "casi.csv", index=False)
    print("inclusi", len(CASI), "esclusi", len(R) - len(CASI))
if __name__ == "__main__": main()
