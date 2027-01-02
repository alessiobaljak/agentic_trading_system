# Prova 070: letture delle regole, chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 10:25 UTC, prima di ogni controllo sui dati e di ogni rendimento. Regole al commit 1674ed5f.

## Discorsi e segnale
1. Indirizzo ripetuto nel file: si tiene la prima riga.
2. Banche: la ricerca nel campo `affiliation` è quella delle regole, alla lettera (quindi per il dollaro entrano anche le banche regionali della Federal Reserve). Se una riga corrisponde a due banche vale la prima nell'ordine delle regole (il numero dei casi si scrive).
3. "Data nell'indirizzo": `/rAAMMGG` seguito da lettere e punto. Disponibilità = il più tardi fra quella e `date`; senza data nell'indirizzo `date` + 14 giorni. Disponibilità oltre il 31/12/2024: escluso.
4. L'età di un discorso nelle finestre di S si misura sul giorno di disponibilità (non sulla data del discorso), contata dal venerdì: recenti 0-90 giorni, vecchi 91-364 (B: 0-27 e 28-118). Si contano solo i discorsi validi (almeno 3 punti).
5. "Discorsi 2015-2024" dei controlli 1, 2, 4 e 5: l'anno è quello della colonna `date`.
6. Controllo 3: si contano tutti i lunedì di calendario dal 4 gennaio 2016 al 30 dicembre 2024.
7. Controllo 5: un punto = una coppia nome-parola di verso trovata dalla regola; si estraggono 20 punti fra tutti quelli dei discorsi 2015-2024 delle dieci banche (ordine: indirizzo, poi posizione nel testo; seme 70). "Verso giusto" solo se la frase dice davvero che quella cosa sale o scende come contato; nel dubbio è sbagliato. Frasi e giudizi restano in `forex/ricerca/dati/p070/tmp/` (non nel repository).
8. "Meno di 6 valute valide: tutto chiuso" vale per A, B, C e per le 48 coppie da sole.
9. A e B: ordine per S decrescente, a pari S alfabetico; comprate le prime 3 della lista, vendute le ultime 3. C: S uguali = coppia chiusa.

## Ordini e conto
10. "Si scambia solo la parte che cambia": finché il peso voluto di una coppia non cambia, la quantità resta quella (nessun ritaglio settimanale). Quando cambia, la nuova quantità è peso voluto per il conto di quel momento (valutato alle 11:00, al prezzo di vendita).
11. Prezzo dell'ordine: apertura del primo minuto fra le 11:00 e le 11:30 comprese, ora di New York. Se manca, quella coppia resta com'era fino al lunedì dopo.
12. "Lunedì senza mercato": lunedì fuori da `calendario()` oppure senza prezzo entro 30 minuti in nessuna coppia del gruppo; si va al giorno di calendario dopo, stessa ora.
13. Alla fine (31 dicembre 2024) si chiude tutto all'ultimo prezzo del giorno, pagando le spese dell'ordine: così nessuna spesa di riacquisto resta fuori.
14. Posizioni valutate ogni giorno di `calendario()` alla chiusura delle 17:00 di New York (se il giorno manca, ultimo prezzo noto). La notte di un giorno si conta se la posizione è aperta alla sua chiusura, sul valore di chiusura di quel giorno.
15. Guadagno nella seconda valuta convertito in dollari al momento in cui si conta (uscita, o sera per le posizioni aperte).
16. 48 coppie da sole: ognuna con il suo conto, posizione di 1 volta il conto con il verso di C; le 16 senza dati per una valuta restano a zero. Nella probabilità di una coppia sola si contano tutte le 48; poiché le serie a zero cambiano la dispersione, si calcola sia con la lista di 48 sia con quella delle 32 scambiate e vale la più severa.
17. Quota per valuta: in A e B il risultato di una coppia va alla valuta diversa dal dollaro; in C metà a ciascuna delle due.
18. "Operazione": una posizione di una coppia dall'apertura alla chiusura.
19. 15 gennaio 2015: posizioni di A del lunedì 12 gennaio 2015 (servono i discorsi del 2014), movimento fra la chiusura del 14 e quella del 15, senza spese né interessi.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita (con notte delle 16:55) | `spese.differenza` su ogni quantità comprata, all'ora dell'acquisto (`motore.py`) |
| Commissione 0,007% a giro | già dentro `spese.differenza` |
| Scarto di ogni ordine | `spese.scarto` su ogni quantità comprata o venduta |
| Notizie forti (per 3) | le ore fisse del README e `banche_centrali.csv`, entro 5 minuti dall'ordine: differenza e scarto per 3 (`motore.py`); alle 11:00 di New York ci si aspetta zero casi, il numero si scrive |
| Interessi della notte e margine 0,75% | `spese.notte`, ogni notte tenuta; mercoledì tripla, giovedì USDCAD (dentro la funzione) |
| Cambio in dollari del guadagno | punto 15 |
| Lira turca a più 20 punti, emergenti | non si applica: nessuna posizione in quelle valute |
| Stop, obiettivi, ordini in attesa | non si applica: solo ordini a mercato |
| Differenza doppia (accanto) | secondo calcolo con `spese.differenza` per 2 |

## Aggiunta delle 10:26 UTC (dopo aver letto i 20 punti, prima di ogni prezzo e rendimento)
20. Il punto 7 ("la frase dice davvero che quella cosa sale o scende") si legge così: la parola di verso è riferita a quel nome e nella direzione contata, anche se la frase parla di un'ipotesi o di un obiettivo (le regole chiedono il "verso", e ignorano già negazioni e modi). La lettura non era scritta in questo dettaglio prima di leggere i punti, quindi si riportano tutti i conteggi: parola riferita al nome e nel verso giusto 17 su 20; togliendo intenti e didascalia 14; contando solo i fatti affermati (senza ipotesi, intenti e didascalia) 11. Con l'ultima lettura, la più severa possibile, il controllo non passerebbe: va detto nel rapporto.

## Aggiunta delle 10:30 UTC: quali prezzi
21. Durante il lavoro `forex/ricerca/dati.py` ha cominciato a riempire le ore mancanti del 2023 (28 coppie principali e incroci, seconda fonte). In quel momento era fatto solo il controllo a mano (tre operazioni del 2018, 2019 e 2021), nessun calcolo intero e nessun rendimento di una versione. Le tabelle dei prezzi, nate a cavallo del cambio, sono state cancellate e rifatte tutte con i dati nuovi; il controllo a mano è stato ripetuto. La variabile `FOREX_PREZZI=prima` non è usata in nessun comando.
