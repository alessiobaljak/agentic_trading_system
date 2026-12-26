"""Giudizi del controllo 1 (lettura delle 50 decisioni estratte a caso, seme 191). Scrive controllo1_50.csv."""
import pandas as pd
from pathlib import Path
ERRORI = {
    7: "farmaco non estratto (è sparsentan)", 13: "farmaco sbagliato: la data è della domanda su ADCETRIS, non TIVDAK (riconosciuto a memoria dal tipo di studio)",
    16: "farmaco non estratto (è selinexor)", 20: "farmaco sbagliato: repotrectinib, non docetaxel", 21: "tre farmaci diversi uniti in una decisione: il 17/8/2020 è di liso-cel, non CM-227",
    23: "farmaco sbagliato: il 1/9/2016 è di BLINCYTO, non romosozumab", 24: "farmaco sbagliato: «COVID-» non è un farmaco", 25: "farmaco sbagliato: «SIGNATURES» (è daxibotulinumtoxinA)",
    29: "farmaco sbagliato: «SIGNATURES» (è maralixibat)", 33: "farmaco sbagliato: «NEWSWIRE» (è arimoclomol)", 39: "farmaco sbagliato: «SIGNATURES» (è ensifentrine)",
    41: "due decisioni unite: il 26/3/2024 è di sotatercept, non KEYTRUDA", 43: "farmaco sbagliato: «cholesterol» (è evolocumab)", 46: "farmaco sbagliato: «PRIME» (è seladelpar)"}
NOTE = {3: "giusta la decisione finale, ma la storia contiene per errore la data di un altro farmaco (vestronidasi, 16/11/2017)",
        26: "giusta la decisione finale, ma la storia contiene una data che non è una decisione (1/1/2020)",
        40: "giusta la data finale, ma indicazioni diverse di KEYTRUDA unite in una sola decisione", 49: "farmaco = un componente di YOSPRALA, contato giusto"}
qui = Path(__file__).parent
c = pd.read_csv(qui.parent.parent / "dati" / "p191" / "campione50.csv")
c.insert(0, "n", range(1, 51)); c["giusta"] = ~c.n.isin(list(ERRORI)); c["motivo"] = c.n.map({**NOTE, **ERRORI}).fillna("")
c.drop(columns="brano").assign(brano=c.brano.str.split().str.join(" ")).to_csv(qui / "controllo1_50.csv", index=False)
print("giuste", int(c.giusta.sum()), "su 50 (servono 47)")
