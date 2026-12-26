# Misura 193: la strategia della notte con le spese vere delle aste di Alpaca (26/12/2026)
**In una riga**: la commissione per azione mangia circa 12 punti l'anno nel 2018-2024 e 10 nel 2025-2026. La lettura scritta prima è superata, ma nel 2025-2026 per mezzo punto; e **senza il 2020 e il 2021 la strategia rende meno dello SPY**.

| 30.000 $, leva 1, azioni intere, 0,01% di scarto per lato | 2018-2024 l'anno | discesa | 2025-2026 l'anno | discesa |
|---|---|---|---|---|
| SPY | 13,5% | −33,8% | 11,9% | −18,8% |
| Notte senza commissione | 31,5% | −8,5% | 22,9% | −10,5% |
| **Notte con 0,0043 $ per azione** | **19,3%** | **−10,2%** | **12,4%** | **−11,5%** |

* Anni con commissione: 2018 −6,0%, 2019 +1,3%, 2020 +84,7%, 2021 +43,0%, 2022 +9,3%, 2023 +9,7%, 2024 +14,1%, 2025 +17,5%, 2026 +6,6%. Senza il 2020 e il 2021: **5,4% l'anno contro 9,9% dello SPY** (`prova_194/prova.py`, ultima riga).
* In dollari: circa 2.900 $ l'anno nel 2018-2024 e 2.700 $ nel 2025-2026 su 30.000 $. Con 50.000 o 100.000 $ la percentuale non cambia: la commissione è per azione. A leva 1,5: 28,9%/−16,8% e 18,0%/−16,9%.
* **Perché così tanto**: il modello sceglie titoli da pochi dollari (metà sotto i 32 $), e 0,0043 $ per azione su un titolo da 6 $ sono lo 0,14% a notte fra andata e ritorno.
* **Lettura fissata**: superata nei due periodi (rende più dello SPY e scende meno). Il margine del 2025-2026 è però dentro il rumore.

## Le condizioni, da dove vengono
https://alpaca.markets/elite (deposito 30.000 $, 0,0040 $ per azione più le tasse, aste comprese solo in quel piano); https://forum.alpaca.markets/t/considering-alpaca-elite-have-questions/18680 (la commissione vale per tutti gli ordini del conto). **Non scritto da nessuna parte**: se è aperto a chi abita in Svizzera, se ammette frazioni di quota, se il conto demo simula il prezzo d'asta.

## Limiti
* Lo 0,01% di scarto oltre al prezzo ufficiale d'asta è una prudenza: ogni 0,01% per lato vale circa 5 punti l'anno. Se gli ordini si eseguono al prezzo ufficiale il conto migliora di altrettanto; se peggiorano di 0,02% peggiora di altrettanto.
* L'altro listino di Alpaca (0,0025 $ più le spese di borsa) non è stato contato: il costo della borsa per le aste non è nella pagina.
* Periodi già visti: misura, non conferma. Controllo nel codice: senza commissione la serie è identica a quella di `prova_176/conto_vero.py`.
Numeri: `risultati/tabella.csv`; codice: `misura.py`.
* **Corretto la sera del 26/12** (errori trovati dal revisore della 197: BHVN 3/10/2022 e società con due simboli): con commissione 19,1% e 12,4% invece di 19,3% e 12,4%; senza il 2020 e il 2021 5,1% invece di 5,4%. La conclusione non cambia; `risultati/tabella.csv` ha i numeri corretti.
