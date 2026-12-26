# Prova 193 (misura): la strategia della notte con le spese vere delle aste di Alpaca (scritta il 26/12/2026, prima del calcolo)
**Che cos'è**: una misura delle spese sulla 176 V2 già vista (2018-2024 e 2025-2026). Non sceglie niente e non conferma niente: dice se le spese vere mangiano il guadagno e con quanto capitale.

## Le condizioni vere, lette il 26/12/2026
* https://alpaca.markets/elite : ordini alle aste di apertura e chiusura «Not included» nel piano gratuito, «Included» nel piano Smart Router; «Minimum Net Deposit $30,000»; «All-in $0.0040 per share + Regulatory Fees».
* https://forum.alpaca.markets/t/considering-alpaca-elite-have-questions/18680 (risposta del personale, giugno 2026): per gli ordini alle aste serve il piano Smart Router, e la commissione vale per **tutti** gli ordini del conto.
* Non scritto: se è aperto a chi abita in Svizzera, se ammette frazioni di quota, se il conto demo simula il prezzo d'asta. Si contano azioni intere.

## Conto
Quello di `prova_176/conto_finale.py` (elenchi completi, prezzo peggiore, 25 per lato, azioni intere, prestito 3%, tassa SEC, contanti), più **0,0043 $ per azione per lato** (0,0040 di commissione, il resto per le piccole tasse per azione sulle vendite, arrotondate per eccesso) e, oltre a questo, 0,01% per lato di scarto.
Versioni: capitale 30.000 $ (riferimento), 50.000 $ e 100.000 $; leva 1 (riferimento) e 1,5. Debito a leva 1,5: la parte comprata è 0,75 volte il conto, quindi nessun debito.
Accanto: le stesse righe senza la commissione, e lo SPY degli stessi giorni.

## Lettura
A 30.000 $ e leva 1 la commissione è sopportabile se nei due periodi la strategia rende ancora più dello SPY con discesa non superiore. Si riporta quanti punti l'anno costa la commissione e quanti dollari l'anno.
