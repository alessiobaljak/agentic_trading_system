# Prova 019: ambiguità chiuse prima di ogni rendimento

Chiuse il 2027-01-01 alle 13:21 UTC, prima di calcolare qualunque guadagno.

## Letture scelte (la più ovvia e prudente)
1. Candele: contate dalle 17:00 di New York; valgono quelle che finiscono alle ore 03-12 (1 ora: 10 candele; 2 ore: 03, 05, 07, 09, 11; 4 ore: 05 e 09).
2. «Meno di metà dei minuti»: meno di 30 per ogni ora di candela (la regola della prova prevale sui 15 del README). Devono avere metà dei minuti sia la candela del segnale sia quella di prima, che deve essere proprio la precedente.
3. Bande e ampiezza vera di 20 candele: sulle ultime 20 candele esistenti (anche sottili), compresa quella del segnale. Deviazione della popolazione.
4. Giorno senza tendenza: media a 20 giorni dell'ultimo giorno chiuso meno quella di 5 giorni prima, in valore assoluto, sotto 0,5 volte l'ampiezza vera media di 20 giorni dell'ultimo giorno chiuso. Giorni di `dati.giorni`.
5. «Il primo segnale»: conta solo il primo segnale del giorno per coppia; se è scartato (prezzo mancante, distanza, limiti di leva) quel giorno non si entra più.
6. Entrata: apertura del primo minuto dalla fine della candela, entro 5 minuti (la regola della prova prevale sui 30 del README).
7. Distanza dall'obiettivo: dal prezzo di entrata pagato o incassato (scarto compreso) alla media, nel verso del guadagno; soglia 3 volte (differenza all'ora dell'entrata + due scarti), triplicati nelle finestre delle notizie.
8. La regola chiede la tabella delle differenze in questo filtro, mentre il README dice che un segnale non la usa mai (contiene anni futuri). Si segue la regola della prova; il lieve sguardo avanti è segnalato nei risultati.
9. Livelli di protezione e obiettivo: numeri calcolati sulle candele di vendita; per chi è venduto si confrontano con il prezzo d'acquisto (vendita x (1 + differenza di quel minuto)).
10. Nel minuto dell'entrata vale solo la protezione. Se il minuto apre già oltre la protezione si esce all'apertura (l'operazione si fa e paga le spese).
11. Obiettivo: eseguito solo se il prezzo supera il livello di almeno lo scarto; si paga il livello.
12. 16:00: apertura del primo minuto dalle 16:00; se manca, il primo prezzo dopo; se passa le 17:00 si conta la notte e la posizione si valuta alle 17:00. Se non c'è più nessun prezzo, l'ultima chiusura.
13. Ore delle notizie: la regola nomina 8:30, 10:00, 14:00 di New York; il README («Scelte fisse») aggiunge 7:00 (dal 2020), 9:30 (prima) e 12:00 di Londra e 13:45 (fino a giugno 2022) o 14:15 di Francoforte. Si usano TUTTE (più caro, più prudente), entro 5 minuti compresi.
14. Posizione: 0,25 volte (1 volta per la coppia da sola) il conto di inizio giorno di scambio; il guadagno del giorno è la somma. Per operazioni in giornata il cambio del giorno prima è lo stesso all'entrata e all'uscita, quindi rapporto 1 (anche nelle rare posizioni con la notte).
15. Limiti: 5 volte lordo e 2 volte netto per valuta, sulle posizioni aperte all'istante dell'entrata; in ordine di ora e poi alfabetico.
16. Gruppi: 32 (decide), altre 16, emergenti (11, solo riportate), tutte 48 (solo riportate), ogni coppia da sola. Per le 32 e per le 16 la probabilità conta le 3 versioni del gruppo; per la coppia da sola gli Sharpe di tutte le 48 x 3 versioni, esame sulla sola versione A.
17. Lordo per operazione: stesse operazioni, prezzi di vendita, senza differenza né scarto. Differenza doppia: si rifà tutto il conto (anche il filtro della distanza).
18. Perdita peggiore dentro il giorno: minuto per minuto con il prezzo peggiore di ogni minuto per ogni posizione aperta (prudente), più il già chiuso nel giorno.
19. «Il guadagno sparisce con la differenza doppia solo in un'ora sottile»: si riporta il conto con differenza doppia e il netto medio per ora di entrata; non cambia l'esame.

## Dove sta ogni spesa del README
| Spesa | Dove |
|---|---|
| Differenza misurata per coppia, mese, giorno e ora, ricarico 0,01% dentro, allargamento 16:55-17:00 | `spese.differenza`, in `motore.py`: all'entrata per chi compra, all'uscita per chi è venduto, e nei controlli di protezione e obiettivo di chi è venduto |
| Scarto di ogni ordine a mercato o a stop | `spese.scarto`, in `motore.py`: entrata, uscita a protezione e a fine giornata; l'obiettivo a limite chiede di superare il livello dello scarto |
| Notizie: differenza e scarto per 3 | `motore.py`, funzione `notizie` (orari della lettura 13) |
| Interessi della notte con margini | `spese.notte`, solo per le posizioni che passano le 17:00 per un buco dei prezzi |
| Lira: interesse più alto di 20 punti per chi vende lire | `motore.py` (`notte_lira_alta`), sulle eventuali notti di USDTRY ed EURTRY comprate |
| Nessun acquisto in attesa 16:55-18:00 | non si tocca mai: gli ordini vivono fra le 03:00 e le 16:00 |
