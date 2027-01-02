# Prova 85: ventuno segnali deboli in un conto solo. Risultati 2016-2024

2 gennaio 2027. Regole: `REGOLE.md` (commit 70d31c4b). Letture scelte: `AMBIGUITA.md`. Registro: `varianti.csv`. Nessun dato dal 2025 in poi nei conti.

## Riepilogo
**Esame intero: no** per tutte e tre le versioni. La versione A (quella che si giudica) perde l'1,99% l'anno dopo le spese, cinque anni su nove in perdita (2016, 2019, 2020, 2021, 2024).
Delle condizioni di fallimento della sezione 13: anni in perdita sì; solo il gruppo C (premi di rischio) da solo guadagna; i versi a caso fanno meglio di A 118 volte su 500 (limite 25).

| Condizione | A | B | C |
|---|---|---|---|
| Guadagno netto positivo | no (-1,99% l'anno) | no (-4,41%) | no (-1,12%) |
| Nessun anno in perdita | no (5 in perdita) | no (6) | no (5) |
| t robusto almeno 3 | no (-0,61) | no (-1,86) | no (-0,19) |
| Probabilità almeno 0,80 (3 versioni) | no (0,09) | no (0,00) | no (0,18) |

## La prova come è scritta
Quattordici valute contro dollaro, un solo scambio al giorno alle 10:30 di New York, 21 segnali (sei di lettura lenta, quattro di capitali lenti, sette premi di rischio, quattro conversioni a data fissa), quote fisse, tetti, soglia di 0,10 volte il conto, conto di 10.000 dollari. B impara le quote dal passato, C tiene una valuta solo con accordo alto.

## Implementazione
Cartella `forex/ricerca/prova_085/`; il salvataggio in git è della sessione principale.
`scarica.py` (dati), `segnali.py`, `motore.py` (posizioni e conto), `calcola.py` (versioni), `accanto.py`, `coppie.py`, `conteggi.py`, `controlli.py`, `a_mano.py`. Strumenti comuni usati senza modifiche: `dati.py`, `spese.py`, `esame.py`, `vault.py`.
Si rifà con: `python3 -m forex.ricerca.prova_085.scarica bce fred yahoo cleveland giappone norges conti_esteri bis calendario`, poi `conteggi`, `controlli`, `calcola`, `accanto`, `coppie`, `a_mano`. Seme 85.

Controlli prima dei rendimenti: conteggi della sezione 5 identici per A1, A2, A3; i quattro controlli della sezione 10 passati (dettaglio in `AMBIGUITA.md`). Tre operazioni a caso rifatte dai minuti: guadagno e interessi uguali al file (le quantità degli ordini sono prese dal programma; una delle tre è piccolissima, 0,006% del conto).

## Versioni provate
Tre: A, B, C. Nessun'altra versione. I conti "accanto" e le 41 coppie sono quelli scritti nelle regole, più i segnali da soli senza soglia (lettura 29). Tutto è stato calcolato due volte: la prima con un difetto nelle date (sotto).

## Risultati per versione (2016-2024)
| | A | B | C |
|---|---|---|---|
| Rendimento l'anno (composto) | -1,99% | -4,41% | -1,12% |
| Discesa più grande | -27,8% | -35,6% | -23,2% |
| Sharpe su 260 giorni | -0,21 | -0,62 | -0,07 |
| Mesi in guadagno su 100 | 50,0 | 42,6 | 54,6 |
| Oscillazione annua | 8,2% | 6,9% | 9,8% |
| Movimento dei prezzi, l'anno | -0,89% | -1,81% | -0,96% |
| Differenza dei tassi, l'anno | +2,95% | +1,16% | +3,73% |
| Margine dell'intermediario | -2,82% | -2,91% | -2,46% |
| Differenza fra i prezzi e scarto | -0,92% | -0,71% | -0,95% |
| Interessi incassati / pagati | +2,24% / -2,11% | +1,51% / -3,26% | +2,61% / -1,34% |
| Prima delle spese (prezzi e tassi) | +2,06% | -0,65% | +2,77% |
| Operazioni / ordini | 1.458 / 3.679 | 1.088 / 2.701 | 469 / 1.990 |
| Operazioni in guadagno | 45,7% | 42,5% | 46,9% |
| Leva media / massima tenuta | 2,45 / 5,25 | 2,37 / 5,34 | 2,16 / 5,38 |
| Giorno peggiore | -3,1% (26.3.2020) | -2,5% (3.6.2024) | -4,5% (3.6.2024) |
| Perdita peggiore dentro il giorno | -3,6% (9.11.2016) | -2,6% (3.6.2024) | -5,2% (24.6.2016) |

Le voci in percento l'anno sono somme dei giorni divise per gli anni; il rendimento composto è la prima riga.

Per anno (composto):
| Anno | A | B | C | A prima delle spese (somma) |
|---|---|---|---|---|
| 2016 | -11,90 | -13,18 | -19,23 | -9,08 |
| 2017 | +7,33 | +2,66 | +6,34 | +11,29 |
| 2018 | +13,69 | +3,64 | +17,23 | +17,37 |
| 2019 | -4,62 | -7,77 | -2,36 | -0,41 |
| 2020 | -7,05 | +2,74 | -11,82 | -3,91 |
| 2021 | -10,28 | -12,25 | -5,80 | -6,39 |
| 2022 | +2,34 | -1,33 | +6,75 | +6,52 |
| 2023 | +1,82 | -2,50 | +10,50 | +5,05 |
| 2024 | -6,30 | -9,77 | -6,16 | -1,93 |

Versione C: moltiplicatore 1,48 (oscillazione attesa media 2013-2015 6,3%, uguale ad A). Versione B, quote medie: massime D4 1,8, C7 1,5, A6 1,5, A4 1,5; quasi zero C1 e C2.

Per valuta, A (somma dei giorni sui nove anni, in punti del conto): ZAR +15,0; SEK +5,3; EUR +4,6; JPY +2,5; NOK -1,0; MXN -1,1; HUF -2,6; CZK -2,7; PLN -4,3; GBP -4,4; NZD -5,3; CHF -5,3; AUD -7,5; CAD -8,3. Totale circa -15: senza il rand la perdita raddoppia. B e C in `per_coppia.csv`. La gamba in dollari è la contropartita di tutte.

## I conti accanto (non decidono)
| Conto | L'anno | Sharpe | Anni in perdita |
|---|---|---|---|
| Gruppo A da solo (letture lente) | -1,10% | -0,41 | 6 |
| Gruppo B da solo (capitali lenti) | -1,99% | -0,37 | 5 |
| Gruppo C da solo (premi di rischio) | +1,86% | 0,40 | 2 (2020 -9,5; 2022 -0,0) |
| Gruppo D da solo (date fisse) | -1,33% | -0,31 | 6 |
| Senza A / B / C / D | -1,71 / -0,30 / -4,16 / -0,07% | | |
| Solo V9 | -2,51% | -0,26 | 7 |
| Senza B3 e C6 | -1,94% | -0,22 | 6 |
| Differenza fra i prezzi doppia | -2,63% | -0,29 | 5 |
| Tutti gli ordini un giorno dopo | -1,00% | -0,08 | 5 |
| Posizioni a 1.000 unità | -1,28% | -0,12 | 5 |

Senza un segnale alla volta, l'anno: A1 -1,21; A2 -1,91; A3 -1,65; A4 -2,08; A5 -1,81; A6 -2,80; B1 -2,73; B2 +0,01; B3 -1,13; B4 -1,31; C1 -3,02; C2 -2,43; C3 -1,47; C4 -1,63; C5 -2,92; C6 -2,03; C7 -2,23; D1 -1,91; D2 -1,19; D3 -1,65; D4 -1,57.

Segnali da soli, rendimento l'anno con soglia / senza soglia: A1 -0,31/-0,47; A2 -0,18/-0,57; A3 -0,38/-0,38; A4 +0,29/+0,44; A5 -0,11/-0,19; A6 +0,09/+0,14; B1 +0,37/-0,27; B2 -0,67/-2,05; B3 -1,34/-1,40; B4 -0,52/-0,56; C1 +0,11/+0,39; C2 0,00/+0,58; C3 -0,06/-0,27; C4 -0,23/-0,93; C5 -0,39/+0,39; C6 -0,34/-0,29; C7 -1,09/-0,44; D1 -0,13/-0,06; D2 -0,52/-0,61; D3 -0,36/-0,34; D4 -0,32/-0,34. Per anno, prima e dopo le spese: `conti_accanto_per_anno.csv`.

Legami fra i 21 (senza soglia): medi quasi zero ovunque (dentro C +0,05, dentro B -0,02, fra gruppi fra -0,01 e +0,00). Tabella in `legami_segnali.csv`.

**Versi a caso**: 118 conti su 500 fanno meglio di A (125 per Sharpe); le regole mettono il limite a 25. Il conto mediano a caso perde il 31% in nove anni, A il 16,5%; 34 su 500 guadagnano.

**Le 41 coppie da sole**: 11 chiudono in guadagno, nessuna passa. La migliore è rand contro yen (+2,2% l'anno, t 1,59, probabilità 0,42, 2 anni in perdita); la peggiore dollaro canadese contro franco (-1,5% l'anno). Mediana -0,3% l'anno. `coppie_da_sole.csv`.

**Giorni difficili** (A / B / C): 7.10.2016 +0,52/+0,75/+0,82%; 3.1.2019 -0,81/-0,61/-1,03%; 5.8.2024 -0,38/-0,13/-1,18%. 15.1.2015 con le posizioni obiettivo del giorno prima (franco venduto 0,17 volte): A -4,15%, peggiore dentro il giorno -4,25%.

**Esposizione**: il dollaro, contropartita delle 14, vale in media 0,70 volte il conto in valore assoluto, al massimo 3,45, e supera 1,5 nel 6,7% dei giorni.

**Prezzi mancanti** (A), ordini rimandati / non aperti per anno: 2016 8/8, 2020 2/2, 2021 2/2, 2023 25/21, 2019 1/0, altri 0.

## Sensibilità alle versioni vicine
Nessuna lettura vicina porta A in guadagno: fra un giorno dopo, unità da 1.000, differenza doppia, senza B3 e C6 il risultato va da -2,6% a -1,0% l'anno. Arrotondare a 1.000 unità sposta di 0,7 punti l'anno: con la soglia di 0,10 il percorso delle posizioni dipende da dettagli piccoli.

## Anomalie e possibili errori
1. **Date di Yahoo sbagliate nella prima corsa** (trovato dalla sessione principale): i contratti su tassi, rame e ferro d'estate risultavano del giorno prima. Corretto e rifatto tutto. Prima e dopo, rendimento l'anno: A -1,87 → -1,99; B -4,41 → -4,41; C -0,73 → -1,12; versi a caso meglio di A 110 → 118; coppie in guadagno 10 → 11. L'esito non cambia.
2. La soglia di 0,10 per valuta è grande rispetto a un segnale piccolo: C2 da solo non scambia mai.
3. La leva tenuta arriva a 5,25-5,38: il tetto di 5 vale sugli obiettivi, la soglia lascia ferme le posizioni.
4. L'oscillazione vera di A è 8,2% contro circa 12% atteso nelle regole.
5. La pagina della banca norvegese contiene mesi dopo il 2024: salvata per un momento e cancellata; guardandone la struttura è comparsa a schermo una riga del 2027 (acquisti di valuta della banca, non un prezzo). Nei dati usati c'è solo fino al 2024.
6. Un comando `git status` su tutta la cartella `forex/` ha mostrato i nomi di file di un'altra prova; nessuno aperto. Nessun blocco è intervenuto.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Il risultato dei gruppi e dei segnali è stato visto: una scelta fra di loro sarebbe fatta guardando questi anni.

## Domande aperte
1. Il tetto di 1,5 "per valuta" vale anche per il dollaro? Ho scelto le 14 posizioni (lettura 17). Con il dollaro incluso il conto sarebbe diverso nel 6,7% dei giorni; non l'ho calcolato.

## Non verificato
Valori di allora per disoccupazione, conti con l'estero e prezzi al consumo (sono quelli di oggi); ora in cui si conosceva la previsione del calendario; archivio della stima di Cleveland; Yahoo non confrontato con una seconda fonte; il controllo "niente futuro" non copre le quote di B e C (guardano indietro per costruzione) né un errore di data nella fonte, come quello del punto 1.

## Fatti per la scheda
1. Yahoo, serie giornaliere: la data va presa nel fuso della borsa istante per istante; per `ZQ=F`, `HG=F`, `TIO=F` la differenza d'orario di oggi sposta al giorno prima le chiusure estive.
2. FRED `IR3TIB01USM156N` (tasso americano a tre mesi dell'OCSE) non ha aprile 2020.
3. I file della banca norvegese, del ministero delle Finanze giapponese e di Cleveland arrivano fino a oggi: si tagliano alla lettura; in quello di Cleveland la data buona è dentro ogni valore.

## Letture delle regole
Le 29 letture sono in `AMBIGUITA.md`.
