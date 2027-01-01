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
## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Universo**: prima le 100 del metodo fra tutte le monete, poi solo quelle con la serie. Conteggi rifatti, uguali (mediana del 2021: 31,5).
2. **183 chiusure**: tutti i giorni da d−183 a d−1 con chiusura e volume sopra zero. Se il lunedì la moneta non scambia si salta, senza sostituta.
3. **Valore che manca il sabato** (buchi in BSV e LPT; serie finite: XTZ 28 aprile 2022, DOT 3 giugno 2022, BSV 7 agosto 2023, ANT 7 novembre 2024): la moneta è fuori quella settimana, senza riportare il valore vecchio; se era in posizione si chiude il lunedì a mercato.
4. **Primi 180 giorni**: dal primo valore della serie in casa, anche se è il 1° gennaio 2018, dove la serie è tagliata.
5. **Classifiche e parità**: posizioni in ordine crescente fra le sole ammesse, valori a 12 decimali, a parità il primo in ordine alfabetico del contratto ha la posizione più bassa. B usa le stesse monete ammesse di A. Terzo = n diviso 3 per difetto; sotto 5 per lato si resta in contanti.
6. **C e Bitcoin**: la vendita di Bitcoin vale quanto le comprate davvero aperte, in giù a 0,001. Se Bitcoin è fra le comprate si tiene una sola posizione netta, con spese e funding sul netto.
7. **200 classifiche a caso**: per ogni versione, ogni settimana si mescola il segnale fra le ammesse (seme 350), stessi posti e stesse spese; in C il Bitcoin venduto resta.
8. **Senza Bitcoin ed Ether**: restano nella classifica e nella regressione ma non si operano; la loro quota resta in contanti.
9. **Un giorno di ritardo in più**: solo g usa d−3; r4 e r26 uguali.
10. **Lati da soli**: ogni lato con il suo 50% e un conto composto suo.
11. **2018-2020**: dal 2 luglio 2018 (primo lunedì con almeno 20 monete), come da metodo.
