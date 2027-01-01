# Prova 035: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 15:12 UTC. Nessun rendimento calcolato a questo momento. Lettura più ovvia e più prudente.

## Segnale e calendario
1. Giorno: ogni giorno feriale tranne 25 dicembre e 1° gennaio, dal 2015. Prezzo p = chiusura dell'ultimo minuto cominciato prima delle 14:00 di Londra e non prima delle 13:30. È il prezzo di vendita, senza tabella delle spese.
2. Centro della corona: mediana dei p disponibili nei 250 giorni di calendario prima (oggi escluso, almeno 200 valori).
3. Se manca p, quel giorno non si guarda (né entrata né ritorno al centro); il tempo massimo si applica lo stesso.
4. Dopo un'uscita per ritorno al centro lo stesso giorno si può aprire il lato opposto, se la soglia lo dice (lettura letterale).
5. Il blocco dopo protezione o tempo scade al primo controllo delle 14:00 con p tornato al centro, per tutti e due i lati.
6. Si parte senza posizioni il 1° gennaio 2016. Le posizioni aperte il 31 dicembre 2024 si chiudono all'ultimo prezzo pagando le spese.

## Entrata, uscita, protezione
7. Entrata: apertura del primo minuto fra le 14:01 e le 14:06 di Londra. Uscita: apertura del primo minuto dalle 14:01 in poi.
8. Tempo massimo: si esce al 120° giorno di calendario dopo quello d'entrata, alle 14:01. Se quel giorno p è al centro vale come uscita normale.
9. Protezione di Hong Kong: 7,8700 sul prezzo d'acquisto per chi ha venduto, 7,7300 sul prezzo di vendita per chi ha comprato. Corona: 1% dal prezzo eseguito (spese comprese). Guardata dal minuto d'entrata.

## Soldi
10. Quota: 2,5 volte il conto alla chiusura del giorno prima; la seconda posizione non porta il totale oltre 5 volte (valori d'entrata).
11. Dollari: cambio del giorno prima (dollaro di Hong Kong da USDHKD; corona da USDDKK, usato solo per convertire).
12. Posizioni valutate alle 17:00 di New York al prezzo di vendita; la differenza di chi ha venduto si paga alla chiusura.
13. Coppia da sola: 1 volta il conto (scheda del mercato), e accanto 2,5 volte (quota delle regole). Probabilità con gli Sharpe delle due coppie nelle tre versioni (sei numeri).
14. Finestra della spesa per 3: da 5 minuti prima a 5 minuti dopo ciascuna ora elencata nella scheda, più le riunioni di banche_centrali.csv.
15. Rotture simulate: conto aritmetico sulla posizione piena (2,5 volte per coppia, contro la posizione), senza protezione.

## Dove sta ogni spesa della scheda
| Spesa | Dove nel calcolo (prova035.py) |
|---|---|
| Differenza fra acquisto e vendita, ricarico compreso | spese.differenza, dentro il prezzo di chi compra (entrata lunga, uscita corta, protezione corta) |
| Allargamento fra 16:55 e 17:00 | dentro spese.differenza |
| Scarto di ogni ordine a mercato o a stop | spese.scarto, su ogni entrata e uscita |
| Notizie e banche centrali, per 3 | funzione notizie: moltiplica differenza e scarto |
| Interessi della notte, margine, notte tripla del mercoledì | spese.notte, per ogni chiusura delle 17:00 con posizione aperta |
| Correzione di Hong Kong 3% l'anno sulle vendite | aggiunta alla notte (3/360, per 3 il mercoledì); conto senza accanto |
| Lira turca | non applicabile |
| Acquisti in attesa fra 16:55 e 18:00 | non applicabile: nessun ordine a limite |
| Interessi sui contanti fermi | non contati (scheda) |

## Controlli dei dati fatti prima
Differenza di USDHKD ed EURDKK nel 2016-2024 (ore 9, 16, 19 di New York, giorno 10 di ogni mese): mediane per anno fra 1,4 e 2,9 punti base, massimo 3,4; nessun salto. Prezzi dentro le fasce attese.
