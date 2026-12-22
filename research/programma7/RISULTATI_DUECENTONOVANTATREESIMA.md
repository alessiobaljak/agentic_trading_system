# Prova 293: inclinare i due lati di F5 con il clima del mercato

22 dicembre 2026. Solo periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024 (1456 giorni, 208 settimane).

## Riepilogo
**Nessuna delle 3 varianti è promettente** secondo l'esame scritto prima.
* IL-A (ampiezza) e IL-B (indice): peggio di F5 in tutti i 6 punti, con discese del 75-80% e 12-18 stop.
* IL-C (F5 con la tendenza, lati in proporzione alle monete rimaste): guadagna più della sua base (punto 1 sì), ma con più rischio;
  punti 2-6 no. La «lettura scritta prima» per IL-C (passa 2 e 4 ma non 1) non si applica: è il caso opposto.

## La prova come è scritta, e scala di tempo
«`q` = quota del capitale lordo (300%) che va al lato comprato; il venduto ha `1-q`.»
* IL-A: «quota delle monete dell'universo del giorno con la chiusura di ieri sopra la media delle proprie ultime 20 chiusure»,
  `q` fra 0,25 e 0,75.
* IL-B: «sopra la media dei suoi 20 giorni `q = 2/3` (200% e 100%), altrimenti `q = 1/3`» (indice a pesi uguali).
* IL-C: «`q = nC/(nC+nV)`, limitata fra 0,25 e 0,75».

Scala: decisione del lunedì, conto ora per ora (candele a 1 ora). Stop del conto vero −35%, costi e funding del motore ufficiale.
Regole: 87ea66f, con «Chiuso prima del calcolo» in 7b7489a.

## Implementazione
`research/programma7/duecentonovantatreesima.py` (**non ancora committato**: nel registro il commit è 7b7489a, quello delle regole). Motore
e misure importati dalle prove 257, 275, 278 e 289, senza modifiche. Nessun sorteggio (seme 0).

Cancello di partenza: F5 e F5 con la tendenza ridanno i file salvati, differenza di capitale finale 0.
Cancello 0: passato (netta media 129, 100 e 62 punti; soglia 30).

## Varianti provate
**3**: IL-A, IL-B, IL-C. Registro: `research/trials/duecentonovantatreesima.csv` (29 righe: controlli, riferimenti, varianti, errori,
sintesi). Al primo giro le 3 varianti si sono fermate per un errore nel **mio** codice (chiamavo la funzione del costo limite del file
sbagliato) dopo aver calcolato e registrato IL-A, IL-B, IL-C e le ferme: quelle righe restano, comprese le 3 con esito ERRORE. Il secondo
giro, con la sola correzione del nome della funzione, è quello completo.

## Risultati

| | F5 (base di A e B) | IL-A | IL-B | F5 con la tendenza (base di C) | IL-C |
|---|---|---|---|---|---|
| guadagno composto 2021-2024 | +2821% | +2805% | +982% | +9056% | +17854% |
| guadagno composto 2022-2024 | +467% | +279% | +34% | +2441% | +3900% |
| Sharpe 2022-2024 / 2021-2024 | 1,83 / 2,15 | 0,94 / 1,31 | 0,51 / 1,12 | 2,43 / 2,33 | 2,06 / 2,08 |
| discesa oraria più grande | −43,0% | −80,4% | −75,0% | −37,8% | −48,0% |
| 2021 | +415% | +667% | +706% | +260% | +349% |
| 2022 | +58% | +15% | +31% | +142% | +174% |
| 2023 | +50% | −6% | −15% | +191% | +146% |
| 2024 | +139% | +251% | +20% | +262% | +495% |
| somma dei giorni in perdita 2022-2024 | −6,39 | −18,52 | −15,05 | −8,12 | −11,74 |
| giorni sotto −4,5% (21-24 / 22-24) | 25 / 14 | 213 / 152 | 162 / 107 | 48 / 27 | 110 / 76 |
| giorno peggiore | −16,2% | −39,5% | −25,4% | −16,2% | −20,2% |
| stop del conto vero | 2 | 18 | 12 | 2 | 8 |
| peso massimo di una moneta | 66% | 97% (1 settimana oltre 90%) | 87% | 77% | 69% |
| spese l'anno | 4,9% | 7,5% | 6,1% | 7,2% | 7,4% |
| senza le 5 settimane migliori 2022-2024 | +198% | −40% | −67% | +722% | +616% |

Monete per lato (medie): 24,6 e 24,6 (F5, IL-A, IL-B); 17,9 e 19,2 (con la tendenza, IL-C).

### Esame, punto per punto

| punto | IL-A | IL-B | IL-C |
|---|---|---|---|
| 1. composto più alto e in 2 anni su 3 | no (1 anno su 3) | no (0 su 3) | **sì** (2 su 3) |
| 2. Sharpe non più basso | no | no | no |
| 3. perdite più piccole | no | no | no |
| 4. discesa non oltre 3 punti più profonda | no | no | no |
| 5. esame in vigore e nessun anno negativo | no | no | no |
| 6. sopra il 90-esimo delle spostate e sopra la ferma | no | no | no |

Esame in vigore (mazzo: 738 serie, 246 famiglie):

| | probabilità che non sia fortuna | t robusto | settimane efficaci | motivo | regola fino al 27 novembre (non ufficiale) |
|---|---|---|---|---|---|
| IL-A | 0,25 | 2,50 | 200 | 2023 negativo, t sotto 3, probabilità sotto 0,80 | 0,07 |
| IL-B | 0,16 | 2,04 | 185 | 2023 negativo, t sotto 3, probabilità sotto 0,80 | 0,03 |
| IL-C | 0,72 | 3,68 | 198 | probabilità sotto 0,80 | 0,42 |

### Controlli

| | IL-A | IL-B | IL-C |
|---|---|---|---|
| q media (2022-2024) | 0,461 | 0,498 | 0,471 |
| inclinazione ferma: composto 2022-2024 (variante) | +455% (+279%) | +467% (+34%) | +2203% (+3900%) |
| inclinazione ferma: Sharpe / discesa | 1,54 / −50% | 1,81 / −44% | 2,23 / −37% |
| settimane spostate: percentile della vera | 63 | 42 | 82 |
| senza stop: vera / mediana / 90-esimo delle spostate | +116% / +9% / +908% | +118% / +166% / +1253% | +2943% / +1155% / +4136% |
| differenza con la base, media a settimana 2022-2024 (t) | +0,5% (0,47) | −0,5% (−0,57) | +0,7% (1,01) |
| correlazione (variante − base) con F5, 2022-2024 | 0,02 | −0,09 | 0,02 |
| correlazione per rango di q con F5 della stessa settimana | −0,02 | −0,03 | −0,12 |

### Settimane del Bitcoin (media a settimana; fra parentesi il composto di quelle settimane)

| | F5 | IL-A | IL-B | F5 con la tendenza | IL-C |
|---|---|---|---|---|---|
| oltre +5%, 2021-2024 (52 settimane) | +1,3% (+66%) | +3,9% (+173%) | +2,7% (+93%) | +0,7% (+14%) | +2,4% (+90%) |
| sotto −5%, 2021-2024 (40) | +4,4% (+404%) | +7,3% (+644%) | +3,7% (+168%) | +5,5% (+620%) | +8,5% (+1593%) |
| oltre +5%, 2022-2024 (35) | +0,9% (+29%) | +2,1% (+19%) | +1,2% (+7%) | +1,2% (+39%) | +3,4% (+121%) |
| sotto −5%, 2022-2024 (25) | +3,3% (+122%) | +7,3% (+266%) | +2,2% (+28%) | +5,4% (+245%) | +8,6% (+478%) |

## Variante migliore e sensibilità alle vicine
IL-C. Le regole non prevedono varianti vicine (finestra e limiti fissi): la sensibilità non si misura. Il suo vantaggio sulla base non si
distingue dal caso (t 1,0 sul 2022-2024; percentile 82 delle settimane spostate, soglia 90).

## Anomalie e possibili errori di motore o dati
* Chiusure mancanti per 38 monete il 26-28 febbraio e l'1-2 aprile 2022 (già in `docs/backlog.md`): tocca IL-A in 5 lunedì.
* `tests/test_asticella_mazzo.py::test_ogni_cartella_con_una_serie_salvata_e_letta` **ora fallisce** perché la cartella nuova
  `programma7/risultati_duecentonovantatreesima` non è nel mazzo: va aggiunta in `programma6/asticella.py` (le 3 serie `giorni_IL-*`,
  settimane composte, come la 289) dalla sessione principale. Gli altri 93 test lanciati passano.
* Nessun errore trovato nel motore o nei caricatori: le spese del calcolo senza stop coincidono con quelle del motore.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Il mazzo dell'esame va aggiornato con le 3 serie della 293 (sessione principale): finché non si fa, il test sopra è rosso.

## Letture delle regole scelte
Le 16 della verifica (`verifica_duecentonovantatreesima.md`), accettate nelle regole. In più, fatte scrivendo il codice:
* «Senza le 5 settimane migliori» si riporta per il 2022-2024 nella tabella (il 2021-2024 è in `tabella_varianti.json`).
* La discesa e il punto 4 di IL-C si confrontano con F5 con la tendenza.
* Il percentile è la quota di spostamenti con composto strettamente sotto quello della variante vera.
* I file si chiamano `base_F5`, `base_F5T`, `ferma_*`, `spostate_*`, `quote_q` e `giorni_IL-*` (solo le varianti cominciano con `giorni_`).

Tempo di calcolo del giro completo: 376 secondi.
