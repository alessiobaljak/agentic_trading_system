# Verifica della prova 312 prima del calcolo (29 dicembre 2026)

Regole: `research/programma7/TRECENTODODICESIMA.md`, commit `a5f81d8` (committate). Nessun rendimento calcolato né guardato: solo conteggi,
tutti fino al 31 dicembre 2024. Nessun commit, nessuna modifica a motori, caricatori, bot o registri. Nessuna variante registrata.

## Esito
La prova **si può eseguire**, ma non senza scelte: sotto, le domande con la scelta che propongo. Il cancello è superato dai conteggi
(almeno 30 entrate in ogni anno per tutte e due le varianti).

## Dati
* **Il riassunto di `scarico_metrics.py` non basta**: tiene un solo valore al giorno (l'ultimo, in dollari) e solo per l'universo di altre prove.
  Servono i dati a 5 minuti in monete. Di quel codice si riusano scaricamento, impronta di controllo e riordino delle righe.
* **Scaricati per i conteggi** (dentro il limite di 3 GB): 115.158 file giornalieri, 1,31 GB trasferiti, 75 minuti, 508 file non esistenti
  nell'archivio, nessun errore di impronta o di rete. In `research/data/p312oi/` (le righe a 5 minuti e l'elenco delle impronte, non gli archivi originali).
* **Candele orarie**: 49 monete dell'universo non avevano nessuna candela oraria (71 / 546 / 953 giorni-moneta nel 2022 / 2023 / 2024).
  Scaricate in `research/data/p312ore/` (363 file, 9 MB), separate per non cambiare i dati delle altre prove.
* **Buco che resta**: 26 febbraio e 1 aprile 2022, 34-35 monete senza nessuna ora (anche con il caricatore ufficiale). In tutto 2.046 ore mancanti sull'universo.
* `esecuzione.ore_di` non dà il volume (serve al controllo 1) e per BNXUSDT e TLMUSDT restituisce anche ore di prima del rilancio. Il caricatore usato nei
  conteggi unisce le stesse fonti più il volume, taglia al rilancio; apertura, massimo, minimo e chiusura uguali a `ore_di` su 854.547 ore confrontate.
* **Interesse aperto**: ogni file ha le righe da 00:00 a 23:55, ogni 5 minuti; molti file (223 su 600 nel campione) non sono in ordine di orario: **vanno riordinati**.
  Righe a zero o vuote 8.587 su 33,1 milioni (trattate come mancanti).
* **Unità e multipli**: prezzo implicito (dollari diviso monete) lontano più del 20% dalla chiusura in 348 ore su 2,75 milioni, 11 monete, di cui
  288 sono un giorno solo di TLMUSDT vecchia. Nessun cambio di multiplo trovato. Salti di oltre 3 volte fra un'ora e la successiva: 57, in 47 monete.
* **Copertura dell'universo** (giorni-moneta con il dato ai due estremi): 2022 99,0% (36.096 su 36.446), 2023 99,6%, 2024 99,1%. Nessuna moneta è senza dati del tutto.
  Fuori 758 giorni-moneta per interesse aperto mancante e 72 per prezzo mancante (2022).
* **Funding**: in casa mancano i primi mesi delle vecchie BNXUSDT e TLMUSDT: 3 entrate di A e 5 di B (2022) senza regolamenti.

## Ora del dato
L'ora nel file è quella del rilevamento, non quella di pubblicazione. L'archivio esce il giorno dopo; dal vivo lo stesso numero arriva
dall'interfaccia di Binance con pochi minuti di ritardo, e **sul passato il ritardo non si può verificare**. Con le regole (ultimo dato 23:55) restano 5 minuti di margine.
Confronto a soli conteggi: con l'ultimo dato alle 23:50 cambiano 15 / 19 / 11 segnali per anno (circa 2%); con l'ordine attivo solo dalla seconda ora le entrate calano di 1 per anno.

## Conteggi (2022 / 2023 / 2024)
Definizioni usate: le scelte proposte sotto.

| | A (10%) | B (5%) |
|---|---|---|
| segnali | 920 / 955 / 630 | uguali |
| ordini nuovi | 835 / 850 / 581 | 835 / 849 / 572 |
| sostituzioni | 74 / 98 / 47 | 62 / 85 / 45 |
| prezzo già a P o sotto | 7 / 7 / 2 | 18 / 19 / 13 |
| moneta già in posizione | 1 / 0 / 0 | 2 / 2 / 0 |
| ritirati per interesse aperto | 178 / 167 / 77 | 104 / 92 / 39 |
| scaduti dopo 72 ore | 416 / 466 / 341 | 273 / 298 / 226 |
| **entrate** | **240 / 216 / 162** | **458 / 457 / 304** |
| entrate senza ritiro | 277 / 244 / 181 | 488 / 493 / 314 |
| entrate con coda 0,10% | 238 / 215 / 160 | 453 / 448 / 303 |
| entrate nella prima ora | 4 / 3 / 4 | 38 / 28 / 18 |
| entrate oltre 24 ore dopo l'ordine | 137 / 121 / 103 | 167 / 196 / 140 |
| entrata e interesse aperto al livello nella stessa ora | 5 / 12 / 5 | 8 / 10 / 5 |
| giorni con entrate | 125 / 112 / 108 | 210 / 215 / 187 |
| settimane con entrate | 45 / 46 / 43 | 52 / 52 / 52 |
| massimo entrate in un giorno | 8 / 8 / 5 | 9 / 8 / 6 |
| massimo ordini più posizioni | 18 / 17 / 14 | 16 / 16 / 13 |

* Segnali al giorno: massimo 10 / 9 / 7; giorni senza segnali 49 / 41 / 67. **Il tetto di 20 non lascia mai fuori nessuno** nelle due varianti
  (entrate identiche con e senza tetto).
* Entrate su monete poi rimosse o rilanciate: A 20 / 8 / 0, B 37 / 20 / 4. Entrate su monete quotate da meno di 30 giorni: A 106 su 618, B 170 su 1.219.
* Candela d'uscita mancante: 1 entrata di A, 2 di B. Entrate il 1-2 gennaio 2022 o il 30-31 dicembre 2024: A 2, B 3.
* Segnali fragili: interesse aperto più che raddoppiato 119 / 142 / 56; un'ora con salto oltre +50% 67 / 71 / 29;
  primo o ultimo valore lontano più del 20% dall'ora accanto 13 / 16 / 10.

### Controllo «ordine qualunque lontano»

| | con k di A | con k di B |
|---|---|---|
| segnali | 2.763 / 2.067 / 3.804 | uguali |
| ordini | 1.189 / 1.135 / 1.574 | 1.244 / 1.191 / 1.690 |
| entrate | 319 / 297 / 512 | 617 / 587 / 952 |
| esclusi dal tetto | 1.369 / 739 / 1.821 | 1.317 / 706 / 1.752 |
| giorni col tetto pieno | 77 / 58 / 131 | 71 / 54 / 128 |

I casi bastano. Ma il controllo sbatte contro il tetto (circa un terzo dei segnali escluso) e le varianti mai: non scelgono allo stesso modo.
La definizione non è completa (domanda 9).

## Domande aperte, con la scelta proposta
1. **Candele**: `ore_di` non dà il volume, non aveva 49 monete e non taglia il rilancio. Proposta: caricatore della prova (stesse fonti, più
   `p312ore` e il volume, tagliato al rilancio), dichiarato nel rapporto; il caricatore ufficiale non si tocca.
2. **Buco del 26 febbraio e 1 aprile 2022**: si colma? Proposta: no; in quelle ore niente riempimenti né stop, all'ora dopo vale l'apertura; senza chiusura
   alle 23:00 la moneta non dà segnale il giorno dopo; si conta.
3. **Monete quotate da meno di 30 giorni** nell'universo (17% delle entrate di A): le regole non chiedono una storia minima. Proposta: restano, con
   la media del volume sui giorni che hanno.
4. **Definizioni del segnale**. Proposta: interesse aperto di un'ora = ultima riga con orario prima della sua fine; inizio = quella dell'ora 23 di due giorni
   prima, fine = quella dell'ora 23 di ieri (tutte e due obbligatorie, altrimenti fuori); ore mancanti in mezzo = valore precedente; 24 variazioni, ognuna pesata sul prezzo tipico della sua ora;
   nessuna pulizia dei salti; chi non ha il dato non si sostituisce con la centunesima; stablecoin fuori: USDC, BUSD, TUSD, FDUSD, USDP, DAI, EUR, GBP.
5. **Sostituzione**. Proposta: il segnale nuovo tiene il posto del vecchio ordine e riparte da 72 ore; se il prezzo è già al nuovo P o sotto, il vecchio si toglie e non se ne mette un altro.
6. **Ritiro**. Proposta: «al livello di partenza o sotto» si guarda a ogni ora di vita dell'ordine con il valore di quell'ora, il ritiro vale dall'ora dopo;
   un riempimento nella stessa ora conta; dato mancante = nessun ritiro.
7. **Posti, uscita e stop**. Proposta: alle 00:00 prima escono le posizioni e scadono gli ordini, poi entrano i segnali; uscita all'apertura dell'ora d'entrata + 24;
   se manca la candela, prima apertura successiva, se non ce ne sono più l'ultima chiusura; stop colpito se il minimo è al livello o sotto; funding dei regolamenti
   dalla fine dell'ora d'entrata fino all'istante d'uscita compreso; dove mancano i regolamenti (vedi «Dati») zero, contato.
8. **5% di quale capitale** e conto ora per ora. Proposta: valore del conto alle 00:00 del giorno in cui nasce o si sostituisce l'ordine, con le posizioni valutate all'ultima
   chiusura; conto ai minimi = cassa più tutte le posizioni al minimo dell'ora (chi esce in quell'ora, al prezzo d'uscita); serie giornaliera valutata alla chiusura delle 23:00.
9. **Controllo 1**. Proposta: `E` pesato sul volume in monete delle 24 ore; scelta dei 20 per salita di prezzo; libro suo; servono comunque i dati di interesse aperto
   (compresi i giorni in cui cala); confronto del netto medio per entrata in percentuale della posizione, costi e funding compresi, sui tre anni insieme e per anno,
   contro la variante con e senza ritiro; si scrive che il controllo lascia fuori segnali per il tetto e le varianti no.
10. **Controllo 3**. Proposta: interesse aperto a fine dell'ora d'entrata + 2 contro fine dell'ora d'entrata − 1, calo di almeno 5%.
11. **Settimane**. Dal 3 gennaio 2022 al 29 dicembre 2024 sono 156, ultimo lunedì 23 dicembre 2024. Proposta: 1-2 gennaio 2022 e 30-31 dicembre 2024 fuori dalla serie
    dell'esame, riportati a parte. Con 156 settimane il t da 3 richiede uno Sharpe annuo di circa 1,73 (formula semplice; il t robusto può differire).
12. **Esame**: `asticella.esame` legge anche le serie di altre prove per i numeri non ufficiali. Proposta: salvare e stampare solo la parte `in_vigore` della candidata.

## Cancello
Basta: il minimo è 162 entrate in un anno (A, 2024), contro la soglia di 30. Le entrate sono distribuite su almeno 43 settimane per anno.
Non chiede di più, e non serve cambiarlo. Il controllo non ha un suo minimo; i casi sono 297-952 entrate per anno.

## Tempo per il calcolo
I dati sono in casa. Codice, calcolo, controlli, due righe nel registro e rapporto: circa 20-30 minuti miei. Nessun processo pesante fra le 23:55 e le 01:45 UTC.
