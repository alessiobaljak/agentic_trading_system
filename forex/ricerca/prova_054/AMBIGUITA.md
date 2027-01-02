# Prova 054: ambiguità chiuse prima di ogni rendimento

Chiuse il 2027-01-02 08:33 UTC dal ricercatore. Regole al salvataggio 37f40260. Nessun rendimento calcolato a quest'ora.

## Letture scelte (la più ovvia e prudente)
1. "Prima delle 15:00": chiusura dell'ultimo minuto che comincia fra le 14:30 e le 14:59 di New York.
2. P_prima: stessa finestra di 30 minuti prima delle 16:00 del venerdì di sette giorni prima; se non c'è, del giovedì (stessa finestra); se manca anche quello, niente operazione.
3. Sigma: prezzi delle 16:00 (stessa finestra di 30 minuti) dei giorni dal lunedì al venerdì, senza 25 dicembre e 1° gennaio. Variazione fra un prezzo disponibile e il precedente disponibile. Si prendono le variazioni degli ultimi 60 giorni di calendario di scambio fino al giovedì compreso (almeno 40 presenti); deviazione standard campionaria per radice di 5.
4. Entrata: apertura del primo minuto che comincia fra le 15:01 e le 15:05.
5. Uscita: apertura del primo minuto che comincia dalle 9:00 (A, B) o dalle 16:00 (C) del giorno previsto; se manca, il primo dopo, senza limite.
6. Uscita C: il secondo giorno di calendario() dopo il venerdì (di solito martedì; con un lunedì di festa, mercoledì).
7. Lunedì 25 dicembre o 1° gennaio: si esce il primo giorno di calendario() dopo; quella notte non si conta (forex/README.md).
8. n = operazioni davvero aperte quel venerdì dentro il conto che si calcola (48, 28 o 20). Peso sul valore del conto alla chiusura del giovedì.
9. Gruppi accanto: 28 = principali e incroci (coppie.py); 20 = tutte le altre.
10. Coppia da sola: 1 volta il conto, versione A (anche B e C in per_coppia.csv, solo a titolo d'informazione).
11. Valutazione alle 17:00 del venerdì: ultimo prezzo di vendita del venerdì; la differenza di chi ricompra si paga il giorno dell'uscita.
12. "Venerdì sera" = dall'entrata all'ultimo prezzo prima delle 17:00 del venerdì; "salto" = da lì al primo prezzo della settimana dopo (se viene prima dell'uscita); il resto fino all'uscita. Senza spese, sui prezzi di vendita.
13. Differenza doppia: si raddoppia tutto il risultato di spese.differenza() (commissione compresa: più prudente).
14. Perdita dentro il giorno: minuto per minuto sulle chiusure dei minuti (ultimo prezzo noto di ogni coppia), contro il conto alle 17:00 del giorno prima.
15. "Quanto viene da una sola valuta": somma dei guadagni delle operazioni che contengono la valuta, sul guadagno totale.
16. Lira turca: 20 punti l'anno in più, su 360 giorni, per ogni notte di chi compra USDTRY o EURTRY.
17. Il 15 gennaio 2015 non si calcola: le regole usano il 2015 solo come storia.
18. Seme 54, usato solo per scegliere le operazioni del controllo a mano.

## Dove sta ogni spesa (forex/README.md), tutto in prova_054/motore.py
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, una a giro, all'ora in cui si compra | spese.differenza sul prezzo di chi compra (entrata se compra, uscita se vende) |
| Allargamento 16:55-17:00 | dentro spese.differenza |
| Commissione 0,007% a giro | dentro spese.differenza, mai triplicata |
| Scarto di ogni ordine a mercato | spese.scarto, sui due ordini |
| Notizie forti (5 minuti prima e dopo): differenza del mercato e scarto per 3 | funzione forti(): orari fissi del README e banche_centrali.csv con l'ora legale di ciascun paese |
| Interessi della notte | spese.notte per ogni giorno di calendario() le cui 17:00 di New York cadono fra entrata e uscita |
| Lira turca, 20 punti in più | conto a parte (lettura 16) |
| Guadagno in dollari | dati.guadagno con il cambio del giorno prima (dati.in_dollari) |
| Ordini in attesa, protezioni, obiettivi | non ce ne sono |
