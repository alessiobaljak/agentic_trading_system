# Prova 334 (la marea del volume): risultati

## Riepilogo

**Non promettente.** Nessuna delle tre varianti passa l'esame da sola né come compagna di F5, F5 con la tendenza o G1. Il 2018-2020 (mercato a pronti, con i costi di allora) è positivo per tutte e tre, ma nel 2021-2024 il netto è piccolo o negativo, e nelle settimane in cui F5 perde più del 5% tutte e tre perdono in media. Il periodo chiuso non va aperto. Nessun dato dal 2025 usato.

## La prova come è scritta, e scala di tempo

Scala: giorno (segnale alla chiusura di d, ordini all'apertura di d+1), conto da 1.000 USDT composto. Testo delle regole (commit da36c15), citato per intero:

> # Prova 334 (idea 379): la marea del volume (quando il volume passa alle altre monete si comprano loro e si vende il Bitcoin, e il contrario)
> 
> Scritta da strategy-scout il 30 dicembre 2026, **prima di ogni calcolo di rendimento**. Richiesta del proprietario: «cerca subito strategie che guadagnano quando F5 perde».
> Sigla della prova: **MV**. Famiglia: rotazione fra Bitcoin e altre monete decisa dai volumi.
> 
> ## Perché (scritto prima)
> Quando i piccoli risparmiatori entrano, la quota dei dollari scambiati sulle monete che non sono Bitcoin ed Ether sale, e l'ondata dura settimane: chi ha comprato e guadagnato ne parla, altri arrivano (Da, Engelberg e Gao 2011 e Barber e Odean 2008 sull'attenzione; Baker e Stein 2004 sul volume come misura dell'umore).
> Quando la quota scende, i soldi tornano al Bitcoin e le monete piccole perdono terreno. Chi perde dall'altra parte: chi arriva per ultimo nella salita e chi tiene le monete piccole quando l'attenzione se n'è andata. È il caso in cui F5 soffre (le piccole salgono insieme più del Bitcoin): qui si è comprati proprio di quelle.
> Il rischio noto della direzione scelta: l'eccesso di volume può anche segnare la cima (lettura di Baker e Stein al contrario). La direzione è fissata qui, **non si gira dopo aver visto i conti**.
> 
> Parenti (solo nomi): 127 (rotazione fra indice delle altre monete e Bitcoin decisa dai prezzi), 288 e 295 (dominanza del Bitcoin), 329 (accensione della marea, sui prezzi), 316 (tendenza pesata per il volume), 101 (volume a termine contro a pronti, per moneta).
> La domanda diversa: **il segnale è la quota del volume, non il prezzo**.
> 
> ## Dati
> * 2021-2024: `research.src.vault.pannello_sviluppo()` (chiusura, apertura, massimo, minimo, `quote_volume`, funding). Nessuno scarico.
> * 2018-2020: `research/programma7/trecentotrentaduesima.py`, `pannello()`. Lì il volume delle altre monete è quello delle coppie in Bitcoin e il volume del Bitcoin quello della coppia in dollari: la quota non è la stessa misura del 2021-2024 (mediana 2018 0,66, 2019 0,46, 2020 0,33; 2021-2024 circa 0,47-0,52). Si dice e non si corregge.
>   Il ricercatore verifica in che unità è `quote_volume` in quel pannello e lo scrive; se non è convertito in dollari, il secondo controllo si fa dopo la conversione con la chiusura del Bitcoin del giorno.
> 
> ## Universo e segnale
> * Universo delle «altre»: tutte le monete del pannello meno Bitcoin, Ether, le chiavi di `non_monete`, monete stabili, e i contratti su indici (`BTCDOMUSDT`, `DEFIUSDT`).
> * Quota `s(d) = volume in dollari delle altre / (quello delle altre + Bitcoin + Ether)` del giorno d.
> * Posizione `p`: +1 = comprato il paniere delle altre e venduto il Bitcoin; -1 = il contrario.
> 
> Tre varianti fisse:
> * **A**: `p = segno(media di s negli ultimi 7 giorni - media negli ultimi 28)`, ogni giorno. Perché: una settimana contro un mese.
> * **B**: `p = segno(media 7 - media 90)`, ogni giorno. Perché: una settimana contro un trimestre, coglie le stagioni lunghe e cambia meno.
> * **C**: `p = segno(media di s della settimana appena chiusa - quella della settimana prima)`, decisa sulla chiusura della domenica e tenuta una settimana. Perché: la versione più semplice, con il calendario di F5.
> 
> ## Paniere, esecuzione, capitale, costi
> * Paniere: le **20 monete** delle «altre» con più volume in dollari negli ultimi 30 giorni chiusi, con almeno 60 giorni di storia, a pesi uguali. Si rifà ogni lunedì e a ogni cambio di `p`.
> * Gambe: paniere 50% del conto (25 USDT a moneta su 1.000), Bitcoin 50% nel verso opposto. Ordini a mercato all'apertura del giorno d+1.
> * Minimi: 5 USDT sulle monete, 20 sull'Ether, 100 sul Bitcoin (il ricercatore li controlla). Un aggiustamento sotto il minimo si salta, non si arrotonda in su, e si conta. Se la gamba Bitcoin non si può fare, non si apre la coppia.
> * Costi: 0,05% a mercato, scarto 0,01% su Bitcoin e 0,02% sulle altre, funding vero. Nel 2018-2020 funding zero, stessi costi e accanto quelli «di allora» della 332.
> * Moneta tolta dal listino mentre è nel paniere: si chiude all'ultima chiusura disponibile meno 5% sul lato comprato (più 5% sul venduto) e si conta.
> 
> ## Quanti casi (contati il 30 dicembre, senza rendimenti)
> Giorni comprato / venduto il paniere e cambi:
> 
> | anno | A | B | C |
> |---|---|---|---|
> | 2018 | 171/194, 21 | 144/221, 11 | 181/184, 31 |
> | 2019 | 178/187, 24 | 153/212, 18 | 182/183, 26 |
> | 2020 | 174/192, 18 | 149/217, 14 | 166/200, 23 |
> | 2021 | 187/178, 19 | 221/144, 11 | 204/161, 20 |
> | 2022 | 157/208, 40 | 137/228, 10 | 169/196, 24 |
> | 2023 | 188/177, 32 | 218/147, 20 | 197/168, 26 |
> | 2024 | 172/194, 27 | 159/207, 26 | 156/210, 32 |
> 
> Monete con volume al giorno (mediana): 2018 137, 2019 149, 2020 177, 2021 112, 2022 136, 2023 178, 2024 258.
> 
> ## Controlli scritti prima
> 1. **Una barra di ritardo** (apertura di d+2).
> 2. **Il motivo è il volume?** Stesse regole con al posto di `s` il rapporto di prezzo (paniere a pesi uguali / Bitcoin, stesse medie): se il prezzo da solo fa uguale o meglio, il volume non aggiunge niente e va detto. Si riporta anche la quota di giorni in cui le due posizioni coincidono.
> 3. **Il caso**: 200 spostamenti circolari di `p` dentro ogni anno (seme 379), percentile del netto vero.
> 4. Netto senza le 5 giornate migliori e senza la moneta che rende di più nel paniere (su tutto il periodo).
> 5. **Quando scatta tutto insieme / crolla il mercato**: nel giorno di cambio si girano 200% del conto su 21 contratti; peggiore giorno, settimana e calo massimo anche ai prezzi peggiori; peggior salita di una singola moneta venduta (peso 2,5%, quanto pesa sul conto); margine usato.
> 
> ## Esame
> * Da sola: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, serie settimanale 2021-2024.
> * Come compagna: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`. Rendimento medio nelle settimane in cui F5 perde più del 5%, meno del 5% e nelle altre.
> * Prima di proporre il periodo chiuso la variante promossa deve avere netto positivo sul 2018-2020. Il 2025-2026 resta chiuso.
> 
> ## Cosa si consegna
> Per variante e per anno: netto, lordo, spese, funding, cambi, durata media, quota vinte, vincita e perdita medie, perdite peggiori, netto della gamba paniere e della gamba Bitcoin, i cinque controlli, i due esami. Codice `research/programma7/trecentotrentaquattresima.py`, risultati in `risultati_trecentotrentaquattresima/`.
> 
> ## Aggiunto dalla sessione principale prima di ogni calcolo
> * **I tre gruppi di settimane**: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no.
> * **Il 2018-2020** si calcola nello stesso giro del 2021-2024 e si riporta accanto, con i costi di allora: una variante con il netto negativo su quegli anni non va verso il periodo chiuso, qualunque sia il resto.
> * **Il periodo chiuso**: si apre solo se una variante passa (da sola, o come compagna di almeno una base), ha il 2018-2020 positivo e il revisore dà PASS; stesso codice, una volta sola, la variante con il guadagno di Sharpe più alto. Passa se il netto della strategia da sola è positivo nel 2025 e nel 2026 e, come compagna, se la miscela batte in Sharpe la base da sola e
>   la base con il 20% di Bitcoin, con discesa non peggiore della base.
> * **Buco del 2022** (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.
> 
> ## Chiuso prima del calcolo
> Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Cancello: la tabella dei casi torna identica con il pannello com'è.
> 
> 1. **Buco del 2022**: qui conta, perché nei cinque giorni la quota scende di 0,15-0,21 e la posizione cambia per colpa del buco (10 giorni in A, 1 in B, 7 in C). **Il conto che decide usa il pannello con i giorni veri riempiti** (`research/programma7/pannello_pieno.py`, funzione `sviluppo()`; 237 candele vere di Binance); quello con il pannello com'è si riporta accanto. I conteggi
>    con i giorni pieni si scrivono nel rapporto prima dei rendimenti.
> 2. **Universo e segnale**: monete di `non_monete` tolte per intero; medie con le chiusure fino a d compreso; i due pannelli non si uniscono mai; parità: resta la posizione di prima.
> 3. **Paniere**: volume dei 30 giorni fino a d, 60 giorni con scambi, parità per nome. Senza apertura il lunedì la moneta si salta.
> 4. **Capitale** da 1.000 USDT, composto, valutato all'apertura di d+1; tutte e due le gambe al 50% il lunedì e a ogni cambio; sotto il minimo si salta; chiusure intere sempre eseguite.
> 5. **Minimi**: Bitcoin 100, le monete come nel file dei filtri (5 o 20); nessun arrotondamento del passo; gli stessi nel 2018-2020.
> 6. **Moneta tolta**: solo se non ha più scambi fino alla fine del pannello; un buco temporaneo si tiene fermo all'ultima chiusura.
> 7. **Funding** del giorno sul valore all'apertura. **Ritardo**: tutti gli ordini a d+2.
> 8. **Settimane** da apertura di lunedì ad apertura di lunedì, 208 e 156.
> 9. **Riferimento sul prezzo**: indice giornaliero del paniere del lunedì diviso il Bitcoin, stesse medie; a fine 2017, finché le idonee non sono 20, le prime 20 per volume fra le quotate.
> 10. **Caso**: 200 spostamenti, uno per anno, conto rifatto. Moneta che rende di più e 5 giornate migliori: tolto il loro contributo.
> 11. **2018-2020**: decide il conto con i costi di allora. **Variante per il periodo chiuso**: il guadagno di Sharpe più alto fra le basi superate.

## Implementazione

`research/programma7/trecentotrentaquattresima.py` (non committato; commit di partenza bfa175e), pannello con i giorni pieni da `pannello_pieno.sviluppo()`, 2018-2020 da `trecentotrentaduesima.pannello()`. Si riproduce con `python3 -W ignore -m research.programma7.trecentotrentaquattresima` (seme 379; circa un minuto e mezzo). Uscite in `research/programma7/risultati_trecentotrentaquattresima/`. `tests/test_vault.py` passa (4 test); le mie serie sono state controllate anche con `vault.controlla_serie`.

Controlli sul motore: il conto composto coincide con la somma delle settimane composte; tagliando il pannello al 2022 le settimane precedenti sono identiche (nessun dato futuro, tranne la penale sulle monete tolte dal listino, per regola); un ricalcolo semplice a pesi ribilanciati ogni giorno dà lo stesso ordine di grandezza del lordo (scarti fino a 16 punti in un anno, attesi perché il conto vero lascia derivare i pesi).

## Varianti provate

Tre, nessuna in più: A (media 7 contro 28 giorni), B (7 contro 90), C (settimana contro settimana). Registro: `research/trials/trecentotrentaquattresima.csv` (3 righe).

### Cancello e conteggi (scritti prima dei rendimenti)

Con il pannello com'è la tabella dei casi torna identica. Con i giorni pieni cambia solo il 2022 (comprato/venduto, cambi): A 149/216, 36 (com'è 157/208, 40), B 136/229, 10 (com'è 137/228, 10), C 162/203, 24 (com'è 169/196, 24). Giorni con posizione diversa: A 10, B 1, C 7. Monete idonee al minimo, per anno: 2018 48, 2019 140, 2020 161, 2021 68, 2022 126, 2023 138, 2024 212.

## Risultati

Valori in per cento del capitale di inizio settimana, sommati nell'anno (l'anno è quello del lunedì). Operazione = periodo tra due cambi di posizione, contata nell'anno di entrata. «Paniere» e «Bitcoin» sono il netto delle due gambe.

### 2021-2024, giorni pieni (è il conto che decide)

| var. | anno | netto | composto | lordo | spese | funding | paniere | Bitcoin | cambi | operazioni | durata giorni | vinte % | vincita media | perdita media | giorno peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -9,1 | -15,1 | -1,4 | +2,9 | +4,9 | -22,2 | +13,1 | 19 | 20 | 18,5 | 55 | +5,9 | -8,4 | -7,1 | -13,3 |
| A | 2022 | -1,4 | -3,9 | +6,1 | +4,9 | +2,6 | -9,2 | +7,8 | 36 | 36 | 10,3 | 44 | +2,9 | -1,8 | -4,4 | -9,1 |
| A | 2023 | +20,1 | +19,3 | +25,3 | +4,5 | +0,7 | -5,9 | +26,0 | 32 | 32 | 11,0 | 47 | +3,2 | -2,2 | -5,1 | -10,5 |
| A | 2024 | +1,6 | -2,5 | +6,3 | +4,0 | +0,7 | +12,4 | -10,8 | 27 | 27 | 13,4 | 37 | +4,7 | -2,6 | -5,5 | -6,6 |
| A | tutto | +11,2 | -5,1 | +36,3 | +16,2 | +8,9 | -24,8 | +36,0 | 114 | 115 | 12,7 | 45 | +3,9 | -3,1 | -7,1 | -13,3 |
| B | 2021 | +31,3 | +27,4 | +40,2 | +2,1 | +6,8 | +61,8 | -30,5 | 11 | 12 | 30,2 | 42 | +16,8 | -7,5 | -8,7 | -9,0 |
| B | 2022 | -22,3 | -22,2 | -19,1 | +1,6 | +1,7 | -13,1 | -9,2 | 10 | 10 | 38,1 | 40 | +5,0 | -5,9 | -7,5 | -11,0 |
| B | 2023 | +23,5 | +23,9 | +23,8 | +3,0 | -2,7 | +1,0 | +22,4 | 20 | 20 | 17,9 | 55 | +3,1 | -2,5 | -5,1 | -8,6 |
| B | 2024 | -13,9 | -15,7 | -10,3 | +3,9 | -0,3 | -12,1 | -1,8 | 26 | 26 | 13,6 | 38 | +2,7 | -2,3 | -5,4 | -7,1 |
| B | tutto | +18,5 | +3,5 | +34,6 | +10,6 | +5,5 | +37,6 | -19,1 | 67 | 68 | 21,4 | 44 | +5,5 | -3,9 | -8,7 | -11,0 |
| C | 2021 | -19,1 | -24,1 | -11,4 | +2,9 | +4,8 | -28,9 | +9,9 | 20 | 20 | 18,2 | 45 | +8,2 | -8,4 | -7,2 | -13,7 |
| C | 2022 | -5,7 | -8,0 | -1,5 | +3,2 | +1,0 | +8,3 | -13,9 | 24 | 24 | 15,8 | 58 | +2,9 | -3,9 | -4,2 | -9,0 |
| C | 2023 | +44,3 | +52,7 | +46,8 | +3,6 | -1,1 | +33,8 | +10,5 | 26 | 26 | 13,7 | 62 | +3,2 | -2,1 | -5,1 | -8,8 |
| C | 2024 | -20,9 | -21,9 | -16,7 | +4,4 | -0,2 | +27,8 | -48,7 | 32 | 31 | 11,5 | 32 | +4,4 | -2,8 | -5,5 | -7,3 |
| C | tutto | -1,3 | -16,8 | +17,3 | +14,1 | +4,5 | +40,9 | -42,2 | 102 | 101 | 14,4 | 49 | +4,3 | -4,1 | -7,2 | -13,7 |

* A: Sharpe su 52 settimane 0,10, discesa più grande -40,8, conto composto -5,1; aggiustamenti saltati sotto il minimo 3166, monete chiuse per uscita dal listino 2, ordini non fatti per un buco 0.
* B: Sharpe su 52 settimane 0,17, discesa più grande -40,0, conto composto +3,5; aggiustamenti saltati sotto il minimo 2973, monete chiuse per uscita dal listino 2, ordini non fatti per un buco 0.
* C: Sharpe su 52 settimane -0,01, discesa più grande -53,8, conto composto -16,8; aggiustamenti saltati sotto il minimo 1741, monete chiuse per uscita dal listino 2, ordini non fatti per un buco 0.

### 2018-2020, costi di allora (decidono; funding zero)

| var. | anno | netto | composto | lordo | spese | funding | paniere | Bitcoin | cambi | operazioni | durata giorni | vinte % | vincita media | perdita media | giorno peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2018 | +61,7 | +75,4 | +69,1 | +7,4 | +0,0 | +100,3 | -38,6 | 21 | 22 | 17,0 | 59 | +7,5 | -4,1 | -8,3 | -5,9 |
| A | 2019 | +18,1 | +15,1 | +26,2 | +8,1 | +0,0 | -33,9 | +52,1 | 24 | 24 | 15,5 | 42 | +6,0 | -3,1 | -5,2 | -7,2 |
| A | 2020 | +28,0 | +27,0 | +34,4 | +6,3 | +0,0 | +26,5 | +1,5 | 18 | 17 | 20,4 | 53 | +7,4 | -4,4 | -6,4 | -15,4 |
| A | tutto | +107,8 | +156,6 | +129,7 | +21,9 | +0,0 | +92,8 | +15,0 | 63 | 63 | 17,3 | 51 | +7,0 | -3,7 | -8,3 | -15,4 |
| B | 2018 | +40,8 | +42,7 | +45,3 | +4,5 | +0,0 | +31,2 | +9,6 | 11 | 12 | 31,6 | 42 | +13,2 | -3,6 | -8,3 | -7,3 |
| B | 2019 | +33,1 | +35,4 | +39,4 | +6,4 | +0,0 | +7,3 | +25,7 | 18 | 18 | 20,4 | 39 | +9,7 | -3,5 | -5,1 | -5,9 |
| B | 2020 | +20,6 | +17,9 | +25,7 | +5,1 | +0,0 | -36,8 | +57,3 | 14 | 13 | 26,5 | 46 | +8,7 | -4,0 | -7,5 | -8,2 |
| B | tutto | +94,4 | +127,8 | +110,4 | +16,0 | +0,0 | +1,7 | +92,7 | 43 | 43 | 25,4 | 42 | +10,3 | -3,7 | -8,3 | -8,2 |
| C | 2018 | +68,9 | +89,1 | +78,7 | +9,8 | +0,0 | +44,8 | +24,1 | 31 | 32 | 11,6 | 50 | +6,5 | -2,2 | -8,3 | -5,0 |
| C | 2019 | -7,1 | -10,0 | +1,4 | +8,5 | +0,0 | -16,2 | +9,1 | 26 | 26 | 14,0 | 42 | +4,7 | -3,9 | -5,6 | -11,0 |
| C | 2020 | +8,6 | +4,3 | +16,5 | +7,9 | +0,0 | +16,7 | -8,1 | 23 | 23 | 15,5 | 48 | +5,3 | -4,2 | -6,0 | -15,1 |
| C | tutto | +70,3 | +77,5 | +96,5 | +26,2 | +0,0 | +45,3 | +25,1 | 80 | 81 | 13,5 | 47 | +5,6 | -3,3 | -8,3 | -15,1 |

* A: Sharpe su 52 settimane 1,20, discesa più grande -31,0, conto composto +156,6; aggiustamenti saltati sotto il minimo 1818, monete chiuse per uscita dal listino 5, ordini non fatti per un buco 14.
* B: Sharpe su 52 settimane 1,10, discesa più grande -34,6, conto composto +127,8; aggiustamenti saltati sotto il minimo 1872, monete chiuse per uscita dal listino 6, ordini non fatti per un buco 13.
* C: Sharpe su 52 settimane 0,80, discesa più grande -33,0, conto composto +77,5; aggiustamenti saltati sotto il minimo 886, monete chiuse per uscita dal listino 6, ordini non fatti per un buco 12.

### 2018-2020, costi di oggi

| var. | anno | netto | composto | lordo | spese | funding | paniere | Bitcoin | cambi | operazioni | durata giorni | vinte % | vincita media | perdita media | giorno peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2018 | +65,7 | +82,7 | +68,9 | +3,3 | +0,0 | +102,3 | -36,6 | 21 | 22 | 17,0 | 59 | +7,7 | -3,9 | -8,3 | -5,7 |
| A | 2019 | +23,0 | +20,9 | +26,5 | +3,5 | +0,0 | -31,2 | +54,2 | 24 | 24 | 15,5 | 42 | +6,2 | -2,9 | -5,2 | -7,0 |
| A | 2020 | +31,6 | +31,7 | +34,4 | +2,8 | +0,0 | +28,4 | +3,3 | 18 | 17 | 20,4 | 53 | +7,6 | -4,2 | -6,3 | -15,4 |
| A | tutto | +120,3 | +191,0 | +129,9 | +9,6 | +0,0 | +99,4 | +20,9 | 63 | 63 | 17,3 | 51 | +7,2 | -3,5 | -8,3 | -15,4 |
| B | 2018 | +43,3 | +46,3 | +45,2 | +2,0 | +0,0 | +32,5 | +10,7 | 11 | 12 | 31,6 | 42 | +13,5 | -3,5 | -8,3 | -7,4 |
| B | 2019 | +36,0 | +39,4 | +38,7 | +2,8 | +0,0 | +9,3 | +26,6 | 18 | 18 | 20,4 | 39 | +9,8 | -3,3 | -5,1 | -5,7 |
| B | 2020 | +23,6 | +21,5 | +25,8 | +2,2 | +0,0 | -35,0 | +58,5 | 14 | 13 | 26,5 | 46 | +9,0 | -3,9 | -7,5 | -8,0 |
| B | tutto | +102,8 | +147,9 | +109,8 | +7,0 | +0,0 | +6,9 | +95,9 | 43 | 43 | 25,4 | 42 | +10,6 | -3,5 | -8,3 | -8,0 |
| C | 2018 | +74,7 | +100,2 | +78,9 | +4,3 | +0,0 | +47,5 | +27,1 | 31 | 32 | 11,6 | 50 | +6,7 | -2,0 | -8,3 | -4,8 |
| C | 2019 | -2,4 | -5,6 | +1,3 | +3,7 | +0,0 | -13,9 | +11,5 | 26 | 26 | 14,0 | 42 | +4,9 | -3,7 | -5,6 | -10,9 |
| C | 2020 | +12,7 | +8,6 | +16,1 | +3,4 | +0,0 | +18,4 | -5,7 | 23 | 23 | 15,5 | 48 | +5,5 | -4,0 | -6,0 | -15,3 |
| C | tutto | +85,0 | +105,4 | +96,4 | +11,4 | +0,0 | +52,1 | +32,9 | 80 | 81 | 13,5 | 47 | +5,8 | -3,2 | -8,3 | -15,3 |

* A: Sharpe su 52 settimane 1,34, discesa più grande -27,1, conto composto +191,0; aggiustamenti saltati sotto il minimo 1760, monete chiuse per uscita dal listino 5, ordini non fatti per un buco 14.
* B: Sharpe su 52 settimane 1,21, discesa più grande -32,0, conto composto +147,9; aggiustamenti saltati sotto il minimo 1845, monete chiuse per uscita dal listino 6, ordini non fatti per un buco 13.
* C: Sharpe su 52 settimane 0,96, discesa più grande -29,2, conto composto +105,4; aggiustamenti saltati sotto il minimo 854, monete chiuse per uscita dal listino 6, ordini non fatti per un buco 12.

### 2021-2024, pannello com'è

| var. | anno | netto | composto | lordo | spese | funding | paniere | Bitcoin | cambi | operazioni | durata giorni | vinte % | vincita media | perdita media | giorno peggiore | settimana peggiore |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -9,1 | -15,1 | -1,4 | +2,9 | +4,9 | -22,2 | +13,1 | 19 | 20 | 18,5 | 55 | +5,9 | -8,4 | -7,1 | -13,3 |
| A | 2022 | -5,0 | -7,2 | +2,7 | +5,3 | +2,4 | -3,5 | -1,5 | 40 | 40 | 9,3 | 45 | +2,5 | -1,8 | -4,4 | -9,1 |
| A | 2023 | +19,4 | +18,4 | +24,5 | +4,5 | +0,6 | -6,5 | +25,8 | 32 | 32 | 11,0 | 47 | +3,2 | -2,2 | -5,2 | -10,6 |
| A | 2024 | +2,1 | -2,0 | +6,7 | +3,9 | +0,7 | +12,9 | -10,9 | 27 | 27 | 13,4 | 37 | +4,7 | -2,6 | -5,5 | -6,6 |
| A | tutto | +7,3 | -8,6 | +32,6 | +16,6 | +8,6 | -19,3 | +26,6 | 118 | 119 | 12,2 | 45 | +3,8 | -3,0 | -7,1 | -13,3 |
| B | 2021 | +31,3 | +27,4 | +40,2 | +2,1 | +6,8 | +61,8 | -30,5 | 11 | 12 | 30,2 | 42 | +16,8 | -7,5 | -8,7 | -9,0 |
| B | 2022 | -17,8 | -18,7 | -14,6 | +1,6 | +1,6 | -7,5 | -10,3 | 10 | 10 | 38,1 | 40 | +5,6 | -5,6 | -7,6 | -11,0 |
| B | 2023 | +23,2 | +23,6 | +23,6 | +3,0 | -2,6 | +0,7 | +22,4 | 20 | 20 | 17,9 | 50 | +3,4 | -2,2 | -5,1 | -8,6 |
| B | 2024 | -13,8 | -15,7 | -10,3 | +3,9 | -0,3 | -12,0 | -1,8 | 26 | 26 | 13,6 | 38 | +2,7 | -2,3 | -5,5 | -7,1 |
| B | tutto | +22,9 | +8,0 | +39,0 | +10,6 | +5,5 | +43,0 | -20,1 | 67 | 68 | 21,4 | 43 | +5,8 | -3,7 | -8,7 | -11,0 |
| C | 2021 | -19,1 | -24,1 | -11,4 | +2,9 | +4,8 | -28,9 | +9,9 | 20 | 20 | 18,2 | 45 | +8,2 | -8,4 | -7,2 | -13,7 |
| C | 2022 | -7,3 | -9,6 | -3,2 | +3,2 | +1,0 | +0,7 | -8,1 | 24 | 24 | 15,8 | 58 | +2,8 | -4,0 | -4,2 | -9,0 |
| C | 2023 | +43,6 | +51,7 | +46,1 | +3,6 | -1,1 | +33,1 | +10,5 | 26 | 26 | 13,7 | 62 | +3,2 | -2,1 | -5,1 | -8,8 |
| C | 2024 | -21,1 | -22,1 | -16,9 | +4,4 | -0,2 | +27,6 | -48,7 | 32 | 31 | 11,5 | 32 | +4,4 | -2,8 | -5,5 | -7,3 |
| C | tutto | -3,8 | -18,9 | +14,6 | +14,1 | +4,4 | +32,5 | -36,4 | 102 | 101 | 14,4 | 49 | +4,2 | -4,1 | -7,2 | -13,7 |

* A: Sharpe su 52 settimane 0,06, discesa più grande -42,9, conto composto -8,6; aggiustamenti saltati sotto il minimo 3222, monete chiuse per uscita dal listino 2, ordini non fatti per un buco 8.
* B: Sharpe su 52 settimane 0,21, discesa più grande -37,6, conto composto +8,0; aggiustamenti saltati sotto il minimo 2953, monete chiuse per uscita dal listino 2, ordini non fatti per un buco 9.
* C: Sharpe su 52 settimane -0,03, discesa più grande -54,6, conto composto -18,9; aggiustamenti saltati sotto il minimo 1746, monete chiuse per uscita dal listino 2, ordini non fatti per un buco 8.

Uscite per tipo: ogni operazione si chiude per cambio di posizione, tranne l'ultima di ogni periodo (chiusura finale) e le monete tolte dal listino (contate sopra). Non ci sono stop né obiettivi.

### Operazioni peggiori (entrata, uscita, posizione, netto)

* 2021-2024 A: 2021-04-25 - 2021-05-08, venduto il paniere, -22,8; 2021-01-04 - 2021-01-21, venduto il paniere, -13,0; 2022-06-06 - 2022-06-28, venduto il paniere, -9,4
* 2021-2024 B: 2021-01-04 - 2021-01-31, venduto il paniere, -25,8; 2022-03-20 - 2022-05-18, comprato il paniere, -15,8; 2022-05-18 - 2022-09-27, venduto il paniere, -13,9
* 2021-2024 C: 2021-04-26 - 2021-05-10, venduto il paniere, -21,6; 2021-01-04 - 2021-01-25, venduto il paniere, -18,0; 2021-10-04 - 2021-10-18, comprato il paniere, -14,1
* 2018 A: 2020-07-27 - 2020-08-13, venduto il paniere, -13,4; 2018-02-28 - 2018-03-11, comprato il paniere, -9,8; 2020-12-23 - 2020-12-28, comprato il paniere, -7,3
* 2018 B: 2018-09-22 - 2018-11-20, comprato il paniere, -11,6; 2020-08-02 - 2020-08-09, venduto il paniere, -11,3; 2019-12-09 - 2019-12-24, comprato il paniere, -6,8
* 2018 C: 2020-12-14 - 2020-12-28, comprato il paniere, -16,4; 2020-07-27 - 2020-08-10, venduto il paniere, -11,1; 2019-06-17 - 2019-06-24, comprato il paniere, -11,0

## I controlli scritti prima

### 2021-2024

| controllo | A | B | C |
|---|---|---|---|
| netto vero | +11,2 | +18,5 | -1,3 |
| una barra di ritardo | +33,7 (+7,8 +9,7 +15,7 +0,6) | -20,0 (+31,0 -25,7 +3,9 -29,2) | +17,3 (+10,9 -1,4 +40,7 -32,9) |
| segnale sul prezzo invece che sul volume | +100,8 (+79,3 +24,4 +18,9 -21,9) | +3,3 (+17,9 -9,9 -2,0 -2,7) | +5,0 (+23,9 -13,3 +25,4 -31,0) |
| giorni con la stessa posizione del prezzo | 68% | 60% | 70% |
| 200 spostamenti: percentile del vero | 69,0 | 58,5 | 55,5 |
| spostamenti: media / 95% | -15,6 / +81,1 | +7,4 / +86,2 | -6,0 / +88,3 |
| senza le 5 giornate migliori | -29,3 | -21,8 | -42,7 |
| senza la moneta che rende di più | +3,2 (SOLUSDT +8,0) | +9,7 (BNBUSDT +8,8) | -18,7 (DOGEUSDT +17,4) |
| giorno peggiore | -7,1 | -8,7 | -7,2 |
| giorno peggiore ai prezzi peggiori | -22,1 | -25,5 | -20,8 |
| settimana peggiore | -13,3 | -11,0 | -13,7 |
| settimana peggiore ai prezzi peggiori | -25,3 | -29,9 | -25,2 |
| calo massimo (sui giorni) | -43,7 | -41,8 | -55,8 |
| calo massimo ai prezzi peggiori | -46,1 | -46,0 | -59,1 |
| peggior salita di una moneta venduta | DOGEUSDT +335,7 (2021-01-28); sul conto 8,4 | DOGEUSDT +917,0 (2021-01-29); sul conto 22,9 | ETCUSDT +298,7 (2021-05-06); sul conto 7,5 |
| girato nel giorno di cambio, medio / massimo (% del conto) | 200 / 238 | 202 / 228 | 199 / 245 |
| contratti toccati, medi / massimi | 22,0 / 25 | 22,0 / 24 | 22,8 / 27 |
| esposizione lorda, media / massima (% del conto) | 100 / 144 | 99 / 148 | 99 / 143 |

### 2018-2020 (costi di allora)

| controllo | A | B | C |
|---|---|---|---|
| netto vero | +107,8 | +94,4 | +70,3 |
| una barra di ritardo | +54,8 (+24,7 +21,1 +9,1) | +47,5 (+28,1 +16,5 +2,9) | -26,8 (+28,9 -18,4 -37,2) |
| segnale sul prezzo invece che sul volume | +96,1 (+71,0 +31,6 -6,5) | +81,0 (+12,1 +44,4 +24,5) | +86,9 (+30,1 +19,2 +37,6) |
| giorni con la stessa posizione del prezzo | 75% | 73% | 75% |
| 200 spostamenti: percentile del vero | 97,5 | 93,5 | 96,5 |
| spostamenti: media / 95% | -15,3 / +76,3 | +6,0 / +99,8 | -23,8 / +58,4 |
| senza le 5 giornate migliori | +75,1 | +64,0 | +38,8 |
| senza la moneta che rende di più | +94,6 (TRXUSDT +13,2) | +88,2 (TRXUSDT +6,2) | +57,5 (TRXUSDT +12,9) |
| giorno peggiore | -8,3 | -8,3 | -8,3 |
| giorno peggiore ai prezzi peggiori | -18,4 | -20,0 | -22,2 |
| settimana peggiore | -15,4 | -8,2 | -15,1 |
| settimana peggiore ai prezzi peggiori | -17,9 | -20,6 | -22,9 |
| calo massimo (sui giorni) | -34,9 | -36,0 | -35,7 |
| calo massimo ai prezzi peggiori | -37,9 | -46,3 | -43,5 |
| peggior salita di una moneta venduta | BANDUSDT +268,1 (2020-08-09); sul conto 6,7 | BANDUSDT +168,0 (2020-08-08); sul conto 4,2 | BANDUSDT +268,1 (2020-08-09); sul conto 6,7 |
| girato nel giorno di cambio, medio / massimo (% del conto) | 201 / 219 | 202 / 228 | 201 / 247 |
| contratti toccati, medi / massimi | 22,2 / 24 | 22,4 / 24 | 23,1 / 25 |
| esposizione lorda, media / massima (% del conto) | 99 / 135 | 99 / 128 | 100 / 133 |

Il margine usato è l'esposizione lorda divisa per la leva scelta (le regole non ne scrivono una). Nel 2018-2020 il massimo e il minimo del giorno sono solo apertura o chiusura: i prezzi peggiori di quegli anni sono sottostimati.

## Esame da sola (2021-2024, 208 settimane)

| var. | pannello | netto per anno (media delle settimane per 52) | t robusto | probabilità che non sia fortuna | esito |
|---|---|---|---|---|---|
| A | pieno | -9,1 -1,4 +20,1 +1,6 | 0,24 | 0,60 | NON PROMETTENTE: anni non positivi 2021,2022; t robusto 0.24 sotto 3; probabilita' che non sia fortuna 0.60 sotto 0,80 |
| B | pieno | +31,3 -22,3 +23,5 -13,9 | 0,31 | 0,62 | NON PROMETTENTE: anni non positivi 2022,2024; t robusto 0.31 sotto 3; probabilita' che non sia fortuna 0.62 sotto 0,80 |
| C | pieno | -19,1 -5,7 +44,3 -20,9 | -0,02 | 0,49 | NON PROMETTENTE: netto non positivo; anni non positivi 2021,2022,2024; t robusto -0.02 sotto 3; probabilita' che non sia fortuna 0.49 sotto 0,80 |
| A | com è | -9,1 -5,0 +19,4 +2,1 | 0,16 | 0,56 | NON PROMETTENTE: anni non positivi 2021,2022; t robusto 0.16 sotto 3; probabilita' che non sia fortuna 0.56 sotto 0,80 |
| B | com è | +31,3 -17,8 +23,2 -13,8 | 0,39 | 0,65 | NON PROMETTENTE: anni non positivi 2022,2024; t robusto 0.39 sotto 3; probabilita' che non sia fortuna 0.65 sotto 0,80 |
| C | com è | -19,1 -7,3 +43,6 -21,1 | -0,07 | 0,47 | NON PROMETTENTE: netto non positivo; anni non positivi 2021,2022,2024; t robusto -0.07 sotto 3; probabilita' che non sia fortuna 0.47 sotto 0,80 |

## Come compagna (80% base e 20% strategia ogni lunedì)

Criteri: a) Sharpe della miscela almeno +0,10 sulla base; b) discesa non peggiore; c) anni negativi non di più; d) meglio della base + 20% Bitcoin (Sharpe e discesa); e) meglio del 95% delle serie rimescolate.

| var. | base | pannello | a | b | c | d | e | guadagno di Sharpe (95% del caso) | Sharpe base / con Bitcoin / miscela | discesa base / con Bitcoin / miscela | correlazione |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | pieno | no | sì | sì | no | no | -0,00 (0,03) | 2,04 / 2,20 / 2,04 | -40,5 / -26,1 / -33,4 | -0,01 |
| A | F5T | pieno | no | sì | sì | no | no | -0,01 (0,02) | 2,19 / 2,32 / 2,18 | -33,7 / -21,8 / -27,7 | 0,02 |
| A | G1 | pieno | no | sì | sì | no | no | 0,01 (0,03) | 1,79 / 1,93 / 1,80 | -43,8 / -28,3 / -36,8 | -0,05 |
| B | F5 | pieno | no | sì | sì | no | no | -0,03 (0,04) | 2,04 / 2,20 / 2,01 | -40,5 / -26,1 / -32,4 | 0,12 |
| B | F5T | pieno | no | sì | sì | no | no | -0,03 (0,04) | 2,19 / 2,32 / 2,15 | -33,7 / -21,8 / -27,7 | 0,16 |
| B | G1 | pieno | no | sì | sì | no | no | -0,05 (0,04) | 1,79 / 1,93 / 1,74 | -43,8 / -28,3 / -35,9 | 0,21 |
| C | F5 | pieno | no | sì | sì | no | no | -0,03 (0,00) | 2,04 / 2,20 / 2,01 | -40,5 / -26,1 / -35,0 | 0,02 |
| C | F5T | pieno | no | sì | sì | no | no | -0,04 (0,01) | 2,19 / 2,32 / 2,14 | -33,7 / -21,8 / -29,2 | 0,10 |
| C | G1 | pieno | no | sì | sì | no | no | -0,03 (0,01) | 1,79 / 1,93 / 1,77 | -43,8 / -28,3 / -38,5 | 0,01 |
| A | F5 | com è | no | sì | sì | no | no | -0,01 (0,02) | 2,04 / 2,20 / 2,03 | -40,5 / -26,1 / -33,5 | -0,01 |
| A | F5T | com è | no | sì | sì | no | no | -0,01 (0,02) | 2,19 / 2,32 / 2,17 | -33,7 / -21,8 / -27,7 | 0,03 |
| A | G1 | com è | no | sì | sì | no | no | 0,00 (0,02) | 1,79 / 1,93 / 1,80 | -43,8 / -28,3 / -36,8 | -0,05 |
| B | F5 | com è | no | sì | sì | no | no | -0,03 (0,04) | 2,04 / 2,20 / 2,01 | -40,5 / -26,1 / -32,4 | 0,13 |
| B | F5T | com è | no | sì | sì | no | no | -0,03 (0,04) | 2,19 / 2,32 / 2,16 | -33,7 / -21,8 / -27,7 | 0,16 |
| B | G1 | com è | no | sì | sì | no | no | -0,05 (0,04) | 1,79 / 1,93 / 1,75 | -43,8 / -28,3 / -35,9 | 0,22 |
| C | F5 | com è | no | sì | sì | no | no | -0,04 (0,00) | 2,04 / 2,20 / 2,00 | -40,5 / -26,1 / -35,0 | 0,02 |
| C | F5T | com è | no | sì | sì | no | no | -0,05 (0,01) | 2,19 / 2,32 / 2,14 | -33,7 / -21,8 / -29,2 | 0,10 |
| C | G1 | com è | no | sì | sì | no | no | -0,03 (0,00) | 1,79 / 1,93 / 1,76 | -43,8 / -28,3 / -38,5 | 0,02 |

Rendimento composto per anno della miscela, pannello pieno (base, base + Bitcoin, miscela):

* A con F5: 2021 +415,7 / +315,1 / +279,3; 2022 +57,2 / +20,1 / +44,1; 2023 +50,8 / +70,1 / +46,1; 2024 +139,0 / +140,5 / +104,1
* A con F5T: 2021 +260,6 / +215,2 / +186,9; 2022 +140,4 / +70,9 / +103,9; 2023 +191,8 / +190,9 / +150,5; 2024 +261,9 / +237,2 / +187,4
* A con G1: 2021 +333,7 / +252,6 / +226,6; 2022 +51,1 / +17,0 / +40,1; 2023 +6,9 / +30,1 / +10,9; 2024 +144,0 / +142,1 / +107,6
* B con F5: 2021 +415,7 / +315,1 / +306,3; 2022 +57,2 / +20,1 / +38,1; 2023 +50,8 / +70,1 / +47,1; 2024 +139,0 / +140,5 / +98,3
* B con F5T: 2021 +260,6 / +215,2 / +207,8; 2022 +140,4 / +70,9 / +95,4; 2023 +191,8 / +190,9 / +151,9; 2024 +261,9 / +237,2 / +178,5
* B con G1: 2021 +333,7 / +252,6 / +248,5; 2022 +51,1 / +17,0 / +34,0; 2023 +6,9 / +30,1 / +11,6; 2024 +144,0 / +142,1 / +101,2
* C con F5: 2021 +415,7 / +315,1 / +270,7; 2022 +57,2 / +20,1 / +43,1; 2023 +50,8 / +70,1 / +53,2; 2024 +139,0 / +140,5 / +95,0
* C con F5T: 2021 +260,6 / +215,2 / +179,0; 2022 +140,4 / +70,9 / +102,4; 2023 +191,8 / +190,9 / +162,3; 2024 +261,9 / +237,2 / +175,1
* C con G1: 2021 +333,7 / +252,6 / +218,9; 2022 +51,1 / +17,0 / +39,1; 2023 +6,9 / +30,1 / +16,3; 2024 +144,0 / +142,1 / +98,1

## I tre gruppi di settimane di F5 (2021-2024)

| var. | gruppo | settimane | media della strategia | somma | quota positive | media per anno 2021, 2022, 2023, 2024 (settimane) |
|---|---|---|---|---|---|---|
| A | F5 sotto -5% | 21 | -0,3 | -6,6 | 48% | +1,9 (6); -0,9 (5); +1,3 (3); -2,5 (7) |
| A | F5 da -5% a sotto 0 | 57 | +0,4 | +21,1 | 47% | +1,8 (9); +0,7 (17); -0,1 (21); -0,4 (10) |
| A | F5 da 0 in su | 130 | -0,0 | -3,3 | 48% | -1,0 (37); -0,3 (30); +0,7 (28); +0,6 (35) |
| B | F5 sotto -5% | 21 | -0,4 | -8,3 | 52% | -0,1 (6); -1,3 (5); +2,5 (3); -1,2 (7) |
| B | F5 da -5% a sotto 0 | 57 | -0,3 | -16,9 | 47% | +1,0 (9); -0,4 (17); +0,0 (21); -2,0 (10) |
| B | F5 da 0 in su | 130 | +0,3 | +43,7 | 55% | +0,6 (37); -0,3 (30); +0,6 (28); +0,4 (35) |
| C | F5 sotto -5% | 21 | -0,8 | -16,2 | 57% | +0,9 (6); -0,7 (5); +1,4 (3); -3,2 (7) |
| C | F5 da -5% a sotto 0 | 57 | +0,3 | +16,6 | 58% | +0,9 (9); +0,8 (17); +0,2 (21); -1,1 (10) |
| C | F5 da 0 in su | 130 | -0,0 | -1,7 | 50% | -0,9 (37); -0,5 (30); +1,3 (28); +0,3 (35) |

Con il pannello com'è i segni del primo gruppo non cambiano (A -0,4, B -0,5, C -0,8). Per la regola scritta, come compagna è un no per tutte e tre.

## Variante migliore e sensibilità

Nessuna è da promuovere. Nel 2021-2024 il netto più alto è della B (+18,5, Sharpe 0,17), ma con un giorno di ritardo diventa -20,0 ed è al percentile 58 del caso. La A regge il ritardo (+33,7) ma fa solo +11,2 e il prezzo da solo fa molto meglio (+100,8). La C è negativa. Il segno cambia da un anno all'altro e da una finestra all'altra: non c'è una zona stabile.

## Anomalie e possibili errori di motore o dati

* Nessun errore trovato nel motore, nei caricatori o nei dati.
* Il minimo di 100 USDT sul Bitcoin, con un conto da 1.000, rende quasi inoperante il riporto del lunedì su quella gamba: ordini sul Bitcoin saltati / eseguiti 2021-2024 A 177/127, B 180/87, C 99/109; 2018-2020 A 112/94, B 115/74, C 58/98. Le due gambe derivano (esposizione lorda fino al 148%). È l'effetto della regola scritta.
* DOGE a fine gennaio 2021, venduta nel paniere, sale fino a più volte il prezzo dell'ultimo riporto: senza stop, è il rischio maggiore di una singola moneta.
* 2018-2020 e 2021-2024 danno risultati molto diversi. La misura della quota non è la stessa (coppie in Bitcoin a pronti) e non c'è il funding: il 2018-2020 non è una conferma dello stesso segnale.
* Nel 2018-2020 il segnale batte il 93-97% degli spostamenti; nel 2021-2024 solo il 55-69%.

## Varianti non previste che proporrei (non eseguite)

Nessuna.

## Domande aperte

1. Nessuna che cambi il verdetto. Per le prossime prove a due gambe: con un conto da 1.000 USDT il minimo di 100 sul Bitcoin va tenuto (scelta di questa prova) o si usa il 50 del file dei filtri insieme alla quantità minima?

## Letture delle regole scelte

Oltre ai punti di «Chiuso prima del calcolo»:

* Scarto 0,01% solo sul Bitcoin, 0,02% su tutte le altre, anche SOL (testo di questa prova). Costi di allora: 0,10% di commissione e 0,05% di scarto su tutto, Bitcoin compreso.
* Una moneta entra o si tocca solo se ha scambi nel giorno di esecuzione; il paniere sceglie solo monete con scambi nel giorno d.
* Moneta tolta dal listino: chiusa all'apertura del giorno dopo l'ultimo scambio, al prezzo dell'ultima chiusura con la penale del 5%, più i costi; il risultato va sul giorno dell'ultimo scambio.
* Il cambio di posizione è un ordine solo per contratto (chiusura e riapertura insieme). Si salta ogni ordine sotto il minimo che non sia una chiusura intera.
* L'ultimo giorno si chiude tutto all'apertura del lunedì dopo, con i costi.
* Controllo sul prezzo: indice del paniere del lunedì (composizione decisa sui dati fino alla domenica) diviso il Bitcoin; il ripiego sulle prime 20 fra le quotate vale ogni volta che le idonee sono meno di 20.
* Spostamenti: rotazione di un passo da 1 alla lunghezza dell'anno meno 1, per anno solare del giorno di decisione; il 31 dicembre prima del primo anno resta fermo.
* Prezzi peggiori: comprate al minimo e vendute al massimo nello stesso giorno, tutte insieme. Peggior salita: massimo del giorno contro il prezzo dell'ultimo giorno di riporto, anche se l'aggiustamento è stato saltato.
* Moneta che rende di più: contributo di prezzo, costi e funding in tutti e due i versi, sottratto senza sostituirla.
* Compagna: funzione `compagna` della prova 305 (seme 305, 200 rimescolamenti). Esame calcolato con un mazzo di sole tre serie: le altre prove non entrano.
* Con il pannello com'è ho riportato conto, esame e compagne; i cinque controlli solo sul pannello pieno (e sul 2018-2020).
