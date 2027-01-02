# Prova 82, ricerca nei dati: risultati sul 2016-2020 (2 gennaio 2027, 13:52-15:45 UTC)

**Questi sono anni di ricerca**: le regole sono state scelte guardandoli. Il giudizio vero è sul 2021-2024, mai letto.

## 1. Riepilogo
* Tre ricette congelate in `ricette.py`, fatte con cinque gambe semplici. Tutti gli anni e tutti i dieci semestri del 2016-2020 in guadagno; con le spese doppie ogni anno resta in guadagno.
* La gamba che regge è una: **nei mercati mossi, quando un cambio col dollaro fa un movimento grande (oltre 2 volte il normale in 1-3 giorni), continua nello stesso verso per altri 2 giorni**. Sceglierla solo col passato, anno per anno, avrebbe dato Sharpe netto 1,07 con cinque anni su cinque in guadagno.
* **Avviso forte**: una ricerca larga uguale, fatta su segnali mescolati, trova anche lei cinque regole che messe insieme danno sul 2016-2020 uno Sharpe da 1,97 a 2,66 (i veri: 2,40). Quindi il bel guadagno degli anni di ricerca da solo non prova niente. A favore ci sono i controlli del punto 6.

## 2. La prova come è scritta
Terreno: candele da 1 a 4 ore di tutte le 48 coppie, tenute da poche ore a due settimane; ricerca 2016-2020, giudizio 2021-2024; conto 10.000 $, al massimo 5 volte, discesa fino al 30%. Regole salvate in git, impronta `a3d5dbd9`.

## 3. Le ricette (parole intere in testa a `ricette.py`)
| Gamba | Che cosa fa | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|---|
| A, il dollaro continua | 7 coppie maggiori, ogni ora dalle 8 alle 16 di New York, solo se le ultime 48 ore sono più mosse della media di 60 giorni: movimento di 24-72 ore oltre 2 volte il normale, non già in corsa da dieci giorni → si segue per 36-60 ore | 1 | 1 | 1 |
| G, lo strappo nella calma continua | 7 coppie delle emergenti, dalle 3 alle 11, solo con le ultime 48 ore calme: movimento di 4-12 ore oltre 2 volte il normale → si segue per 72-120 ore, al massimo una volta il conto per coppia | 0,8 | 0,8 | 0,8 |
| B, gli incroci simili tornano indietro | 10 incroci, ogni lunedì alle 8: contro il movimento di 3-6 mesi, per una settimana | 0,4 | 0,4 | – |
| D, la corona norvegese segue il dollaro australiano | alle 4, 8 e 12: movimento grande dell'australiano → corona nello stesso verso per 48-72 ore | – | 0,4 | – |
| E, nella calma il dollaro torna indietro | 7 maggiori: contro il movimento di 4-7 giorni se il mercato è calmo, per 96-120 ore | – | 0,25 | – |

## 4. Implementazione
`ricette.py` (il programma congelato, un file solo), `controllo_futuro.py`, `dentro_il_giorno.py`, `mescolate.py`. Ricerca: `prepara.py` (dai minuti alle ore), `lab.py`, `misure.py`, `catalogo.py`, `famiglie.py`, `ricerca_larga.py`, `classici.py`. Niente è salvato in git: lo fa la sessione principale. Serve la libreria `numba`. I numeri si rifanno con `PYTHONPATH=. python3 -m forex.ricerca.prova_082.ricette N` (circa un minuto); nelle ricette non c'è niente di casuale e niente che si riallena.

Versioni provate: circa 1.002.000 in 25 famiglie, più le ripetizioni su segnali mescolati; l'elenco è in `varianti.csv`. I conteggi delle famiglie fatte a griglia sono esatti, quelli delle gambe provate a mano (qualche centinaio) sono contati a fine lavoro.

## 5. Risultati delle ricette, 2016-2020
| | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| Punti l'anno, netti | 30,6 | 35,6 | 30,0 |
| 2016 / 2017 / 2018 / 2019 / 2020 | 42,4 / 16,7 / 36,1 / 14,2 / 46,5 | 58,3 / 9,0 / 33,8 / 28,6 / 53,9 | 32,1 / 16,4 / 33,2 / 17,3 / 54,4 |
| Prima di ogni spesa, per anno | 54,8 / 25,8 / 49,0 / 27,2 / 58,0 | 83,6 / 26,2 / 52,4 / 45,0 / 67,5 | 42,4 / 26,0 / 42,1 / 30,7 / 65,2 |
| Semestri, netti | 21,7 17,0 11,6 4,6 24,7 9,1 9,4 4,4 28,2 14,3 | 19,9 32,1 7,7 1,1 16,1 15,2 15,2 11,6 31,5 17,0 | 14,0 15,8 8,2 7,5 21,5 9,7 6,3 10,3 33,4 15,7 |
| Discesa più grande | −12,6% | −11,0% | −13,4% |
| Sharpe / t robusto (misure di `esame.py`) | 1,76 / 3,93 | 1,97 / 4,40 | 1,72 / 3,63 |
| Mesi in guadagno su 100; mese peggiore | 73; −8,4% | 73; −5,9% | 70; −8,7% |
| Giri completi in 5 anni (volte il conto) / ordini | 781 / 8.821 | 1.015 / 11.548 | 730 / 6.293 |
| Guadagno per giro, prima e dopo le spese (punti base) | 23,7 / 17,9 | 21,1 / 15,7 | 24,3 / 18,9 |
| Spese (differenza e scarto) in 5 anni, punti | 24,6 | 30,3 | 22,7 |
| Notti pagate / incassate, punti | 25,7 / 4,8 | 29,7 / 5,3 | 20,6 / 3,6 |
| Spese doppie: punti l'anno; t; per anno | 25,1; 3,33; 36,3 12,9 31,7 7,4 40,3 | 27,5; 3,55; 48,6 5,0 26,5 18,0 44,3 | 23,8; 3,01; 27,3 10,3 26,0 12,9 45,4 |
| Lira: 20 punti d'interesse in più per chi la vende | 29,1; 40,9 14,8 36,4 13,1 43,1 | 32,6; 52,8 7,3 34,0 23,5 50,7 | 26,4; 28,0 13,5 28,2 15,6 49,4 |
| Leva media / massima | 2,81 / 5,14 | 3,83 / 5,35 | 1,61 / 5,25 |
| Perdita peggiore dentro il giorno, minuto per minuto | −10,3% | −7,4% | −9,6% (tutte il 9 novembre 2016) |
| Coppie in guadagno | 22 su 24 | 22 su 26 | 14 su 14 |
| Guadagno che passa dal dollaro | 79 su 100 | 81 su 100 | 95 su 100 |
| Senza i 10 giorni migliori, per anno | 26,9 12,4 27,7 14,0 10,0 | 37,1 9,7 25,9 25,9 11,8 | 23,8 11,6 19,7 12,0 16,9 |
| Ordini rimandati perché mancava il prezzo | 51 | 56 | 33 |

Giorni da guardare (ricetta 1; fra parentesi il peggio dentro il giorno): 24 giugno 2016 −6,7% (−7,5%), 7 ottobre 2016 +0,2%, 9 novembre 2016 0,0% (−10,3%), 3 gennaio 2019 +0,5%, 19 marzo 2020 +5,1%. Il 15 gennaio 2015 è fuori dagli anni di ricerca; il 5 agosto 2024 è negli anni di giudizio.

Le gambe da sole nel conto vero, a peso 1 (punti l'anno; Sharpe; anni): A 23,7; 1,66; 34 22 17 16 30. G 9,5; 0,91; 0 −3 27 8 19. B 10,6; 0,72; 26 9 15 4 0. D 14,0; 0,99; 2 13 2 13 44. E 15,4; 0,75; 64 −14 22 14 4.

Sul 2013-2015 (spese non misurate, conto semplice, **già visto durante la ricerca**): A +16, −7, +8; G −2, +7, +19; B −3, −1, −5; D +15, +9, 0; E +8, −5, −17. Il 2014 è debole quasi ovunque.

## 6. Quanto c'è di vero: i controlli
* **La stessa ricerca su segnali mescolati** (spostati nel tempo di mesi, stessa forma e stesse ore), ricerca larga da 57.830 regole, 6 volte. Regole con 5 anni su 5 in guadagno e Sharpe oltre 1: vere 44; mescolate 26, 33, 25, 86, 4, 6. Le cinque migliori di gruppi diversi messe insieme: vere 2,40; mescolate 2,49, 2,66, 2,47, 2,44, 1,97, 2,38. **Scegliere guardando gli stessi anni non distingue il vero dal caso.**
* **Scelta col solo passato, famiglia per famiglia** (`famiglie.py`; 189 famiglie: tipo di segnale x gruppo x durata; ogni anno le 15 regole migliori degli anni prima, poi si guarda l'anno dopo). Famiglie con Sharpe netto oltre 0,5: vere **14**; mescolate, 8 volte, 0, 5, 4, 4, 2, 3, 3, 3. Media di tutte: vere −0,48; mescolate da −0,85 a −1,05. Le prime due vere sono tutte e due la gamba A: movimento in mercato mosso sulle 7 maggiori, tenuta 16-48 ore, **1,07** (0,8, 0,8, 1,2, 1,7, 1,3), e lo stesso senza il filtro, 1,00. Poi vengono la lira (0,65-0,95) e ancora le 7 maggiori. Il massimo fra le mescolate è però 2,10: una famiglia sola non basta a provare.
* **Lo stesso con il catalogo intero** (le 20 regole migliori del passato, tutti i gruppi insieme): vere 0,92 (0,84, 1,73, −0,48, −0,20, 2,38); mescolate, 8 volte, da −0,80 a −2,03. Con la ricerca larga, invece, la scelta fra tutti i gruppi insieme fa da −0,62 a 0,14: lì il passato non aiuta.
* **La regola A sulle coppie fuori dalle sette**, prese ogni anno solo se lì la stessa regola aveva già funzionato: Sharpe 0,83-0,99 negli anni dopo (quasi sempre zloty, fiorino, sterlina-yen, sterlina-canadese, canadese-yen). Aggiungerle alle sette non migliora il conto, quindi non sono nelle ricette.
* **Ogni gamba contro se stessa spostata nel tempo, 300 volte** (quante fanno meglio): A 0, D 0, G 3, E 5, B 10; ricette 0 su 300. Questo conto non corregge per tutte le regole provate prima.
* **Dose e risposta della gamba A** (7 coppie, 48 ore dopo, prima delle spese, punti base per forza del movimento): fino a 1 volta il normale 0,4-2; 1-1,5 volte 1,9; 1,5-2 volte 4,6; 2-2,5 volte 12,5; 2,5-3 volte 16; oltre 3 volte 22. Cresce senza salti.
* **Ritardo** (ricetta 1): ordini 1 ora dopo Sharpe 1,78, 4 ore 1,72, 8 ore 1,59, 24 ore 0,78. Non è un effetto dei prezzi di un minuto.
* **Nessuno sguardo avanti** (`controllo_futuro.py`): tagliando o sporcando il futuro in tre date le posizioni volute non cambiano di niente.
* **Due programmi diversi** (il banco della ricerca e `ricette.py`, scritto da capo) danno gli stessi anni entro pochi punti.
* **Controllo a mano**: tre ordini a caso (23 aprile 2019 USDCHF, 9 luglio 2019 AUDCAD, 14 settembre 2020 USDCHF) e tre notti (dollaro-yen ed euro-dollaro di mercoledì, dollaro canadese di giovedì): ora, prezzo, spesa e interesse rifatti uguali.

**La mia stima onesta**: negli anni di giudizio è ragionevole aspettarsi uno Sharpe fra un terzo e metà di quello visto, cioè 0,6-1. Con 0,8 la probabilità che tutti e quattro gli anni chiudano in guadagno è circa 4 su 10. È una stima, non un calcolo.

## 7. Sensibilità alle versioni vicine (ricetta 1, Sharpe; discesa)
Soglia di A 1,75: 1,51; 15%. 2,25: 1,72; 10%. Corsa di dieci giorni 1,25: 1,75; 2: 1,65; senza filtro: 1,58. Mercato mosso 0 (filtro tolto): 1,62; 0,9: 1,67; 1,1: 1,81; 1,2: 1,58. Soglia di G 1,75: 1,60; 2,25: 1,81. Calma 0,8: 1,89; 1: 1,54. Rischio 0,015: 1,81; 0,025: 1,68. Solo A: 1,66. Senza B: 1,72. Senza G: 1,79. Senza A: 1,14, con il 2017 a zero: è l'unica versione vicina con un anno non in guadagno. Alzare le quote non serve: il tetto di 5 volte è già toccato spesso.

## 8. Chi paga
* **A**: si vede che succede solo col dollaro (Sharpe medio 0,69 sulle 7 maggiori, 0,29 sulle altre col dollaro, −0,06 sugli incroci, misurato senza il filtro del mercato mosso), che cresce con la forza del movimento e che il guadagno matura fra le 2 e le 10 di New York, non di notte. Spiegazione probabile: dopo una notizia grossa chi deve coprirsi o spostare capitali lo fa nei due giorni dopo, non subito; paga chi si copre in ritardo e chi si mette contro. È una lettura: i dati non dicono chi sono.
* **G**: una notizia locale in un mercato poco seguito entra nel prezzo in giorni. Probabile, non dimostrato. Sulle maggiori e sugli incroci lo stesso segnale perde.
* **B**: due economie simili che si allontanano per mesi tornano verso il vecchio rapporto; paga chi ha spinto il cambio oltre. Debole.
* **D**: non si capisce bene. L'australiano è il più scambiato fra le monete delle materie prime e la corona si muove in ritardo. È nata da una griglia di 270.000 caselle che nel complesso non si distingue dal caso.
* **E**: non si capisce. Il 2016 pesa moltissimo.

## 9. Anomalie, errori e cose da sapere
1. La cartella `dati/p082/` ha superato per pochi secondi il limite di 1.500 MB (due file del catalogo per circa 3.700 MB): cancellati subito, ora 195 MB.
2. Per qualche minuto hanno girato tre processi miei invece di due; ho fermato i miei e ripreso con meno. Un mio calcolo in sottofondo è stato fermato dal sistema per mancanza di memoria e rifatto.
3. Il blocco ha fermato un comando che scriveva e lanciava miei file con il nome abbreviato: riscritto col percorso intero (`classici.py`), come dice l'incarico.
4. Ho chiamato le funzioni delle spese sulle date del 2021-2024 solo per controllare che non si fermino con un errore: nessun valore guardato, nessun prezzo letto.
5. Il segnale di G usa il prezzo di mezzo, quindi la tabella delle differenze, che contiene anche anni dopo: è l'eccezione ammessa dalla scheda. Con il prezzo di vendita G rendeva un po' meno (Sharpe 0,82 invece di 0,95, prima di abbassare il tetto).
6. Gli ordini sono tanti (circa 7 al giorno nella ricetta 1) perché le fette si aprono e chiudono a ogni ora; i più piccoli sono da 1.000 unità.
7. Le spese della tabella sono medie dell'ora: subito dopo un movimento grande la differenza vera può essere più larga. Il conto con le spese doppie serve a questo.
8. L'elenco dei file di git mi ha mostrato i nomi dei file di un'altra prova in corso (nessuno aperto). Dopo ho ancora aggiunto il filtro «mercato mosso» alla gamba A: veniva dai miei calcoli, non da quei nomi.

## 10. Versioni che proporrei (non eseguite)
Se A reggesse al giudizio, la domanda seguente è se lo stesso seguito si vede anche nei volumi dei contratti a termine della borsa di Chicago.

## 11. Domande aperte
1. Le ricette 1 e 3 si somigliano molto (hanno in comune A e G): la sessione principale può decidere di giudicarne due invece di tre.
2. D ed E stanno solo nella ricetta 2 perché le prove a loro favore sono deboli: va bene che il giudizio le veda insieme alle altre?

## 12. Che cosa non è verificato
Il programma con i dati fino al 2024 (non l'ho lanciato, come da regola); il confronto dei prezzi con una seconda fonte; gli interessi veri sulla lira, che nel 2018-2019 erano lontani da quelli ufficiali; il riempimento al sesto minuto dell'ora su un conto vero. Alcune ricerche nate in file di lavoro (finestre orarie, modelli, legami in ritardo) non sono state ricopiate nella cartella: nel registro c'è quante versioni avevano, ma per rifarle bisogna riscriverle.

## 13. Fatti per la scheda
* Sulle emergenti fra le 15 e le 23 di New York il prezzo di vendita scende anche solo perché la differenza si allarga: un movimento di poche ore che comincia di sera va misurato sul prezzo di mezzo (2 gennaio 2027).
* Legame su finestre di 4 ore fra coppie e borsa americana, media 2016-2020: australiano-yen 0,57, canadese-yen 0,53, dollaro-yen 0,40, dollaro-peso −0,40, euro-australiano −0,36, euro-dollaro 0,03 (2 gennaio 2027).

## 14. Letture scelte
In `AMBIGUITA.md`, con dove sta ogni spesa.
