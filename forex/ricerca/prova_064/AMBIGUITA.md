# Prova 64: ambiguità chiuse prima di ogni rendimento

Regole: `/home/user/agentic_trading_system/forex/ricerca/prova_064/REGOLE.md`, salvate nel commit `fe431596` (2 gennaio 2027, 09:41 UTC; all'avvio il lavoro era a `b2b0d5d4`, al calcolo a `b76926a4`).
Chiuse il 2 gennaio 2027 alle 09:43 UTC, dopo il solo calendario (nessun prezzo letto). Ogni scelta è la lettura più ovvia e più prudente.

## Controllo dei dati fatto prima di chiudere
Calendario scaricato solo 2015-2024 (1.021 righe, dal 12 gennaio 2015 al 26 dicembre 2024). Giorni validi 282 (27, 29, 26, 26, 30, 36, 37, 38, 33); 231 sussidi, 40 fiducia, 9 occupazione privata, 3 del governo: tornano con le regole. Nessun lunedì fra i validi.

## Calendario e segnale
1. Asta = ogni riga Note o Bond del Tesoro, anche indicizzati e a tasso variabile (sono titoli a cedola). In 5 righe la data dell'annuncio dell'asta coincide con il giorno dell'asta: l'entrata è comunque dopo l'asta.
2. Giorno lavorativo prima = lunedì-venerdì precedente, feste comprese (se era festa non c'è asta e il giorno non vale). Entrata = le 19:00 di New York del giorno di calendario prima di D.
3. Versione B: si guardano solo le aste del giorno lavorativo prima; la media è delle 12 aste nominali a tasso fisso precedenti (escluse quella guardata) con la stessa scadenza arrotondata all'anno; con meno di 12 precedenti (ventennale) l'asta non si dice andata male; Note e Bond insieme.
4. Giorni senza asta (controllo) = tutti i giorni di annuncio 2016-2024 il cui giorno lavorativo prima non ha aste.

## Posizioni e prezzi
5. Entrata all'apertura del primo minuto fra le 19:00 e le 19:05; uscita all'apertura del primo minuto dalle 16:00 (versione C: dalle 8:20).
6. Quota fissa 4/7 per coppia: se una coppia manca, le altre non crescono. Sulle nove: 4/9 ciascuna (leva totale 4).
7. Se l'uscita passa le 17:00 di New York: si paga la notte (`spese.notte`) e il giorno D riceve la valutazione all'ultimo prezzo prima delle 17:00, il resto il giorno di uscita. Un'operazione di un giorno fuori calendario si somma al giorno di calendario dopo.
8. Guadagno in dollari al cambio dell'uscita (il prezzo di vendita di quel minuto).
9. Coppie da sole: le 18 col dollaro, sempre "compra la valuta estera contro dollaro", posizione 1 volta il conto. La probabilità di una coppia da sola conta tutte le 18.
10. 15 gennaio 2015: è un giorno valido; si calcola a parte, fuori dalla serie dell'esame, con la differenza di gennaio 2016 (quella che dà lo strumento prima del 2016).
11. Differenza doppia = tutta la differenza (commissione compresa) per due.
12. Perdita peggiore dentro il giorno: valore di chiusura delle posizioni a ogni fine minuto (chiusure dei minuti), spese comprese.
13. (Aggiunta alle 09:46 UTC, dopo un primo giro interrotto senza alcun rendimento a schermo né su file.) Il 31 dicembre 2024 USDHUF non ha prezzi dalle 16:00 in poi e il 2025 è chiuso: l'uscita è all'ultimo prezzo disponibile. Riguarda solo il 31 dicembre 2024.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `spese.differenza`, in `motore.py`: chi compra all'entrata alle 19:00, chi vende quando ricompra all'uscita |
| Commissione 0,007% a giro | dentro `spese.differenza` |
| Allargamento 16:55-17:00 | dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto`, due volte a operazione, in `motore.py` |
| Notizie forti e banche centrali (per 3 differenza del mercato e scarto, entro 5 minuti) | `motore.forti`: le ore fisse del README ogni giorno più `banche_centrali.csv`. Bordi compresi: nella versione C le 8:20 di New York quando sono le 14:20 di Francoforte (da luglio 2022) pagano per 3 |
| Interessi della notte | `spese.notte`, solo se l'uscita passa le 17:00 |
| Lira turca +20 punti | non serve: la regola compra lira (vende USDTRY) e non tiene notti |
| Ordini in attesa, protezioni, obiettivi | non ce ne sono |
| Leva | 4 volte all'apertura (1 volta per la coppia da sola) |
| Valuta del guadagno | al cambio dell'uscita, in `motore.py` |
