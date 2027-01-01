# Prova 018: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 12:42 UTC, senza aver calcolato nessun rendimento.

## Letture scelte
1. **Valute fuori dalle otto (da segnalare)**. La frase «forza dell'altra valuta meno la mossa della coppia vista dalla valuta nuova», presa alla lettera, darebbe forza bassa a una valuta che sale contro tutte: è un segno rovesciato. Lettura scelta: forza della valuta nuova = media di (forza dell'altra più la mossa vista dalla valuta nuova), cioè forza dell'altra meno la mossa vista dall'altra. Non tocca le 28 coppie che decidono; tocca le 20 altre e le coppie singole con quelle valute. La lettura alla lettera non si calcola. Basta una coppia valida con le otto.
2. Giorni di segnale: tutti i giorni dal lunedì al venerdì; un'operazione del 25 dicembre o del 1° gennaio si somma al giorno di calendario dopo. I «20 giorni validi prima» sono quelli di quella coppia e di quella durata, oggi escluso.
3. Candela: minuti con ora di inizio di New York da 5-N (compreso) a 5 (escluso); apertura del primo, chiusura dell'ultimo; valida con almeno 15×N minuti. Mossa nulla in media nei 20 giorni: coppia non valida.
4. Le 7 valute minime servono solo per scegliere la più forte e la più debole (le 28). Per le coppie singole e le altre 20 bastano le due forze valide (almeno 5 coppie per ognuna delle otto).
5. Entrata: primo minuto con inizio fra le 5:00 e le 5:30 comprese. Uscita: primo minuto con inizio dalle 16:00; all'apertura, senza controllo dello stop in quel minuto.
6. Protezione: ampiezza vera = massimo fra (massimo - minimo), |massimo - chiusura prima|, |minimo - chiusura prima|, media dei 14 giorni di dati.giorni precedenti (meno di 14: non si entra). La distanza si conta dal prezzo a cui si è eseguiti: per chi compra dal prezzo d'acquisto (livello sulla vendita), per chi vende dal prezzo di vendita (livello sull'acquisto). Lo stop si controlla dal minuto dell'entrata.
7. Acquisto del minuto = vendita × (1 + differenza), già per 3 dentro le finestre delle notizie (anche per far scattare lo stop di chi è venduto). Finestra: minuto che inizia entro 5 minuti, prima o dopo, da uno degli orari, tutti i giorni dal lunedì al venerdì.
8. Differenza fra i prezzi: si calcolano due modi, (a) metà all'entrata e metà all'uscita, (b) tutta quella del momento in cui si compra. Per ogni operazione vale il più caro dei due (chiusura della sessione principale).
9. Valuta del guadagno: cambio del giorno prima per tutta l'operazione (dati.in_dollari), secondo le scelte fisse della scheda del mercato. Serve solo al conto, non al segnale.
10. Posizione che passa le 17:00: nel giorno dell'entrata va il valore all'ultimo prezzo prima delle 17:00, meno le spese d'entrata; il resto e gli interessi nel giorno dell'uscita (interessi contati nel giorno in cui si passa la notte).
11. Altre 20 insieme: quota 1 / numero di segnali del giorno; un segnale che poi non entra non ridistribuisce la quota.
12. Quota da una sola valuta: somma del netto delle operazioni che contengono la valuta, divisa per il netto totale (ogni operazione conta per due valute).
13. «Differenza doppia»: tutto rifatto con la tabella raddoppiata, anche per lo scatto degli stop.
14. Lira turca: accanto, il conto con 20 punti l'anno in più pagati da chi compra USDTRY o EURTRY e passa la notte.

## Dove sta ogni spesa del metodo (motore.py)
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, con ricarico dell'intermediario 0,01% | spese.differenza, in motore.simula (colonna spesa_diff) |
| Scarto di ogni ordine a mercato o a stop (due per giro) | spese.scarto, in motore.simula (colonna scarto) |
| Notizie forti: differenza e scarto per 3 | motore.notizie e motore.simula |
| Interessi della notte con margine dell'intermediario, tripla, tassi del giorno prima | spese.notte, in motore.simula (colonna interessi) |
| Venerdì senza prezzo: notte contata | motore.simula, giorni passati oltre le 17:00 |
| Stop saltato: apertura del minuto | motore.simula |
| Valuta del guadagno in dollari | dati.guadagno e dati.in_dollari, in motore.simula |
| Lira turca, 20 punti in più | motore.simula (colonna lira) |
| Ordini a limite, obiettivo | non esistono in questa prova |

## Aggiunta delle 12:48 UTC
La scheda del mercato ed esame.py sono stati aggiornati dalla sessione principale durante il calcolo (dopo le operazioni possibili e il controllo a mano, prima di qualsiasi totale o serie).
* Usato l'esame.py nuovo (dispersione sulle versioni con il t fra -3 e +3; mesi in guadagno).
* Il punto 9 qui sopra è cambiato (prima: cambio di uscita del giorno dell'uscita) per seguire le scelte fisse; operazioni ricalcolate.
* Dove le regole della prova dicono altro, valgono le regole: orari delle notizie (7:00 e 12:00 di Londra, 14:15 di Francoforte, ogni anno), candele 4-5, 3-5, 1-5, spesa il più caro fra i due modi.
