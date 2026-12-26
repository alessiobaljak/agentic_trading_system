# Prova 191: la salita prima della decisione dell'agenzia dei farmaci. Risultati

## Riepilogo
**NON ESEGUITA: ferma ai controlli.** Il controllo 1 non è superato: **36 decisioni giuste su 50 (ne servono almeno 47)**. La copertura minima manca nel 2016
(26 decisioni nell'universo, ne servono 40). **Nessun rendimento è stato calcolato**: non ci sono tabella delle versioni, confronto con lo SPY, operazioni né rimescolati.
Il periodo chiuso non si apre. Non è un giudizio sull'idea: a fermarsi è il programma che legge i documenti, scritto in questa prova.

## La prova come è scritta
Regole: `REGOLE.md` (26/12/2026). Citazione: «50 date prese a caso lette sul documento: almeno 47 giuste (società, farmaco, data)» e «Controlli prima dei
rendimenti (se uno fallisce ci si ferma e si scrive)»; «Copertura minima: 40 decisioni l'anno nell'universo e 85% con prezzo. Sotto: "senza dati"».
Scala di tempo: eventi, conto giornaliero, sviluppo 2016-2024.

## Controlli

### 1. Lettura di 50 decisioni a caso (seme 191): NON superato
Lette da me (il modello che ha eseguito la prova) sul brano del documento: `risultati/controllo1_50.csv` (giudizio e motivo per riga).
* Giuste su tutti e tre i campi: **36 su 50**.
* Società e data: a mia lettura tutte le 50 date sono vere date di decisione di quella società. Gli errori sono nel **farmaco** e nell'**unione degli annunci**.
* Farmaco mancante, sbagliato o non un farmaco: 13 casi (per esempio «SIGNATURES» tre volte, «NEWSWIRE», «PRIME», «cholesterol», «COVID-», o il nome di un altro farmaco accanto alla data).
  Il quattordicesimo errore è l'unione di due farmaci di Merck (la data è di sotatercept, il nome è KEYTRUDA).
* Alcuni nomi giusti di farmaco li ho riconosciuti a memoria, non da un elenco ufficiale.
* Contate giuste ma con un difetto nella storia delle date: n. 3 (contiene la data di un altro farmaco), n. 26 (contiene una data che non è una decisione), n. 40 (indicazioni diverse unite).

L'errore nel farmaco non è solo di etichetta: il nome decide se una data nuova è un **rinvio** o una decisione diversa, quindi cambia entrate e uscite.
Unioni sbagliate viste: Bristol 2020 (quattro date di farmaci diversi diventate una), Merck (indicazioni di KEYTRUDA e sotatercept).

### 2. Conteggi e copertura (per anno della data di decisione; entrata a 30 sedute)
| Anno | Decisioni | Senza simbolo | Senza prezzo | Nell'universo | di cui sotto 20 milioni | Di società poi uscite |
|---|---|---|---|---|---|---|
| 2016 | 50 | 2 | 6 | **26** | 10 | 22 |
| 2017 | 57 | 2 | 5 | 44 | 13 | 23 |
| 2018 | 77 | 1 | 2 | 56 | 23 | 31 |
| 2019 | 70 | 0 | 1 | 43 | 12 | 24 |
| 2020 | 96 | 1 | 5 | 63 | 19 | 31 |
| 2021 | 95 | 0 | 1 | 70 | 22 | 19 |
| 2022 | 72 | 0 | 2 | 49 | 16 | 13 |
| 2023 | 91 | 0 | 3 | 65 | 23 | 12 |
| 2024 | 97 | 1 | 5 | 66 | 32 | 4 |

* Con prezzo: **675 su 705 (95,7%)**, soglia 85%: superata. «Senza prezzo» comprende i casi senza simbolo.
* Nell'universo: 482 in tutto (54 l'anno in media). **Il 2016 è sotto 40**; in parte può dipendere dalle barre Alpaca che cominciano nel 2016 (servono 20 sedute prima dell'entrata): quanto, non l'ho misurato.
* Questi conteggi ereditano gli errori di unione del controllo 1.

### 3. Niente prima dell'annuncio, niente dal 2025: superato per quanto calcolato
693 entrate previste (V0, su tutte le decisioni con data 2016-2024, prima dei filtri dell'universo), tutte con chiusura dopo l'ora di accettazione (`controlli.py`).
Ultimo documento 23/12/2024; prezzi scaricati fino al 31/12/2024. Le date di decisione nel 2025 annunciate entro il 2024 ci sono (sono date annunciate, non documenti né prezzi del 2025).

## Implementazione (nessun commit, come richiesto)
`scarica.py` (ricerca a testo pieno della SEC e testi), `eventi.py` (ora di accettazione, estrazione di data e farmaco, unione degli annunci), `dati.py` (simboli, campione, prezzi grezzi),
`controlli.py`, `test_prova191.py` (5 prove superate), `sviluppo_estrattore.py`, `risultati/controllo1_giudizi.py`, `registro.py`. Scelte sui punti ambigui: `AMBIGUITA.md` (27 punti).
Dati in `stock/ricerca/dati/p191/` (41 MB, ignorati da git). Seme 191.
**Non scritti**, perché la prova si è fermata prima: conto, lettura degli 8-K per le decisioni uscite prima, rimescolati, barre con dividendi (`all`).

Numeri dei documenti: 3.925 risultati della ricerca, 3.201 documenti (2.874 depositi), 3.200 letti; 2.279 con almeno una data; 767 decisioni (2015-2025) di 287 società,
125 con rinvio o anticipo, 42 senza farmaco; 732 con simbolo (278 simboli).

## Versioni provate
Nessuna calcolata. Le 4 versioni sono registrate in `varianti.csv` come «non calcolata».

## Risultati, versione migliore, SPY, operazioni, rimescolati, condizioni 1-5
Non calcolati. La V0 non ha né passato né fallito le condizioni.

## Anomalie e problemi aperti
1. **Estrattore del farmaco insufficiente** (mio): riconosce i nomi con regole di testo (marchio, codice, desinenze, maiuscole) e prende intestazioni come «SIGNATURES». Errore nel campione 14 su 50 (28%), unione sbagliata compresa.
2. **Unione degli annunci fragile** (mia): stesso nome di farmaco con indicazioni diverse, o nomi di altri farmaci vicini nel testo, fondono decisioni distinte e spostano le date.
3. **Copertura 2016**: 26 su 40. Con la lettura anno per anno la prova resta «senza dati» finché il 2016 non arriva a 40; con la media dei nove anni (54) la copertura passerebbe.
4. **Ritmo sulla SEC**: circa 0,9 richieste al secondo; dopo il riavvio, per meno di un minuto, due miei programmi hanno girato insieme (al massimo circa 1,8 al secondo, più l'altro agente).
5. Il controllo con la storia di git che le regole siano salvate non è stato fatto (la storia non si apre in questa area); ho verificato solo che `REGOLE.md` è nel repository e senza modifiche.
6. Un documento trovato dalla ricerca non è stato letto (`stock/ricerca/dati/p191/non_letti.csv`).
7. Il blocco delle aree ha fermato due miei comandi che scrivevano solo in `stock/` (nome di file relativo e un pezzo di codice scambiato per un percorso): riscritti con percorso assoluto o con lo strumento di modifica.

## Cose non previste che proporrei (non eseguite; decide la sessione principale)
* Riconoscere il farmaco contro un elenco ufficiale di nomi (per esempio quello dei farmaci dell'agenzia o delle sperimentazioni), unire gli annunci solo per stesso farmaco **e** stessa indicazione,
  poi **un campione nuovo di 50 con un seme nuovo**. È un secondo tentativo dopo un controllo fallito: va deciso e scritto prima, contando i tentativi.
* Scrivere nelle regole se i «40 l'anno» valgono per ogni anno o in media, e che cosa fare del 2016.

## Domande aperte
1. Si autorizza un secondo estrattore del farmaco, con un nuovo campione di 50 (seme nuovo), dopo che il primo ha fatto 36 su 50?
2. La copertura di 40 decisioni l'anno vale anno per anno (il 2016 ne ha 26) o in media (54)?

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md`. Le principali: data solo con giorno, mese e anno; annuncio usabile nel giorno se accettato prima delle 15:30; un rinvio a posizione aperta sposta l'uscita; 40 l'anno anno per anno;
i due numeri della probabilità come in `README.md`.
