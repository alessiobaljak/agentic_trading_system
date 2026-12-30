"""Prova 221 fermata dal controllo dei dati: giudizi sui 50 depositi letti e righe delle versioni in varianti.csv. Nessun rendimento.
Uso (una volta sola): python3 -m stock.ricerca.prova_221.chiudi"""
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_221.prova import VERSIONI, registra, riga

QUI = Path(__file__).resolve().parent
SBAGLIATI = {34: "la frase è di S&P che alza il proprio giudizio sul credito della società", 41: "la società restringe le previsioni e alza solo il contributo di un prodotto (caso dubbio, contato sbagliato)"}

if __name__ == "__main__":
    assert not (QUI / "varianti.csv").exists()
    d = pd.read_csv(QUI / "controllo_depositi.csv")
    d["giusto"] = [0 if n in SBAGLIATI else 1 for n in d.n]; d["motivo"] = [SBAGLIATI.get(n, "la società alza le proprie previsioni") for n in d.n]
    d.to_csv(QUI / "controllo_depositi.csv", index=False)
    registra([riga(v, p, esito="fermata", note="non calcolata: nel 2020 123 eventi ammessi, sotto i 150 delle regole; nessun rendimento") for v, p in VERSIONI.items()])
    print("giusti", int(d.giusto.sum()), "su", len(d))
