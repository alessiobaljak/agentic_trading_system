# Prova 056: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 08:43 UTC, prima di scrivere il programma e prima di ogni rendimento.

## Segnale
1. Giorni del segnale: quelli di `calendario()` (2016-2024). Il 2015 (giorni lun-ven senza 25 dicembre e 1° gennaio) serve solo a dare storia: nessun segnale del 2015 si scambia.
2. «Ultimo prezzo prima delle 16:00»: chiusura dell'ultimo minuto che comincia fra le 15:30 e le 15:59 di New York della data.
3. Variazione del giorno: contro il giorno di calendario precedente. Se manca il prezzo di oggi o di quel giorno, la valuta non ha variazione né z (non si torna più indietro).
4. Paniere di USD EUR GBP JPY CHF AUD NZD CAD SEK NOK: media di quelle che quel giorno hanno la variazione (il dollaro l'ha sempre). Il numero di giorni con paniere incompleto si riporta.
5. «60 giorni prima di oggi»: i 60 giorni di calendario precedenti, oggi escluso; almeno 40 valori di r; deviazione standard campionaria; z = r / deviazione (senza togliere la media).
6. La coppia ha segnale solo se entrambe le valute hanno z.

## Entrata, uscita, scadenze
7. «Quinto (primo, ventesimo) giorno di calendario»: giorni di `calendario()` (giorni di scambio), come per l'entrata; non giorni civili.
8. Prezzo alle 9:00 di Londra: apertura del primo minuto che comincia fra le 9:00 e le 9:04. Se non c'è, il segnale è ignorato per intero (né entrata, né spostamento, né inversione).
9. Uscita: primo minuto dalle 9:00 di Londra del giorno di scadenza in avanti.
10. Coppia aperta: conta lo stato alle 9:00 del giorno dell'entrata. Se la scadenza è proprio quel giorno e il segnale è nello stesso verso, la scadenza si sposta (non si chiude e riapre). Nuova scadenza = quinto giorno di calendario dopo il giorno in cui il segnale sarebbe entrato.
11. Fine 2024: tutto si chiude alle 9:00 di Londra del 31 dicembre 2024 (primo prezzo dopo; se non c'è, l'ultimo prima); quel giorno non si apre niente.

## Quote
12. Conto = conto alla chiusura del giorno prima (10.000 $ più i guadagni, composto). Posizione nuova = quota × conto. Il totale aperto è la somma dei valori in dollari delle posizioni aperte, valutati alla chiusura del giorno prima, divisa per il conto. A ogni giorno di entrata prima si chiudono le posizioni in scadenza o invertite, poi le nuove (comprese le inversioni) si riducono in parti uguali nello spazio che resta fino a 4. Una nuova ridotta a zero non si apre. Gli spostamenti di scadenza non cambiano la quota. Per questo le uscite ritardate (prezzo mancante alle 9:00) restano nel totale finché non sono eseguite.
13. Gruppi accanto (28 = principali più incroci; le altre 20): stesse quote e stesso limite 4, conto proprio. Si calcolano le tre versioni anche su di loro, con `sharpe_versioni` = i tre Sharpe di quel gruppo. Il gruppo che decide è quello delle 48, versione A.
14. Coppia da sola: solo versione A, quota 1 volta il conto.

## Valutazione
15. Posizioni valutate al prezzo di vendita alle 17:00 di New York (ultimo prezzo del giorno di scambio); il guadagno si porta in dollari col cambio della seconda valuta del giorno prima (`dati.in_dollari`, spostato di un giorno).
16. Un'uscita eseguita in un giorno fuori da `calendario()` si somma al giorno dopo.
17. Notti: una per ogni giorno di `calendario()` le cui 17:00 di New York cadono fra entrata e uscita; sul valore in dollari all'entrata.

## Dove sta ogni spesa del metodo (programma `motore.py`)
| Spesa di `forex/README.md` | Dove |
|---|---|
| Differenza fra acquisto e vendita (tabella, mercoledì e ore comprese, più l'allargamento 16:55-17:00) | `spese.differenza`, una volta per giro, all'istante in cui si compra (entrata se lunga, uscita se corta) |
| Commissione 0,007% a giro | dentro `spese.differenza`, mai triplicata |
| Scarto di ogni ordine a mercato | `spese.scarto`, all'entrata e all'uscita |
| Notizie forti e banche centrali (differenza e scarto per 3) | funzione `forti`: entro 5 minuti (prima e dopo) da `banche_centrali.csv` (ora locale di ogni banca, per tutte le coppie) e da 8:30, 10:00, 14:00 di New York; 7:00 di Londra dal 2020, 9:30 prima, 12:00 di Londra; 13:45 di Francoforte fino a giugno 2022, 14:15 da luglio 2022 |
| Interessi della notte con margine, notte tripla mercoledì o giovedì | `spese.notte` |
| Lira turca +20 punti a chi vende lire (compra USDTRY o EURTRY) | conto a parte in `motore.py`, voce `lira` |
| Dollari al cambio del giorno prima | punto 15 |
| Lira: differenza mese per mese; Singapore: tasso stimato | dentro le tabelle comuni |
| Conto con differenza doppia (accanto) | tutta `spese.differenza` per 2 |
| Ordini a limite, protezioni, obiettivi | non usati dalle regole |

## Aggiunta alle 08:46 UTC, sempre prima del programma
18. Se in un giorno, oltre al dollaro, non c'è nessuna delle altre nove valute del paniere, quel giorno nessuna valuta ha la variazione.
19. Seme del controllo a mano: 56.
