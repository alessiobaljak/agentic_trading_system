# Prova 25 bis: «prezzi pigri» (25/12/2026). Fermata ai controlli: nessun rendimento calcolato

## Riepilogo
* **Il controllo di copertura non passa per la versione fissata V0**: nel 2016 la coppia di voci dei rischi copre il **68,8%** del peso dell'universo, sotto la soglia del 70% (lettura severa scritta prima, punto 19 di `AMBIGUITA_BIS.md`).
* Come da regole e incarico il conto non è stato scritto né eseguito: **nessun rendimento, nessuna base, nessun esame, nessuna misura a pesi uguali, nessun rimescolato**. Nessuna probabilità di battere il confronto: non esiste.
* Esito secondo l'esame scritto prima: **non valutata** (non è «bocciata»).
* Controlli 2 e 3 superati. Il controllo 4 non ha soglia: riportato.

## La prova come è scritta, e scala di tempo
Da `REGOLE_BIS.md` (decisione a fine mese, scambio all'asta di chiusura; conto giornaliero; sviluppo dal 2016 al 31/12/2024):

> **Segnale
> Coppia: il 10-K e quello precedente della stessa società, accettato 365 ± 90 giorni prima. Somiglianza:
> * coseno con peso tf-idf, idf calcolato **solo** sui 10-K accettati nei 365 giorni prima del documento nuovo;
> * Jaccard fra gli insiemi di parole, tolte quelle presenti in oltre il 90% dei documenti degli stessi 365 giorni.
> **Cambiatore**: la società il cui ultimo 10-K ha somiglianza sotto il 20° percentile di tutte le coppie accettate nei 365 giorni prima. Vale fino al 10-K dopo, al massimo 455 giorni. Senza coppia o senza la voce: **non** è un cambiatore (resta nella cesta).
> Quando si sa: all'ultima seduta di ogni mese si usano i soli documenti accettati entro le 15:30 di New York; si scambia all'asta di chiusura di quel giorno.
> 
> **La cesta (comune alle versioni)
> Peso proporzionale alla mediana del controvalore scambiato nelle 252 sedute fino al giorno prima, tetto 5% per titolo; il peso dei cambiatori si ridistribuisce. 100% del conto al posto dello SPY, nessun debito né vendite allo scoperto. Ribilancio mensile.
> **Versione base** di ciascuna: la stessa cesta, stessi giorni e stesse spese, **senza escludere nessuno**.
> 
> **Versioni: 4
> | Versione | Parte | Somiglianza | Universo |
> |---|---|---|---|
> | **V0 fissata** | rischi | coseno | 500 |
> | V1 | testo intero | coseno | 500 |
> | V2 | testo intero | Jaccard | 500 |
> | V3 | rischi | coseno | 501-1.500 (altri titoli, conferma) |
> 
> **Controlli prima di ogni rendimento (se uno fallisce, ci si ferma e si scrive)
> 1. Copertura, per ogni anno 2016-2024: almeno il **70%** del peso dell'universo ha una coppia di 10-K; la voce dei rischi si trova in almeno il 70% dei documenti. Sotto il 70% sul testo dei rischi, V0 e V3 non si calcolano e **non** si sostituisce la versione fissata.
> 2. Estrazione a campione: 50 documenti a caso (seme 25) riscaricati, lette a mano le prime e ultime 200 lettere della voce dei rischi: almeno 45 giuste.
> 3. 20 ore di accettazione confrontate con la pagina della SEC; errori di scarico (`errori_*.csv`) contati.
> 4. Quota dei cambiatori per mese e settore, senza prezzi: se un settore fa oltre la metà dei cambiatori lo si scrive.
> 
> **Esame e lettura, scritti prima
> Sviluppo dalla prima seduta utile del 2016 (dipende dai 10-K del 2015; il 2016 parziale si riporta) al **31/12/2024** (`ricerca/vault.py`).
> `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`prova_001/esame.py`), e lo stesso con confronto la versione base.
> La **V0** passa solo se valgono tutte:
> 1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
> 2. rende più della sua base, con la differenza positiva in almeno 6 anni su 9 e t robusto della differenza almeno 2;
> 3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (`stock/README.md`): lo Sharpe sopra quello dello SPY e la serie differenza; lo stesso contro la base.
> V1-V3 si riportano; non sostituiscono la V0. Esame intero (anni, t da 3) riportato accanto.
> **Rimescolati**: 20 volte le somiglianze di V0 si rimescolano fra le società che hanno depositato nello stesso mese. La prova vale solo se le condizioni 1-3 passano al massimo 1 volta su 20 e la differenza vera contro la base supera il 95° percentile.

## Implementazione
`bis_dati.py` (barre Alpaca 2015-2024 in `dati/p025bis`, 3.158 simboli; aste di chiusura già tutte presenti), `bis_segnali.py` (somiglianze, cambiatori, pesi, controlli 1 e 4), `bis_controlli.py` (controlli 2 e 3), `bis_test.py` (eseguito: 6 superati su 6).
Testi: `dati/bilanci2` (25.246 documenti, nessun file di errori). Nessun commit; impronta dei file nel registro.

## Controlli
### 1. Copertura (peso dell'universo con una coppia di 10-K valida, media delle decisioni dell'anno, %)
| Anno | Documenti con voce dei rischi % | V0 (rischi, 500) | V1 e V2 (testo intero, 500) | V3 (rischi, 501-1.500) |
|---|---|---|---|---|
| 2016 | 98,2 | 68,8 | 74,3 | — |
| 2017 | 98,2 | 79,5 | 84,6 | 72,4 |
| 2018 | 98,1 | 80,9 | 85,6 | 74,6 |
| 2019 | 98,1 | 80,8 | 85,1 | 74,4 |
| 2020 | 98,3 | 81,6 | 85,5 | 76,2 |
| 2021 | 98,2 | 79,0 | 82,6 | 73,1 |
| 2022 | 98,7 | 84,3 | 87,4 | 74,2 |
| 2023 | 98,5 | 88,4 | 91,2 | 77,6 |
| 2024 | 98,7 | 89,7 | 92,5 | 79,2 |

La soglia è 70 in ogni anno. Sotto: solo V0 nel 2016. Voce dei rischi trovata nei documenti: sempre sopra il 95%. V3 non ha il 2016 (la sua tavola comincia a gennaio 2017). Il 2016 comincia ad aprile.
Nel 2016 la V0 passa da 62,0% (fine aprile) a 78,2% (fine dicembre); supera 70 da fine ottobre (`risultati_bis/controllo_copertura_mese.csv`).

| Motivo (peso senza coppia dei rischi, universo 500) | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| simbolo senza società | 13,2 | 11,5 | 12,3 | 11,9 | 10,9 | 13,1 | 9,7 | 7,9 | 6,6 |
| società senza alcun 10-K (estere e simili) | 0,3 | 0,2 | 0,2 | 0,2 | 0,1 | 0,1 | 0,1 | 0,1 | 0,3 |
| nessun 10-K negli ultimi 455 giorni fra quelli scaricati | 0,5 | 0,4 | 0,9 | 1,4 | 0,5 | 1,3 | 0,5 | 0,2 | 0,2 |
| deposito condiviso assegnato a un altra società | 1,2 | 2,2 | 0,3 | 0,2 | 0,3 | 0,2 | 0,2 | 0,2 | 0,2 |
| coppia del testo intero ma voce dei rischi mancante | 5,5 | 5,1 | 4,7 | 4,3 | 3,9 | 3,6 | 3,1 | 2,8 | 2,8 |
| ultimo 10-K senza il precedente | 10,4 | 1,0 | 0,8 | 1,3 | 2,7 | 2,7 | 2,1 | 0,5 | 0,2 |

Voci grosse del 2016: simbolo che non si lega a una società (Meta 2,3% del peso, Alphabet classe A 1,2%, Alibaba 0,8%); ultimo 10-K senza il precedente, perché i testi partono dal 2015 e il 10-K del 2014 di Apple (e altri con esercizio che non chiude a dicembre) non c'è (Apple 2,1%); voce dei rischi mancante (General Electric, Wells Fargo, Citigroup, Johnson & Johnson, McDonald's).

### 2. Cinquanta documenti a caso (seme 25), lettura a mano di inizio e fine: **50 giuste su 50** (soglia 45)
Letti dal testo salvato, senza richieste alla SEC; il numero di parole rifatto è uguale a quello salvato in 50 casi su 50. Due casi (21 e 32) cominciano con le avvertenze sulle previsioni, che però nel documento stanno sotto l'intestazione 1A.
La lettura è di sole 200 lettere in testa e in coda: non vede buchi nel mezzo. Con i testi vecchi era fallito (34 su 50, `risultati_bis/controllo_campione_giudizio.csv`).

### 3. Ore di accettazione: 20 uguali su 20 alla pagina della SEC; file di errori dello scarico: nessuno.

### 4. Cambiatori per mese e settore (senza prezzi)
| Versione | Quota cambiatori media % | minima | massima | Peso nella cesta, media % | Mesi con un settore oltre metà |
|---|---|---|---|---|---|
| V0 | 14,8 | 9,3 | 18,8 | 14,0 | 62 su 104 |
| V1 | 12,2 | 8,4 | 17,6 | 11,0 | 65 su 104 |
| V2 | 13,6 | 6,7 | 24,3 | 16,0 | 2 su 104 |
| V3 | 13,7 | 11,9 | 16,3 | 13,4 | 71 su 95 |

| Versione | Industria manifatturiera: quota dei cambiatori % | quota dell'universo % |
|---|---|---|
| V0 | 51,3 | 34,5 |
| V1 | 51,7 | 34,5 |
| V2 | 41,8 | 34,5 |
| V3 | 52,5 | 31,3 |

Da scrivere come chiesto: nelle versioni V0, V1 e V3 l'industria manifatturiera fa **oltre la metà dei cambiatori** nel complesso (nell'universo pesa circa un terzo) e in molti mesi; nella V2 no.
Settori = divisioni del codice SIC. Nei primi 100 documenti con coppia la soglia del 20° percentile non è determinabile (meno di 100 coppie precedenti).

## Varianti provate
4 previste, **0 calcolate**; nessuna aggiunta. Registro: `varianti_bis.csv`.

## Risultati e variante migliore
Nessuno: il conto non è stato eseguito. Non c'è una variante migliore né una sensibilità.

## Anomalie e possibili errori di caricatore o dati (segnalati, non corretti)
1. **Depositi comuni a più società**: `scarica_bilanci.elenco()` tiene una sola società per codice di deposito (`drop_duplicates("acc")`), 815 documenti. Il peso scoperto attribuibile è fino a 1,2% nel 2016 e 2,2% nel 2017 (per esempio Alphabet classe C). Prova fatta solo in memoria: contandoli per tutte le società la V0 del 2016 salirebbe a **68,9%**, ancora sotto 70. Non cambia l'esito.
2. **Simbolo senza società** (6,6-13,2% del peso): il metodo scritto (moduli 3/4/5) non lega i simboli cambiati dopo (Meta era «FB») né le seconde classi (Alphabet A, Berkshire B) né gli stranieri.
3. **Testi solo dal 2015**: chi ha depositato nell'autunno 2014 non ha la coppia fino all'autunno 2016.
4. Il primo scarico dei testi scambiava i rimandi per titoli (già corretto in `dati/bilanci2`).

## Varianti non previste che proporrei (non eseguite)
Nessuna. 

## Domande aperte
1. La soglia «Copertura, per ogni anno 2016-2024: almeno il 70% del peso dell'universo ha una coppia di 10-K; la voce dei rischi si trova in almeno il 70% dei documenti. Sotto il 70% sul testo dei rischi, V0 e V3 non si calcolano» va letta come **peso con coppia dei rischi** (mia lettura scritta prima: V0 non passa, 68,8 nel 2016) o come **coppia di 10-K in generale** (testo intero 74,3% nel 2016) più voce trovata nei documenti (circa 98%), con cui tutti i controlli passerebbero? La decide chi ha scritto le regole; oggi può farlo senza aver visto alcun rendimento.
2. Se si legge nel primo modo, il 2016 parziale (da aprile) deve contare come un anno intero nella soglia del 70%?
3. V1 e V2 per le regole non dipendono dalla voce dei rischi: non le ho calcolate perché l'incarico dice di fermarsi se un controllo non passa. Vanno calcolate comunque, sapendo che non possono sostituire la V0?

## Letture delle regole
Tutte in `AMBIGUITA_BIS.md` (29 punti, scritti prima di coperture e rendimenti).
