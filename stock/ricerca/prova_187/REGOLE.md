# Prova 187: il movimento dei gemelli di testo (stessa descrizione dell'attività) anticipa quello del titolo (4 versioni)
Regole scritte il 25/12/2026 dallo scout, prima di ogni calcolo. Nessun rendimento né segnale guardato.

## Idea e fonti
Il bilancio annuale descrive l'attività (voce 1). Due società che usano le stesse parole fanno cose simili anche se il codice di settore le separa: chi investe guarda il settore e si accorge in ritardo di ciò che succede ai gemelli nascosti. Perde chi segue solo il settore.
* Hoberg e Phillips 2016, «Text-Based Network Industries», *Journal of Political Economy* (come si costruiscono i gemelli).
* Hoberg e Phillips 2018, «Text-Based Industry Momentum», *JFQA* 53(6) (https://faculty.marshall.usc.edu/Gerard-Hoberg/index_research.html): il passato dei gemelli poco visibili anticipa il titolo, a lungo; quello del settore poco e per poco. Il campione finisce prima del 2015 [da verificare sul testo].
* «Decoding Momentum Spillover Effects» (Wang, *JFQA*, https://jfqa.org/?p=10140): fra imprese collegate (analisti in comune, non testo) il movimento **di notte** dei collegati prosegue di notte e torna di giorno.
* Dopo il 2015 **non ho trovato** prove dirette sui gemelli di testo. La 184 ha provato gemelli **per correlazione** dentro il modello della notte: non distinguibili dal caso (32,8% contro 30,4%).

## La forma, e perché
La sola forma con una base che batte già lo SPY è il modello della notte (176 V2): lì i gemelli sono dati in più, senza capitale né debito in più. Le tre versioni mensili provano lo studio com'è scritto, al posto di metà dello SPY, senza debito.

## Dati e universo
* Testi: `ricerca/dati/bilanci/pezzo_*.parquet`, parte B (attività), con ora di accettazione (`scarica_bilanci.py`).
* Universo: i 500 e i 501-1.500 di ogni giorno (`p176_500_sviluppo`, `p176_sviluppo`), uscite comprese. Società: l'ultimo modulo 3/4/5 con quel simbolo depositato prima di g, non oltre 540 giorni (`prova_184/scarica.py`). Settore: `p184/settori.csv` (codice di oggi: difetto dichiarato).
* Prezzi: barre Alpaca con dividendi e frazionamenti; mensili all'asta di chiusura ufficiale (`ricerca/scarica_aste.py`); la notte come la 176/184.

## I gemelli (uguali in tutte le versioni)
All'ultima seduta di ogni mese: per ogni società l'ultimo 10-K accettato entro le 15:30, non più vecchio di 455 giorni. Parole: tolte quelle presenti in oltre il 25% delle voci 1 accettate nei 365 giorni prima (regola di Hoberg e Phillips; nomi e luoghi non si possono filtrare: le parole sono impronte). Vettore 0/1 di lunghezza 1; somiglianza = coseno.
Gemelli di A: società dell'universo con coseno sopra la soglia che, quel mese, lascia sopra di sé il **2%** di tutte le coppie (finezza vicina al settore a tre cifre dello studio), con **codice di settore diverso nelle prime due cifre**, al massimo le 50 più simili. Meno di 5 gemelli: nessun segnale. La lista serve dal giorno dopo, fino alla fine del mese seguente.

## Versioni: 4
**V0 fissata, notte**: 176 V2 + 4 colonne: movimento di oggi dei gemelli (apertura - 15:45), scarto del titolo da quella media, rendimento dei gemelli nelle 21 sedute fino a g-1, numero di gemelli (0 se manca il segnale). Stesso modello, semi, 25 comprati e 25 venduti, spese, elenco completo col prezzo peggiore come la 184. Primo passo: rifare la V2 e ritrovare le previsioni salvate (scarto sotto 1e-6). 2018-2024.
**Mensili** (2016-2024): 50% SPY + 50% nei 100 titoli dei 1.500 col segnale più alto, a pesi uguali, ribilancio all'ultima seduta del mese, segnale coi prezzi fino al giorno prima.
* V1: rendimento medio dei gemelli nelle 21 sedute.
* V2: rendimento medio dei gemelli da 252 a 21 sedute prima (l'effetto lungo dello studio).
* V3 (rincorsa): V1 meno il rendimento del titolo nelle stesse 21 sedute.

## Basi di confronto
V0: la V2 della 176. Mensili: la stessa costruzione con i «gemelli» presi dalle prime due cifre del codice di settore (momento del settore), per vedere se il testo aggiunge qualcosa. Accanto lo SPY. Si riporta la correlazione per rango del segnale con il rendimento passato del titolo stesso e con quello del settore.

## Spese
Mensili: commissione 0, tassa SEC 0,00206% sulle vendite, 0,02% per lato sulle 100 più scambiate, 0,05% sulle altre, 0,01% sullo SPY. Notte: 0,01% per lato, accanto 0% e 0,02%, prestito 3%, niente corti su titoli non facili da prestare né sotto -7%.

## Controlli prima di ogni rendimento (se uno fallisce, ci si ferma)
1. Copertura per anno: almeno il **70%** delle righe dell'universo ha la voce 1 usabile; almeno il **60%** ha il segnale (5 gemelli).
2. Estrazione a campione: 50 documenti a caso (seme 187) riscaricati, lette a mano le prime e ultime 200 lettere della voce 1: almeno 45 giuste. Si conta quante voci mancano (rinvii ad allegati), per anno.
3. Buon senso sui gemelli, senza prezzi: i 5 gemelli di 20 società note, a fine 2019, letti a mano; almeno 15 liste sensate.
4. Quota delle coppie di gemelli nello stesso settore **prima** di toglierle (deve essere molto sopra il caso).

## Esame e lettura, scritti prima
Niente dopo il **31/12/2024** (`ricerca/vault.py`). `esame(x, confronto=..., contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`prova_001/esame.py`), contro lo SPY e contro la base.
La **V0** passa solo se, a 0,01% per lato nell'elenco completo, valgono tutte:
1. criterio del proprietario: più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. almeno **2 punti l'anno** sopra la V2, differenza positiva in almeno 5 anni su 7 e anche senza il 2020;
3. t robusto della differenza almeno 2;
4. probabilità di battere la V2, con lo sconto, almeno 0,80, **due numeri** (`stock/README.md`): Sharpe sopra quello della V2 e serie differenza;
5. discesa peggiore non oltre quella della V2 più 1 punto.
Le mensili si riportano e **non** sostituiscono la V0; se una supera lo SPY con discesa non peggiore e batte la base lo si scrive: servirebbe una prova nuova.
**Rimescolati** (V0): 20 volte le 4 colonne si scambiano fra i titoli dello stesso giorno, seme 1 per tutti come nella 184. Vale solo se passano al massimo 1 volta su 20 e la differenza vera supera il 95° percentile.

## Periodo chiuso
Una volta sola, dopo il PASS scritto di backtest-auditor, per la V0 senza cambiamenti; si scaricano allora i 10-K 2025-2026. Si legge: sopra lo SPY con discesa non peggiore e sopra la V2. Quelle notti sono già state lette: non è un periodo pulito. Il paper della 176 non cambia senza l'ok del proprietario; se passa va accanto.

## Stima e tempo (stime, non misure)
V0: +1,5 punti l'anno sopra la V2, probabilità di passare **0,12**. Mensili: circa +1 punto sopra lo SPY, probabilità che una superi SPY e base con discesa non peggiore 0,15.
Tempo: gemelli 30 minuti, controlli 30, mensili 20, modello della notte circa 2 ore, rimescolati circa 1 ora (circa quattro ore e mezza).
