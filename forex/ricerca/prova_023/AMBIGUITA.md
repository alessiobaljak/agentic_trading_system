# Prova 023: ambiguità chiuse prima di ogni rendimento

Chiuse il 2027-01-01 13:37 UTC, prima di leggere qualunque prezzo. Letture più ovvie e più prudenti.

## Posizioni e calendario
1. Posizioni chieste dal 3 gennaio 2012 (le regole dicono «servono dal 2013»): così il posto usa sempre la finestra piena di 156 rapporti, anche per i 6 rapporti della versione A di inizio 2016. Data massima nella domanda: 31 dicembre 2024.
2. Rapporto usato per l'entrata di martedì T: l'ultimo con data fino a T meno 6 giorni (quello della settimana prima). Il rapporto di lunedì 24/12/2018 non può così entrare il giorno dopo.
3. Posto: rapporti precedenti con n strettamente più bassa, diviso 155. «Uno degli ultimi 6 rapporti» comprende quello di oggi.
4. Versione C: le tre variazioni più alte fra le otto valute valgono +1 e le tre più basse -1, qualunque sia il loro segno. Il peso messicano (fuori dalle otto) in C vale 0: USDMXN in C segue solo il dollaro. Il dollaro non comprende il peso nella media.
5. Pausa 2023 allungata fino al 21 marzo (calendario.csv): il rapporto del 14 marzo esce il 21 marzo, dopo le 8 di Londra. Prima entrata il 28 marzo. Pausa 2019: date delle regole (prima entrata 12 marzo); il comunicato con il calendario del recupero non è stato aperto (un blocco ha fermato il comando che lo scaricava e non è stato rifatto).
6. Nelle pause le posizioni si chiudono all'inizio della pausa alle 8:00 di Londra, e se manca il prezzo (25 dicembre) al primo prezzo dopo.

## Quote ed entrata
7. Peso di una coppia: 3 × |punteggio| / somma dei |punteggi| delle 28, poi tagliato a 1; il taglio non si ridistribuisce (l'esposizione totale può restare sotto 3).
8. Si tengono quantità di valuta: ogni martedì la quantità voluta è peso × conto (valore delle 17:00 del giorno prima) / (prezzo delle 8:00 × cambio in dollari del giorno prima); si scambia solo la differenza, anche quando è piccola.
9. Prezzo delle 8:00: apertura del primo minuto fra le 8:00 e le 8:05 di Londra. Se manca, quella coppia resta com'è fino al martedì dopo (anche se andava chiusa per un segnale tornato a zero).
10. Prima del 5 gennaio 2016 il conto è fermo. Il 31 dicembre 2024 dopo l'ultima chiusura si chiude tutto, pagando scarto e, per chi ricompra, la differenza all'ora dell'ultimo prezzo.
11. Coppie da sole: le 28 più USDMXN, 1 volta il conto quando il punteggio è diverso da zero (anche se vale 2). EURMXN non è fra le 48. Le altre coppie delle 48 non hanno posizioni per tutte e due le valute e non si calcolano. USDMXN non entra nel gruppo.
12. serie_coppie_A.csv.gz: la serie netta di ogni coppia da sola (1 volta il conto). In per_coppia.csv c'è anche il contributo al gruppo.
13. «Operazione»: dall'apertura di una posizione su una coppia alla sua chiusura o al cambio di lato; i ritocchi di quantità in mezzo ne fanno parte.
14. Guadagno per valuta: il netto di ogni coppia si divide fra le sue due valute in proporzione al valore assoluto del loro segnale in quel momento.
15. Differenza doppia: raddoppia solo la differenza fra i prezzi (scarto e interessi come prima).

## Dove sta ogni spesa di forex/README.md (motore.py)
* Differenza fra acquisto e vendita, ricarico compreso e aggiunta delle 16:55-17:00: spese.differenza, pagata su ogni quantità comprata, all'ora dell'acquisto (funzione scambio).
* Scarto di ogni ordine a mercato: spese.scarto, su ogni quantità comprata o venduta (funzione scambio).
* Notizie forti: differenza e scarto per 3 nelle ore fisse del README, 5 minuti prima e dopo (funzione per_tre).
* Interessi della notte, con margine (0,75% o 2% per il peso) e notte tripla: spese.notte su ogni posizione aperta alle 17:00 di New York (funzione conto).
* Lira turca, ordini in attesa, protezioni: non ci sono in questa prova. Interessi sui contanti: non contati.
* Guadagno in dollari con il cambio del giorno prima; posizioni valutate ogni giorno alle 17:00 di New York (prezzo di vendita).
