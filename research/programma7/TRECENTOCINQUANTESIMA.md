# Prova 350 — chi è in guadagno contro chi è in perdita, fra le monete (idea 404)

Scritta da strategy-scout il 1° gennaio 2027, giro delle 20:20, prima di ogni calcolo di rendimento. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
Grinblatt e Han, «Prospect theory, mental accounting, and momentum», Journal of Financial Economics 78, 2005: chi è in guadagno vende presto e frena la salita, chi è in perdita aspetta e frena la discesa; il prezzo si adegua dopo. Quindi le monete con i possessori in **guadagno** dovrebbero rendere più di quelle con i possessori in perdita.
Il dato è il costo medio vero di chi tiene la moneta, letto sulla catena (ultimo prezzo a cui ogni moneta si è mossa), non stimato dai volumi. Chi paga: chi vende perché è in guadagno.

## Parenti (solo nomi) e domanda diversa
Idea 280 (prezzo contro il costo medio dei compratori), prova 143 (momento dei settori, stessa coppia di autori in un altro studio), prova 116 (valore misurato con gli utenti). Qui il segnale è il guadagno non realizzato sulla catena, ripulito dal rendimento passato.

## Dati e disponibilità
* `lettori.coinmetrics("valore_al_costo", nome)`, colonna `CapMVRVCur` (valore di mercato diviso valore al costo). Il valore del giorno d **si usa dalle 00:00 di d+2**: il lunedì si usa quello del sabato.
* `lettori.giornaliere()`, `lettori.ore`, `lettori.funding`. Niente da scaricare.
* Riserva da dichiarare: Coin Metrics può ricalcolare la storia; la scelta delle monete coperte è di oggi.

## Universo
Le 100 del metodo, ristrette alle monete con la serie. Nomi: quelli di `contratti_coinmetrics("valore_al_costo")`; fuori stabili, copie e oro (usdt, usdc, busd, dai, pax, gusd, husd, sai, usdk, paxg, xaut, wbtc, weth, renbtc, hbtc). Fra i nomi con la coda `_eth` o `_trx` si tengono solo `matic_eth`, `pol_eth`, `lrc_eth`, `shib_eth` (gli altri sono il gettone vecchio). Contratto: sigla più `USDT`, poi con `1000` davanti.
I primi 180 giorni di ogni serie non si usano (valori impossibili). Servono 183 chiusure giornaliere di fila fino a d−1.

## Segnale
Guadagno non realizzato g = 1 − 1/`CapMVRVCur`. Ogni lunedì, fra le monete ammesse: r4 = chiusura(d−1)/chiusura(d−29) − 1, r26 = chiusura(d−1)/chiusura(d−183) − 1. Si regredisce la posizione in classifica di g sulle posizioni di r4 e r26 (con costante, minimi quadrati, quella settimana sola). Il **residuo** è il segnale.

## Ordini: entrata, uscita, tipo di ordine, spese
Lunedì all'apertura delle 00:00, a mercato; si tiene una settimana e si scambia la differenza. Spese del metodo, funding vero.

## Quote, posti, copertura
Terzi per difetto, almeno 5 per lato: compro il terzo più alto, vendo il terzo più basso, 50% del conto per lato, pesi uguali. (Terzi e non quinti perché le monete coperte sono poche.)

## Versioni
* **A (principale)**: sul residuo, due lati.
* **B**: su g grezzo (senza togliere il rendimento passato), due lati.
* **C**: solo il lato comprato di A (50% del conto), con Bitcoin venduto per lo stesso valore.

## Casi contati (solo conteggi, 2021-2024)
55 serie con un contratto. Monete ammesse per settimana (mediana): 31, 32, 29, 19 nel 2021, 2022, 2023, 2024 (minimo 15). Settimane con almeno 5 per lato: tutte. Posti (due lati): 996, 1.110, 944, 646; C la metà.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
Lati da soli; netto senza i cinque giorni migliori; entrata un'ora più tardi; dato usato con un giorno di ritardo in più; 200 classifiche a caso (seme 350); netto senza Bitcoin ed Ether.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, parte 1, punto 12.

## Che cosa la farebbe fallire
Il costo sulla catena non è il costo di chi scambia (monete ferme, borse, contratti); nelle crypto l'effetto va al contrario (chi è molto in guadagno è caro e scende); poche monete, quindi molto rumore.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio. 
## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
