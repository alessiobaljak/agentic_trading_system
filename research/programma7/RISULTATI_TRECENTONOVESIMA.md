# Risultati della prova 309: i compagni di notizia (29 dicembre 2026)

## Riepilogo
**Non promettente.** Si giudica solo C: netto -7,0% l'anno, 2021 in forte perdita, t robusto -0,56, probabilità che non sia fortuna 0,29. A e B sono calcolate e riportate senza verdetto (sotto il cancello). Solo 2021-2024 (208 settimane, lunedì dal 4 gennaio 2021 al 23 dicembre 2024); il 2025-2026 non è stato visto.

## La prova come è scritta e scala di tempo
`TRECENTONOVESIMA.md`, commit 1dc47d8 (con «Chiuso prima del calcolo»). Settimanale: scosse da lunedì a domenica, entrata all'apertura del lunedì dopo (00:00 UTC), ogni gruppo tenuto 4 settimane, quattro gruppi sovrapposti, un quarto ciascuno. Esame: `asticella.esame(...)["candidate"]["309_C"]["in_vigore"]`.

## Implementazione
`trecentonovesima.py` (non committato; il commit nel registro è quello delle regole, 1dc47d8). Dati: `vault.pannello_sviluppo`; conto `terza.conto`, costi `seconda.costi_moneta`, funding del pannello. Archivio CoinDesk Data, revisione d7bbdb7360291a81328d121080102f86258139b9, sha256 d17b24d672c6e343ce43e267c2ab5c37438edbb88004d8548e626ba28bd2339c. Per riprodurre: `python3 -m research.programma7.trecentonovesima --archivio <file>` (senza `--registra`). Nessun caso, nessun seme.
**L'archivio non è nel percorso della 138** (`research/data/notizie_coindesk/`): il comando che ce lo copiava è stato negato dal sistema; è stato letto dalla cartella temporanea della sessione e va riscaricato per rifare il conto.

## Varianti provate
3 (A, B, C), ognuna calcolata una volta, registrate in `research/trials/trecentonovesima.csv`. Nessun ritocco dopo i numeri.

## Risultati
Netto annuo = media settimanale per 52 (somma, non composto). Funding e costi: positivo = pagato.

| | A | B | C |
|---|---|---|---|
| netto annuo | -2,3% | -0,8% | -7,0% |
| conto composto a fine periodo | -8,9% | -3,5% | -32,6% |
| Sharpe (52 settimane) | -0,62 | -0,17 | -0,30 |
| discesa più grande | -12,4% | -14,1% | -50,0% |
| 2021 | -7,0% | -0,7% | -64,9% (composto -50,4%) |
| 2022 | -2,9% | -5,4% | +16,0% (+15,0%) |
| 2023 | 0,0% (mai investita) | -0,3% | +11,6% (+11,3%) |
| 2024 | +0,8% | +3,3% | +9,1% (+6,2%) |
| settimane investite 2021/22/23/24 | 4/8/0/27 | 4/8/8/27 | 52/52/51/52 |
| settimane con 5 monete sul lato richiesto | 0/4/0/9 | 0/4/4/9 | 52/50/41/52 |
| esposizione lorda media | 0,06 | 0,07 | 0,84 |
| ricambio a settimana (all'anno) | 0,03 (1,7) | 0,04 (1,8) | 0,23 (11,8) |
| costi all'anno | 0,12% | 0,12% | 0,80% |
| funding all'anno | -0,05% | -0,07% | +0,51% |
| netto annuo con costi doppi | -2,4% | -0,9% | -7,8% |

Lati (all'anno):

| | prezzo | costi | funding | netto | netto 2021/22/23/24 |
|---|---|---|---|---|---|
| B, monete comprate | +1,1% | 0,07% | +0,24% | +0,75% | -0,7 / -7,2 / +4,5 / +6,4 |
| B, Bitcoin venduto | -1,8% | 0,05% | -0,32% | -1,5% | 0 / +1,7 / -4,8 / -3,1 |
| C, monete vendute | -20,3% | 0,63% | -4,95% (incassato) | -16,0% | -83,2 / +58,4 / -9,4 / -29,6 |
| C, Bitcoin comprato | +14,5% | 0,17% | +5,46% | +8,9% | +18,3 / -42,4 / +21,1 / +38,7 |

A non ha copertura in Bitcoin: il suo netto è tutto lato monete.

### Esame di C
* t robusto -0,56 (semplice -0,60); probabilità che non sia fortuna 0,29; anni positivi 3 su 4 (manca il 2021). Controllo con 13 ritardi: t -0,57.
* Regola di prima, non ufficiale: probabilità 0,00, non passa.
* Senza le 5 settimane migliori (lunedì 17 maggio 2021 +12,1%, 13 marzo 2023 +9,1%, 9 maggio 2022 +8,1%, 8 aprile 2024 +7,8%, 7 giugno 2021 +7,6%): netto -18,7% l'anno, composto -56,1%, Sharpe -0,87; anni -88% / +8% / +2,6% / +1,3%.
* La settimana peggiore è -11,0% (4 novembre 2024).

### Conteggi
* Scosse 2021-2024: in su 946 / 471 / 500 / 616 (le 5 del 30-31 dicembre 2024 non entrano in nessun gruppo), in giù 57 / 100 / 57 / 73.
* Compagne medie per scossa: 1,2 / 1,2 / 1,8 / 4,0.
* Gruppi con almeno 5 comprate e 5 vendute: 0 / 1 / 0 / 3 su 52 l'anno.
* Articoli fino al 2024: 224.604; scartati per più di 5 monete: 4; sigle abbinate: 127.

## Variante migliore e sua sensibilità
Nessuna variante è positiva. B è la meno negativa ma è quasi sempre in contanti e non è giudicabile. Non ci sono varianti vicine dichiarate: nessuna sensibilità sui rendimenti.

## Anomalie e limiti (ciò che non torna)
* Le etichette delle monete dell'archivio non sono dimostrabilmente di allora (righe riscritte fra dicembre 2024 e febbraio 2025).
* Il filtro «più di 5 monete» non scarta quasi nulla; un terzo dell'universo non è mai citato.
* Buchi del pannello il 26-28 febbraio e l'1-2 aprile 2022 (backlog P60 e P65): in quei giorni non nascono scosse e il rendimento del pannello è zero.
* Le scosse del 2022 sono 471 in su e 100 in giù contro le 447 e 99 delle regole; gli altri anni sono identici.
* Le regole, in «Chiuso prima del calcolo», citano per A i conteggi 0/1/1/9, che venivano dall'altra lettura del lato vuoto; con la lettura scelta sono 0/4/0/9. Non cambia niente: A resta sotto il cancello.
* Nel lato venduto ci sono salite enormi e vere (Dogecoin +323% e +333% in una settimana del 2021, Shiba +206%); il peso era fra 0,8% e 1,7%.
* Durante il lavoro il sistema ha negato due comandi: uno che, insieme al codice dell'esame, leggeva le prime righe del registro di un'altra prova (non letto, non ripetuto); uno che copiava l'archivio in `research/data`.
* La funzione ufficiale dell'esame carica da sola le serie delle altre prove per i numeri non ufficiali; non sono stati stampati né salvati.
* `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 39 passati.

## Varianti non previste che proporrei
Nessuna.

## Letture delle regole scelte (oltre a quelle chiuse prima del calcolo)
1. Universo: mediana dei 30 giorni prima, 90 chiusure fino al giorno prima, prezzo ieri e oggi.
2. Scossa: deviazione dello scarto dalla mediana, almeno 60 valori su 90; nessun rendimento dopo un giorno mancante.
3. Bitcoin ed Ether possono essere scosse; articoli dei giorni da g-90 a g-1; compagna nell'universo del giorno della scossa; ogni scossa conta una volta.
4. Sigla assegnata alla colonna che ha il prezzo quel giorno; nessuna aggiunta a mano per i cambi di nome.
5. Si compra solo se c'è l'apertura del lunedì d'ingresso. Una posizione già aperta si chiude solo se la moneta non ha alcun prezzo nei 7 giorni dal lunedì (un buco di pochi giorni non è una rimozione).
6. Tetto del 10% sul peso netto, eccesso in contanti; la copertura in Bitcoin vale quanto il lato monete dopo il tetto.
7. Nessun costo di chiusura delle posizioni ancora aperte alla fine (come `terza.conto`).
8. «Settimane investite»: almeno una moneta (Bitcoin di copertura escluso).

## Domande aperte
Nessuna per il verdetto.
