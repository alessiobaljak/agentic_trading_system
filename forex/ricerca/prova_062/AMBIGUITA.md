# Prova 62: ambiguità chiuse prima di ogni rendimento

Regole: `forex/ricerca/prova_062/REGOLE.md` (salvate in git, ultima modifica con la «Correzione del controllo sul giorno»).
Chiuse il 2 gennaio 2027 alle 10:05 UTC. In quel momento nessun rendimento era stato calcolato.

## Letture scelte (la più ovvia e la più prudente)
1. Periodo: contano le uscite con `giorno` fra il 1° gennaio 2016 e il 31 dicembre 2024. Righe senza pubblicato o previsto: saltate. Righe doppie: non ce ne sono.
2. Giorni di scambio: `dati.calendario()` (lunedì-venerdì senza 25 dicembre e 1° gennaio). Entrata il primo di questi giorni dopo `giorno`.
3. Entrata: apertura del primo minuto che comincia fra le 8:05 e le 8:10 di Londra; se non c'è, l'operazione su quella coppia si salta e si conta.
4. Uscita: apertura del primo minuto dalle 15:55 di New York del giorno di uscita in poi. Le notti si contano a ogni passaggio delle 17:00 di New York fatto con la posizione aperta.
5. Fine dei dati: una posizione con l'uscita oltre il 31 dicembre 2024 si chiude alle 15:55 di New York di quel giorno (o all'ultimo prezzo, se dopo le 15:55 non ce n'è). Le sorprese con entrata nel 2025 non si giocano.
6. Conto e quota: il conto «quando si apre» è quello segnato alle 17:00 di New York del giorno prima. La quota è frazione di quel conto.
7. Limite di 5 volte: le posizioni già aperte valgono in dollari al prezzo delle 17:00 del giorno prima, sommate senza compensare i versi; quelle nuove dello stesso minuto si riducono tutte nella stessa proporzione.
8. Differenza sulla sola parte mossa: per coppia e minuto la differenza si paga sugli acquisti solo per la quantità comprata in più di quella venduta nello stesso minuto. Lo scarto, gli interessi e il margine si pagano su ogni posizione per intero (più prudente). Vale anche per le coppie da sole.
9. Notizie forti: differenza di mercato e scarto per 3 a non più di 5 minuti (estremi compresi) dalle ore fisse del README e dalle riunioni di `banche_centrali.csv`.
10. Versione C, lettura alla lettera: le voci con un segno devono essere concordi e almeno due (NZD e CHF: basta il segno). In Giappone Tokyo e Nazionale escono in giorni diversi, quindi C prende lo yen solo quando cadono lo stesso giorno (6 casi). In Canada un giorno con il solo segno di `CPI m/m` è escluso.
11. Coppie da sole: le 28, solo con la regola A (la fissata); probabilità contando 28.
12. Versione B: uscita il ventesimo giorno di scambio contando quello dell'entrata.
13. Cambio in dollari delle coppie incrociate: all'entrata e all'uscita il prezzo della coppia col dollaro nello stesso istante previsto; la sera, la chiusura del giorno.
14. Differenza doppia: si raddoppia tutto il valore di `spese.differenza` (commissione compresa).
15. 15 gennaio 2015: fuori dal periodo, nessuna operazione.

## Dove sta ciascuna spesa del README
| Spesa | Nel calcolo |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `spese.differenza` all'istante dell'acquisto (entrata di chi compra, uscita di chi ha venduto), in `calcola.py` |
| Fascia 16:55-17:00 di New York | dentro `spese.differenza` |
| Commissione 0,007% a giro | dentro `spese.differenza`; mai per 3 |
| Scarto di ogni ordine | `spese.scarto`, su entrata e uscita |
| Notizie forti per 3 | argomento `forti` di `spese.differenza` e scarto per 3 (`calcola.forti`) |
| Interessi della notte e notte tripla (giovedì per USDCAD) | `spese.notte` per ogni notte |
| Margine dell'intermediario 0,75% l'anno | dentro `spese.notte`; nei risultati è separato |
| Guadagno nella seconda valuta portato in dollari | `dati.guadagno` con il cambio dell'entrata e dell'uscita |
| Lira turca | non serve: nessuna coppia con la lira |
| Interessi sui contanti fermi | non contati |
